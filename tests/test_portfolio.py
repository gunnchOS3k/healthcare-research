"""Contract checks for the selection brief, offline portfolio and pilot analyses."""
from collections import Counter
import hashlib
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build
import pilots


def registry(name):
    return build.records("registry/" + name + ".csv")


class Catalog(unittest.TestCase):
    def test_canonical_scope(self):
        p, m = registry("projects"), registry("manuscripts")
        programs = "HA HF HW HQ HS HI AI WR DH PH HG HC HP HE GH EX SC PE SP VC FS RA CP OR".split()
        self.assertEqual([r["id"] for r in p], [f"{k}-0{i}" for k in programs for i in range(1, 6)])
        self.assertEqual(Counter(r["program"] for r in p).most_common(), [(r["program"], 5) for r in p[::5]])
        self.assertEqual({r["flagship"] for r in p}, {"Executive", "Informatics", "Biomedical", "Population"})
        self.assertEqual([r["id"] for r in m], [f"{s}{i:02d}" for s,n in
                         zip("ABCDEFG", [7,5,5,4,5,4,20]) for i in range(1,n+1)])
        # Fingerprint only the original brief fields, independent of editorial status.
        canonical = "\n".join("|".join(r[k] for k in ("id","title","description","source_page")) for r in p+m)
        self.assertEqual(hashlib.sha256(canonical.encode()).hexdigest(), "cd945ff515d9de31b3fdf60c375f07bbf7274dc70e473af7ab0b60d15b990e27")
        for row in p+m:
            self.assertTrue(row["question"].strip())
            self.assertTrue(row["review_status"] and row["release_status"])

    def test_paper_links(self):
        ids = {r["id"] for r in registry("projects")}
        papers = registry("manuscripts")
        designs = {r["id"]:r for r in registry("study_designs")}
        self.assertEqual(list(designs), [r["id"] for r in papers])
        self.assertEqual(len(registry("study_designs")), len(papers))
        for p in papers:
            links = p["project_ids"].split("|")
            self.assertTrue(set(links) <= ids)
            self.assertEqual(len(links), len(set(links)))
            d = designs[p["id"]]
            for field in ("design", "data_needed", "main_threat"):
                self.assertTrue(d[field].strip())
            for other in filter(None, d["overlap_ids"].split("|")):
                self.assertNotEqual(other, p["id"])
                self.assertIn(p["id"], designs[other]["overlap_ids"].split("|"))

    def test_evidence(self):
        cases = sorted([r for r in registry("projects") if r["priority"]], key=lambda p:int(p["priority"]))
        ids = [p["id"] for p in cases]
        self.assertEqual(ids, ["HA-01","HF-01","HW-01","HQ-05","DH-01","PH-01",
                               "AI-01","HW-02","SC-01","HI-05","CP-02","EX-01",
                               "WR-01","HI-03","PH-02","OR-01","VC-01","RA-02"])
        for k in ids:
            self.assertTrue((ROOT / "projects" / k / "README.md").is_file())
        sources = registry("sources")
        self.assertEqual(set(ids),{r["project_id"] for r in sources})
        bib = build.read("registry/library.bib")
        self.assertEqual(sorted(re.findall(r'^@\w+\{([^,]+),', bib, re.M)),sorted(r["key"] for r in sources))
        self.assertEqual(len(sources),len({r["key"] for r in sources}))
        for r in sources:
            self.assertIn(r["url"], bib)
            self.assertTrue(r["verification"] and r["limitations"])

    def test_offline_bundle(self):
        html = build.build()
        self.assertEqual(html,build.read("index.html"),"Rebuild index.html with scripts/build.py")
        self.assertNotIn("/*DATA*/", html)
        self.assertNotIn("<script src=",html)
        self.assertNotIn("/Users/",html)

    def test_local_links(self):
        for path in ROOT.rglob("*.md"):
            if "private" in path.parts:
                continue
            for link in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding="utf8")):
                if not link.startswith("https://"):
                    self.assertTrue((path.parent/link.split("#")[0]).exists(),f"{path.name} -> {link}")


class PilotChecks(unittest.TestCase):
    def test_unit_weighting_and_nonresponse(self):
        a, b = [r for r in pilots.tables()["HW-01"] if r["unit"] == "Pooled"]
        self.assertAlmostEqual(b["exit_pct"]-a["exit_pct"], 2.6)
        self.assertEqual(b["equal_mix_exit_pct"]-a["equal_mix_exit_pct"],-1)
        self.assertLess(b["low_pct"],a["high_pct"])
        with self.assertRaises(ValueError):
            pilots.workforce(pilots.read("HW-01","cohorts.csv")[1:])

    def test_balancing_measure(self):
        weeks = pilots.read("HQ-05","weeks.csv")
        phases = pilots.quality(weeks)
        self.assertEqual([r["meets_both"] for r in phases],[False,False,True])
        self.assertEqual([r["mean_min"] for r in phases],[13,16.5,14])
        self.assertFalse(pilots.quality(weeks,allowance=0.5)[2]["meets_both"])
        weeks[-1]["complete"]="23"
        self.assertFalse(pilots.quality(weeks)[2]["meets_both"])

    def test_missing_is_not_zero(self):
        windows=pilots.read("DH-01","windows.csv")
        live, batch = pilots.wearable(windows)
        self.assertEqual(live["held_minutes"],"4|7|8|12")
        self.assertEqual(batch["reviews"],3)
        self.assertEqual(batch["mean_lag_min"],1.5)
        self.assertEqual(pilots.wearable(windows,0.9)[1]["accepted"],10)
        self.assertEqual(pilots.wearable(windows[:-1])[1]["reviews"],3)
        windows[6]["mean_abs_gyro_dps"]="0"
        with self.assertRaises(ValueError):
            pilots.wearable(windows)

    def test_public_extract(self):
        raw=pilots.read("PH-01","households.csv")
        self.assertEqual(len(raw),4)
        self.assertEqual({r["GEO_ID"] for r in raw},{"1600000US1714000","0500000US18089","0500000US18127","0500000US18091"})
        rows=pilots.access(raw)
        self.assertEqual([round(r["no_vehicle_pct"],2) for r in rows],[26.59,7.19,3.38,4.76])
        raw[1]["B08201_M002"]="-1"
        with self.assertRaises(ValueError):
            pilots.access(raw)

    def test_rerun_pilots(self):
        with tempfile.TemporaryDirectory() as temp:
            pilots.write(Path(temp))
            for k in pilots.tables():
                actual=Path(temp)/k/"results.csv"
                self.assertEqual(actual.read_text(),(pilots.BASE/k/actual.name).read_text())


if __name__=="__main__":
    unittest.main()
