import csv
import tempfile
import unittest
from pathlib import Path

import generate
import run


class Replay(unittest.TestCase):
    def test_source(self):
        days = run.read_cases()
        self.assertEqual([(d, i, p, q) for d, cases in days.items()
                          for i, (p, q) in enumerate(cases, 1)], list(generate.lists()))
        self.assertEqual([sum(len(c) == n for c in days.values()) for n in (4, 5, 6)], [56, 65, 79])

    def test_block_and_no_phantom_turnover(self):
        cases = [(70, 150), (70, 90), (50, 80), (60, 40)]
        outcome, events = run.simulate(cases, 1, 0)
        self.assertEqual(events[1]["blocked"], 70)
        self.assertEqual(events[2]["status"], "late")
        self.assertEqual(events[2]["ready_after"], 230)
        self.assertEqual(events[3]["candidate"], 240)
        self.assertEqual(outcome["blocked"], 80)
        self.assertEqual(run.simulate(cases, 2, 0)[0]["cancelled"], 0)

    def test_boundaries_and_final_cleanup(self):
        events = run.simulate([(115, 1), (60, 1)], 1, 0)[1]
        self.assertEqual(events[1]["delay"], 45)
        self.assertEqual(run.simulate([(116, 1), (60, 1)], 1, 0)[0]["late"], 1)
        outcome, events = run.simulate([(62, 1)] * 6, 1, 2)
        self.assertEqual(events[-1]["candidate"], 410)
        self.assertEqual(outcome["overtime"], 2)
        self.assertEqual(run.simulate([(62, 1)] * 6, 1, 3)[0]["cutoff"], 1)

    def test_rotation_and_paired_ratio(self):
        self.assertEqual(run.rotate([(2, 3), (4, 7), (8, 9)]), [(2, 7), (4, 9), (8, 3)])
        rows = [dict(scheduled=2, cancelled=1, overtime=0), dict(scheduled=4, cancelled=2, overtime=0)]
        base = [dict(r, cancelled=0) for r in rows]
        self.assertEqual(run.paired(rows, base), dict(delta60=30, lower60=30, upper60=30))

    def test_grid_and_reproduction(self):
        tables = run.analyze(run.read_cases())
        self.assertEqual(len(tables["frontier"]), 36)
        for r in tables["frontier"]:
            self.assertEqual(r["completed"] + r["cancelled"], 1023)
            self.assertEqual(r["cancelled"], r["late"] + r["cutoff"])
            self.assertAlmostEqual(r["score60"] - r["score15"], 45*r["cancelled"]/1023)
        with tempfile.TemporaryDirectory() as tmp:
            run.export(Path(tmp), tables)
            for name in tables:
                self.assertEqual((Path(tmp)/(name+".csv")).read_bytes(),
                                 (run.HERE/"results"/(name+".csv")).read_bytes())

    def test_reject_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"invalid.csv"
            path.write_text("day,position,procedure_min,recovery_min\n1,2,2,5\n2,1,2,5\n")
            with self.assertRaises(ValueError):
                run.read_cases(path)


if __name__ == "__main__":
    unittest.main()
