from fractions import Fraction as F
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import run


class Workforce(unittest.TestCase):
    def setUp(self):
        self.groups = run.read(run.ROOT / "cohorts.csv")
        self.tables = run.analysis(self.groups)

    def test_checked_in_results(self):
        with TemporaryDirectory() as path:
            dest = Path(path)
            run.write(self.tables, dest)
            for name in self.tables:
                f = name + ".csv"
                self.assertEqual((dest/f).read_bytes(), (run.ROOT/"results"/f).read_bytes(), name)

    def test_distinct_denominators(self):
        summary = self.tables["cohorts_summary"]
        low, high = [r for r in summary if r["unit"] == "Pooled"]
        self.assertEqual(high["exit_pct"] - low["exit_pct"], F(13, 5))
        self.assertEqual(low["respondent_yes_pct"], F(11000, 425))
        self.assertEqual((low["missing"], high["missing"]), (75, 150))
        self.assertEqual(high["low_pct"] - low["high_pct"], F(-24, 5))
        self.assertEqual(high["high_pct"] - low["low_pct"], F(201, 5))

    def test_alternative_population(self):
        g = dict(self.groups)
        g["North", "5+"] = (400, 44, 280, 135)
        common = run.analysis(g)["common_mix"]
        self.assertEqual([common[i]["difference_pp"] for i in (0, 5, 10)], [-1, 0, 1])

    def test_mix_grid(self):
        grid = self.tables["exit_grid"]
        self.assertEqual(len(grid), 363)
        for r in grid:
            self.assertEqual(r["difference_pp"], r["within_pp"] +
                             F(6 * (r["north_high_pct"] - r["north_low_pct"]), 100))
        self.assertEqual(sum(r["reversal"] for r in grid), 90)
        self.assertTrue(all(r["difference_pp"] == -1 for r in self.tables["common_mix"]))

    def test_counting_with_unequal_sizes(self):
        for n1, n2 in product((5, 7, 11), (6, 8)):
            lower = run.summarize("A", "0-4", (n1, 0, 3, 2))
            upper = run.summarize("B", "5+", (n2, 0, 4, 1))
            for r in run.response_grid(lower, upper):
                a = r["low_missing_yes"]
                gaps = [F(1+b, n2)-F(2+a, n1) for b in range(n2-4+1)]
                self.assertEqual(r["negative"], sum(x < 0 for x in gaps))
                self.assertEqual(r["positive"], sum(x > 0 for x in gaps))
                self.assertEqual(r["zero"], gaps.count(0))

    def test_grid_matches_direct_enumeration(self):
        for r in self.tables["response_grid"]:
            gaps = [161 + b - 110 - r["low_missing_yes"] for b in range(151)]
            self.assertEqual(r["zero"], gaps.count(0))
            self.assertEqual(r["negative"], sum(v < 0 for v in gaps))
            self.assertEqual(r["positive"], sum(v > 0 for v in gaps))
            self.assertEqual(r["high_tie_yes"], gaps.index(0) if 0 in gaps else "")

    def test_bad_input(self):
        lines = (run.ROOT / "cohorts.csv").read_text().splitlines()
        with TemporaryDirectory() as path:
            dest = Path(path) / "cases.csv"
            for case in (lines[:-1], lines+[lines[-1]], lines[:1]+["North,0-4,5,0,2,4"]+lines[2:]):
                dest.write_text("\n".join(case))
                with self.assertRaises(ValueError):
                    run.read(dest)


if __name__ == "__main__":
    unittest.main()
