from fractions import Fraction as F
from pathlib import Path
import tempfile
import unittest

import generate
import run


class Staffing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.days = run.read_days(run.ROOT/"arrivals.csv")
        cls.plans = run.read_plans(run.ROOT/"rosters.csv")
        cls.tables = run.experiment(cls.days, cls.plans)

    def test_seed_and_saved_files(self):
        for row in generate.generate():
            self.assertEqual(self.days[row["department"],row["day"],row["hour"]],
                             {k: row[k] for k in run.RATES})
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)
            run.write(self.tables, dest)
            for name in self.tables:
                f = name + ".csv"
                self.assertEqual((dest/f).read_bytes(), (run.ROOT/"results"/f).read_bytes())

    def test_deferrals_after_close(self):
        trace, row = run.simulate([7,10],[1,1],"RN")
        self.assertEqual([r["waiting"] for r in trace], [3,9])
        self.assertEqual(row["wait_hours"], 3+9+5+1)
        self.assertEqual((row["overtime_hours"], row["overtime_usd"]), (3,180))
        self.assertEqual(row["gap_hours"], F(9,4))

    def test_separate_role_capacity(self):
        _, first = run.simulate([8],[1],"RN")
        _, second = run.simulate([0],[3],"PCT")
        self.assertEqual(first["closing"]+second["closing"],4)
        self.assertEqual(first["overtime_usd"]+second["overtime_usd"],60)
        self.assertEqual(run.summarize([dict(day=1,**second)])["mean_wait_min"],"")

    def test_cash_and_arrival_conservation(self):
        self.assertEqual(len(self.tables["daily"]), 2*2*6*14*2)
        for r in self.tables["daily"]:
            self.assertEqual(r["completed"]+r["closing"],r["arrivals"])
            self.assertEqual(r["overtime_hours"],(r["closing"]+3)//4)
        groups={}
        for r in self.tables["summary"]:
            if r["role"]=="both":
                self.assertEqual(r["scheduled_usd"],1040)
                k=r["department"],r["scenario"]
                self.assertEqual(groups.setdefault(k,r["arrivals"]), r["arrivals"])
        for dep in run.DEPTS:
            self.assertEqual(groups[dep,"late wave"]-groups[dep,"base"],8)

    def test_repeated_start_and_invalid_budget(self):
        self.assertEqual(run.staffing([1,5,5,9]), [2]*4+[3]*4+[2]*4)
        with self.assertRaises(ValueError):
            run.staffing([10])
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/"rosters.csv"
            f.write_text("roster,rn_blocks,pct_blocks\nbad,1,5\n")
            with self.assertRaises(ValueError):
                run.read_plans(f)

    def test_coverage_does_not_count_the_same_backlog_twice(self):
        trace, r=run.simulate([8,4,0],[1,1,1],"RN")
        self.assertEqual([x["uncovered"] for x in trace],[4,0,0])
        self.assertEqual((r["wait_hours"],r["gap_hours"],r["closing"]),(8,1,0))

    def test_missing_or_duplicate_hours(self):
        lines=(run.ROOT/"arrivals.csv").read_text().splitlines()
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder)/"bad.csv"
            for case in (lines[:-1],lines+[lines[1]],lines[:1]+["West,1,1,-3,5"]+lines[2:]):
                f.write_text("\n".join(case))
                with self.assertRaises(ValueError):
                    run.read_days(f)


if __name__ == "__main__":
    unittest.main()
