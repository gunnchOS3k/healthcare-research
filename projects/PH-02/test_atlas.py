"""Small hand checks, input integrity, rank comparisons and exact reproduction."""
import csv
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import run
import extract


class AtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.input = run.HERE/"tracts.csv"
        cls.data = run.analyze(cls.input)
        cls.points = cls.data["atlas"]

    def test_release(self):
        self.assertEqual(hashlib.sha256(self.input.read_bytes()).hexdigest(),
                         "4ec9a90526744afb07efa08e495203ae8575613dfebb1c59e8875c07b97a08e2")
        with self.assertRaisesRegex(ValueError,"pinned release"):
            extract.checked_rows(self.input,"internet")
        # This directly checks the pinned attribution columns and counts.
        raw = run.read(self.input)
        self.assertEqual(list(raw[0])[4:], extract.COLUMNS)
        self.assertEqual(sum(int(r["B28002_E004"]) for r in raw),278098)

    def test_denominator_and_exclusions(self):
        coverage = self.data["coverage"]
        self.assertEqual(len(coverage),206)
        self.assertEqual(len(self.points),201)
        self.assertEqual(sum(r["status"]=="zero denominator" for r in coverage),5)
        self.assertEqual({r["GEO_ID"] for r in coverage if r["households"]},
                         {r["GEO_ID"] for r in self.points})
        region = self.data["regions"][-1]
        self.assertEqual((region["households"],region["no_broadband"],region["no_device"]),
                         (307402,29304,16438))
        self.assertAlmostEqual(region["device_pct"],100*16438/307402)
        self.assertEqual((region["both_min"],region["both_max"]),(0,16071))

    def test_invalid_inputs(self):
        for field,bad in [("GEO_ID","1400000US18089010203"),("B28002_M001","0"),
                          ("B28001_E011","-666666666"),("B28002_E004","1500")]:
            with self.subTest(field=field), TemporaryDirectory() as folder:
                raw = run.read(self.input)
                raw[0][field] = bad
                f = Path(folder)/"tracts.csv"
                with f.open("w",newline="",encoding="utf8") as out:
                    w = csv.DictWriter(out,fieldnames=raw[0])
                    w.writeheader()
                    w.writerows(raw)
                with self.assertRaises(ValueError):
                    run.load(f)

    def test_arithmetic_overlap(self):
        self.assertEqual(run.overlap(100,70,55),(25,55))
        self.assertEqual(run.overlap(100,20,15),(0,15))
        with self.assertRaises(ValueError):
            run.overlap(100,101,80)

    def test_margin_branches(self):
        # At 50%, a denominator margin of 6 contributes a term of 3 squared.
        self.assertEqual(run.margin(50,5,100,6),(4,0))
        self.assertEqual(run.margin(50,3,100,8),(5,1))
        self.assertEqual(run.margin(0,13,100,20),(13,0))
        for x,n in [(0,0),(100,100),(101,100)]:
            with self.assertRaises(ValueError):
                run.margin(x,5,n,6)

    def test_first_tract_and_weighting(self):
        r = self.points[0]
        self.assertEqual((r["households"],r["no_broadband"],r["no_device"]),(1813,259,95))
        self.assertAlmostEqual(r["point_broadband"], 100/7)
        self.assertAlmostEqual(r["broadband_moe_pp"],6.48806451)
        self.assertAlmostEqual(r["device_moe_pp"],4.13608231)
        self.assertAlmostEqual(r["point_joint"],(95/1813)/(16438/307402))
        self.assertLess(r["point_joint"],1)
        region = self.data["regions"][-1]
        self.assertEqual((region["broadband_fallback"], region["device_fallback"]),(34,0))

    def test_three_screens(self):
        for rule in run.RULES:
            for view in run.VIEWS:
                ranks = sorted(r[f"{view}_{rule}_rank"] for r in self.points)
                self.assertEqual(ranks, list(range(1,202)))
            for r in self.points:
                self.assertLessEqual(r["lower_"+rule],r["point_"+rule])
                self.assertLessEqual(r["point_"+rule],r["upper_"+rule])
        for r in self.points:
            self.assertTrue(0 <= r["lower_device"] <= r["upper_device"] <= 100)
            self.assertTrue(0 <= r["lower_broadband"] <= r["upper_broadband"] <= 100)
        self.assertEqual([sum(r[v+"_joint"]>1 for r in self.points) for v in run.VIEWS],[65,9,130])
        self.assertEqual(sum(r["lower_joint"]==0 for r in self.points),91)

    def test_ties_and_lists(self):
        ordered = run.rank([dict(GEO_ID=i,score=1) for i in "BA"], "score")
        self.assertEqual(ordered[0]["GEO_ID"],"A")
        summary = self.data["sensitivity"]
        self.assertEqual(len(summary),27)
        joint = [s for s in summary if s["rule"]=="joint" and s["size"]==10]
        self.assertEqual([s["joint_point"] for s in joint],[10,6,8])
        for s in summary:
            self.assertEqual(sum(s[c] for c in run.COUNTIES.values()),s["size"])
            self.assertLessEqual(s["joint_point"],s["size"])

    def test_byte_reproduction(self):
        with TemporaryDirectory() as folder:
            run.save(Path(folder), self.data)
            for name in ("coverage","atlas","regions","sensitivity"):
                f = name+".csv"
                self.assertEqual((Path(folder)/f).read_bytes(),(run.HERE/"results"/f).read_bytes())


if __name__ == "__main__":
    unittest.main()
