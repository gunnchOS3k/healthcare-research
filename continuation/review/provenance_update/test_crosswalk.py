"""Independent inventory and limits checks. No study code, network or mutable ledgers."""
import csv
import hashlib
import importlib.util
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile

BASE = Path(__file__).resolve().parent
TOP = BASE.parents[1]
spec = importlib.util.spec_from_file_location("january_local_map", BASE / "crosswalk.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)


def read(path, delimiter=","):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def table(stem):
    return read(BASE / "export" / (stem + ".csv"))


def items(field):
    return set(field.split("|")) if field else set()


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Provenance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = {r["paper_id"]: r for r in table("index")}
        cls.files = {r["path"]: r for r in table("files")}
        cls.tasks = table("tasks")

    def test_historical_identity(self):
        standalone = set("A01 A02 A04 A05 B02 B03 B05 C01 D01 D02 F01 G01 G03 G04 G05 G09 G13".split())
        self.assertEqual(50, len(self.index))
        self.assertEqual(50, len(table("index")))
        self.assertEqual(32, sum(x["history"] == "no_text" for x in self.index.values()))
        for k, r in self.index.items():
            self.assertEqual((r["history"], r["document_id"]),
                ("standalone", k) if k in standalone else
                ("component_only", "QI01") if k == "G20" else ("no_text", ""))
            self.assertEqual(r["status"], "no release")
        for a, b in [("B01","C01"),("D01","G15")]:
            self.assertEqual(self.index[a]["pilot"], self.index[b]["pilot"])
            self.assertNotEqual(self.index[a]["history"], self.index[b]["history"])

    def test_universe_and_hashes(self):
        paths = {p.relative_to(TOP).as_posix(): p
                 for p in (TOP/"review").glob("reading_[a-g][0-9][0-9]/**/*")
                 if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"}
        self.assertEqual(set(paths), set(self.files))
        self.assertEqual(len(paths), len(table("files")))
        self.assertEqual(len(paths), 856)
        pins = {}
        for line in (BASE/"reading.sha256").read_text().splitlines():
            sha, path = line.split("  ", 1)
            self.assertRegex(path, r"^review/reading_[a-g]\d\d/[^.][^|]*$")
            self.assertNotIn("..", Path(path).parts)
            self.assertNotIn(path, pins)
            pins[path] = sha
        self.assertEqual(set(paths), set(pins))
        for name, p in paths.items():
            row = self.files[name]
            self.assertEqual(p.stat().st_size, int(row["bytes"]))
            self.assertEqual(fingerprint(p), row["sha256"])
            self.assertEqual(pins[name], row["sha256"])
            self.assertEqual(row["paper_id"], name.split("/")[1][-3:].upper())

    def test_classes_and_affected_paths(self):
        covered = {(r["paper_id"], r["task_class"]) for r in self.tasks}
        self.assertEqual(len(covered), len(self.tasks))
        limits = read(BASE/"limits.tsv", "\t")
        self.assertEqual({r["task_class"] for r in limits}, {c for _, c in covered})
        self.assertTrue(all(all(r.values()) for r in limits))
        universe = {(path, key) for path, f in self.files.items() for key in items(f["task_classes"])}
        observed = set()
        for t in self.tasks:
            for loc in items(t["affected_material"]):
                name = loc.split("#")[0]
                self.assertEqual(self.files[name]["paper_id"], t["paper_id"])
                observed.add((name, t["task_class"]))
        self.assertEqual(universe, observed)
        for k, row in self.index.items():
            self.assertEqual(int(row["task_classes"]), sum(i == k for i, _ in covered))
            self.assertEqual(int(row["files"]), sum(f["paper_id"] == k for f in self.files.values()))
            for key in ["program","checks","venue_note","source_notes","worked","design"]:
                self.assertTrue(row[key])
            for key in ["source_notes", "worked", "venue_note", "use_note"]:
                for loc in items(row[key]):
                    name, _, lines = loc.partition("#L")
                    self.assertIn(name, self.files)
                    if lines:
                        nums = [int(v) for v in lines.split("-L")]
                        self.assertLessEqual(1, nums[0])
                        self.assertLessEqual(nums[0], nums[-1])
                        self.assertLessEqual(nums[-1], len((TOP/name).read_text().splitlines()))

    def test_policy_sections_and_shared_evidence(self):
        self.assertEqual({"A02","C03","D01","G12"},
            {k for k,r in self.index.items() if "/sources.md#" in r["venue_note"]})
        self.assertEqual({"F01","F04","G06","G17"},
            {k for k,r in self.index.items() if r["shared_venue_note"]})
        urls = table("venue_links")
        for r in urls:
            note = self.index[r["paper_id"]]["venue_note"]
            self.assertEqual(r["note"], note.split("#")[0])
            self.assertLessEqual(int(r["line"]), int(note.split("-L")[-1]))
            self.assertIn(r["url"], (TOP/r["note"]).read_text().splitlines()[int(r["line"])-1])
            self.assertEqual("recorded link only",r["status"])
        for row in self.index.values():
            locations = {row["venue_note"].split("#")[0], row["shared_venue_note"]}
            self.assertTrue(any(r["note"] in locations for r in urls))
        self.assertFalse(any(x["paper_id"] == "G17" for x in urls))
        self.assertEqual(self.index["G17"]["shared_venue_note"],"review/reading_a07/routes.md")
        self.assertTrue(all("/search.md" in self.index[k]["source_notes"] for k in ["D02","G05","G20"]))
        self.assertIn("attribution.md", self.index["G20"]["source_notes"])
        self.assertIn("amendments.md", self.index["G09"]["design"])

    def test_assistance_evidence_and_no_clearance(self):
        for k, row in self.index.items():
            if k in {"D01","F04","G17"}:
                self.assertEqual((row["use_scope"],row["use_note"]),("session_only",""))
            else:
                name, line = row["use_note"].split("#L")
                t = (TOP/name).read_text().splitlines()[int(line)-1]
                if k in {"A07","D04","F01","G01","G06","G09","G15","G18"}:
                    self.assertIn("AI ",t)
                    self.assertEqual(row["use_scope"],"local_ai")
                else:
                    self.assertIn("Codex",t)
                    self.assertEqual(row["use_scope"],"local_codex")
        for t in self.tasks:
            self.assertEqual(t["date"], "2027-01-01")
            self.assertEqual(t["prior_or_new_use"], "new")
            self.assertEqual(t["allowed_by_target"], "not cleared")
            self.assertEqual(t["policy_url"], "")
            self.assertEqual(t["reviewer"], "unassigned in this audit")
            self.assertEqual(t["personal_credit"], "not assessed")
            self.assertEqual(t["disclosure_location"], "undetermined")
            self.assertEqual(t["status"], "no release")
            self.assertIn("human checks and edits unverified",t["verification_and_edits"])
            self.assertIn("no per-file tool attribution",t["attribution"])
            self.assertIn("exact build unavailable",t["date_and_version"])
            self.assertIn(t["historical_use"],{"not assessed","not resolved"})
            self.assertIn("records/ai-20270101.md", items(t["source_history_location"]))

    def test_technical_distinctions(self):
        pages = {k for k,r in self.index.items() if r["practice_pages"]}
        self.assertEqual({"G19","D04","F04"}, pages)
        self.assertEqual({"C01"},{k for k,r in self.index.items() if r["teaching_figure"]})
        pulse = self.index["C01"]
        self.assertTrue(pulse["teaching_figure"].endswith("/results/pulse.svg"))
        self.assertTrue(pulse["teaching_plot_code"].endswith("/chart.py"))
        trace = read(TOP / "review/reading_c01/results/pulse.csv")
        self.assertEqual(len(trace),200)
        for key, sample, t in [("ref_norm_m_s2",100,2.0),("measured_model_norm_m_s2",102,2.04)]:
            q = max(trace,key=lambda r: float(r[key]))
            self.assertEqual((int(q["sample"]), float(q["time_s"])),(sample,t))
        for path in ("g20/counts.csv","g09/b25044.csv","d03/ny_detail.csv","a03/hours.csv"):
            self.assertEqual(self.files["review/reading_"+path]["attribution_boundary"],"local selection only")
        self.assertEqual({k for k in self.index if not any(r["paper_id"]==k and
                        r["task_class"]=="table" for r in self.tasks)},{"F02","G04"})

    def test_archive_contents_and_matches(self):
        packets = {p for p in self.files if p.endswith(".zip")}
        self.assertEqual(len(packets),7)
        expected = {}
        for path in packets:
            with zipfile.ZipFile(TOP/path) as z:
                for name in z.namelist():
                    raw = z.read(name)
                    expected[path,name] = hashlib.sha256(raw).hexdigest(), len(raw)
        observed = table("members")
        self.assertEqual(len(expected),len(observed))
        self.assertEqual(len(expected),23)
        for row in observed:
            p, m = row["archive"], row["member"]
            self.assertEqual(expected.pop((p,m)), (row["sha256"],int(row["bytes"])))
            self.assertEqual(row["archive_sha256"],self.files[p]["sha256"])
            self.assertEqual(items(row["same_folder_identical"]), {path for path,v in self.files.items()
                if v["sha256"] == row["sha256"] and v["paper_id"] == row["paper_id"]})
            self.assertIn("upstream creation unknown",row["scope"])
        buf = io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("../outside.txt",b"invalid")
        with self.assertRaises(ValueError):
            cw.package_rows("A02","case",buf.getvalue(),{})

    def test_drift_rejected(self):
        data = cw.inventory()
        name = "review/reading_a01/routes.md"
        data[name] += b"changed"
        with self.assertRaisesRegex(ValueError, "inventory changed"):
            cw.check_pin(data)
        del data[name]
        with self.assertRaisesRegex(ValueError, "inventory changed"):
            cw.check_pin(data)
        with self.assertRaises(ValueError):
            cw.export(BASE.parent/"unsafe")

    def test_regeneration(self):
        with TemporaryDirectory(dir=BASE) as temp:
            out = Path(temp)/"copy"
            tables = cw.audit(cw.read_scope(),cw.inventory())
            out.mkdir()
            for name, rows in tables.items():
                (out/name).write_bytes(cw.csv_bytes(rows))
            self.assertEqual(sorted(p.name for p in out.iterdir()),
                             sorted(p.name for p in (BASE/"export").iterdir()))
            for p in out.iterdir():
                self.assertEqual(p.read_bytes(),(BASE/"export"/p.name).read_bytes())
        self.assertEqual(cw.export()["index.csv"],50)


if __name__ == "__main__":
    unittest.main()
