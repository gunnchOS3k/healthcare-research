"""Independent file/link checks and offline replay. Never edit the source tree."""
import csv
import hashlib
import re
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = HERE.parents[1]
ROOT = C.parent


def read(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def module():
    # Keep unittest discovery independent of sys.path and other readers.
    from importlib.util import spec_from_file_location, module_from_spec
    spec = spec_from_file_location("oxford_routes", HERE / "preflight.py")
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class CheckFiles(unittest.TestCase):
    def test_routes(self):
        rows = read(HERE / "routes.csv")
        expected = {"JAMIA Open": (set("B01 B02 B03 B04 B05 D03 D04 F01 G16 G18".split()), {"G19"}),
                    "Health Affairs Scholar": (set("D01 D02 G09 G15".split()), {"F03", "F04", "G07"})}
        self.assertEqual(len(rows), 18)
        for name, sets in expected.items():
            for col, group in zip(("primary", "alternate"), sets):
                self.assertEqual({r["id"] for r in rows if (r["journal"], r["role"]) == (name, col)}, group)
        for r in rows:
            self.assertEqual(r["package"], "hold")
            self.assertEqual(int(r["rows"]), len(read(C / r["local_table"])))
            self.assertGreater(int(r["rows"]), 0)
        self.assertEqual(sum(int(r["ai_log_rows"]) for r in rows), 79)
        self.assertEqual(sum(int(r["inherited_version_open"]) for r in rows), 7)

    def test_questions_do_not_count_as_files(self):
        drafts = read(HERE / "drafts.csv")
        self.assertEqual({r["id"] for r in drafts}, set("B02 B03 B05 D01 D02 F01 G09".split()))
        self.assertEqual(sum(len(r["table_header_lines"].split("|")) for r in drafts), 14)
        for r in drafts:
            self.assertEqual(r["byline_lines"], "3")
            self.assertEqual(r["research_excess"], "no proxy excess")
            self.assertFalse(r["keywords"] or r["takeaways"] or r["contact_lines"] or r["repo_url_lines"])
        self.assertEqual({r["id"]: r["note_excess"] for r in drafts if r["note_excess"]},
                         dict(B02="abstract|tables", B03="abstract", B05="abstract", F01="abstract"))
        self.assertEqual(sum(int(r["before_discussion"]) for r in drafts if r["id"] in {"D01","D02","G09"}), 5)
        self.assertEqual(sum(int(r["local_data_links"]) for r in drafts), 32)

    def test_history(self):
        history = read(HERE / "versions.csv")
        self.assertEqual(len(history), 14)
        self.assertEqual(len({r["sha256"] for r in history}), 9)
        different = [r for r in history if r["matches_file"] == "0"]
        self.assertEqual(sorted(r["id"] for r in different), ["D02", "F01"])
        prior = read(C / "records/prior_versions.csv")
        for r in history:
            v = [p for p in prior if (p["object"], p["revision"]) == (r["id"], r["revision"])]
            self.assertEqual(len(v), 1)
            self.assertEqual(v[0]["digest"], r["sha256"])

    def test_local_targets(self):
        targets = read(HERE / "dependencies.csv")
        self.assertEqual(len(targets), 53)
        roots = {r["id"]: ROOT / r["historical_file"] for r in read(HERE / "routes.csv")}
        for r in targets:
            file = roots[r["id"]]
            self.assertIn("](" + r["relative_target"] + ")", file.read_text().splitlines()[int(r["line"]) - 1])
            content = (file.parent / r["relative_target"]).read_bytes()
            self.assertEqual(hashlib.sha256(content).hexdigest(), r["sha256"])
            self.assertEqual(len(content), int(r["bytes"]))

    def test_pair_matching(self):
        files = {"B02":"HI-05/windows.csv","F01":"DH-01/windows.csv",
                 "D01":"PH-02/tracts.csv","D02":"PH-01/tracts.csv","G09":"CP-02/tracts.csv"}
        paths = {k: ROOT / "projects" / v for k,v in files.items()}
        for pair, length in [(("B02","F01"),12), (("D02","G09"),206)]:
            a,b = map(paths.get,pair)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            self.assertEqual(len(read(a)), length)
        d, g = read(paths["D01"]), read(paths["G09"])
        self.assertEqual(set(d[0]) & set(g[0]), {"GEO_ID","NAME","lat","lon"})
        as_set = lambda values: {(v["GEO_ID"],v["NAME"],v["lat"],v["lon"]) for v in values}
        self.assertEqual(as_set(d), as_set(g))
        self.assertEqual(len(as_set(d)),206)
        self.assertIn("tracts.csv", paths["D02"].with_name("run.py").read_text().splitlines()[129])
        self.assertNotIn("](tracts.csv)", paths["D02"].with_name("D02.md").read_text())
        compared = read(HERE / "reuse.csv")
        self.assertEqual({(r["left"],r["right"]) for r in compared if int(r["equal_bytes"])},
                         {("B02","F01"),("D02","G09")})

    def test_rejections_and_limits(self):
        p = module()
        with self.assertRaises(ValueError):
            p.index([{"id":"F01"},{"id":"F01"}])
        for s in ("../venue_status.csv", "absent.xyz"):
            with self.assertRaises(ValueError):
                p.local(HERE, s)
        self.assertEqual(p.size_flags(150,2000,2,3,(150,2000,2,3)), "no proxy excess")
        self.assertEqual(p.size_flags(150,2000,2,3,(200,4000,4)), "displays")
        self.assertEqual(p.size_flags(201,4001,2,2,(200,4000,4)), "abstract|text")

    def test_rebuild(self):
        for name in ("routes", "drafts", "versions", "dependencies", "reuse"):
            f = name + ".csv"
            rebuilt = subprocess.check_output([sys.executable, "-B", str(HERE / "preflight.py"), "--emit", f])
            self.assertEqual(rebuilt, (HERE / f).read_bytes(), f)
        for md in HERE.glob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", md.read_text()):
                if not link.startswith("https://"):
                    self.assertTrue((HERE / link.split("#")[0]).is_file(), link)


if __name__ == "__main__":
    unittest.main()
