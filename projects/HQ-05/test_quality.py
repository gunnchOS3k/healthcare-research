from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import run


class Quality(unittest.TestCase):
    def setUp(self):
        self.rows = run.read(run.ROOT)
        self.tables = run.analysis(self.rows)

    def test_saved_outputs(self):
        with TemporaryDirectory() as path:
            dest = Path(path)
            run.write(self.tables, dest)
            for name in self.tables:
                f = name + ".csv"
                self.assertEqual((dest/f).read_bytes(), (run.ROOT/"results"/f).read_bytes(), name)

    def test_weight_by_forms(self):
        weeks = [run.Week(1, "baseline", 1, 0, 5, None), run.Week(2, "baseline", 9, 9, 95, None)]
        score = run.score(weeks, 10)
        self.assertEqual((score["complete_pct"], score["mean_min"]), (90, 10))

    def test_boundaries(self):
        revised = self.rows[8:12]
        self.assertTrue(run.score(revised, 13)["meets_both"])
        self.assertFalse(run.score(revised, 13, lost=1)["meets_both"])
        self.assertFalse(run.score(revised, 13, added_minutes=F(1, 120))["meets_both"])
        self.assertFalse(run.score(revised, 13, allowance=F(1, 2))["meets_both"])
        self.assertFalse(run.score(self.rows[4:8], 13)["meets_both"])

    def test_missing_differs_from_zero(self):
        baseline, prompt, revised, audit = self.tables["phases"]
        self.assertEqual(revised["audited_pct"], "")
        self.assertTrue(audit["meets_both"])
        self.assertFalse(audit["audited_meets_both"])
        self.assertEqual(audit["audited_pct"], F(11300, 120))
        self.assertEqual(self.tables["weekly"][13]["invalid_complete"], 0)

    def test_omit_updates_reference_week(self):
        omission = self.tables["omissions"]
        rev = [r for r in omission if r["phase"] == "revised"]
        self.assertEqual([r["omitted_week"] for r in rev if not r["meets_both"]],[3,10,11])
        self.assertEqual(rev[2]["baseline_min"], F(1560-350, 120-25))
        self.assertEqual(len(omission), 24)

    def test_stress_grids(self):
        for key, expected, wins in (("thresholds", 36, [2,4,6]), ("audit_sensitivity", 90, [0,1,9])):
            rows = self.tables[key]
            self.assertEqual(len(rows), expected)
            self.assertEqual([sum(x["meets_both"] for x in rows if x["phase"] == p)
                              for p in run.PHASES[1:]], wins)

    def test_invalid_audit(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)
            (path/"weeks.csv").write_bytes((run.ROOT/"weeks.csv").read_bytes())
            raw = (run.ROOT/"audit.csv").read_text()
            for invalid in (raw.replace("390,1", "390,30"), raw.replace("13,", "14,"),
                            raw.replace("390,1", "390,"), raw.replace("30,29", "0,29")):
                (path/"audit.csv").write_text(invalid)
                with self.assertRaises(ValueError):
                    run.read(path)


if __name__ == "__main__":
    unittest.main()
