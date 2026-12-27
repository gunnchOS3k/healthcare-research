"""Run from this directory with python3 -m unittest -v."""
import copy
import math
import tempfile
import unittest
from pathlib import Path

import run


class AccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.areas = run.read(run.ROOT / "households.csv")
        cls.sizes = run.read(run.ROOT / "sizes.csv")
        cls.tracts = run.read(run.ROOT / "tracts.csv")
        cls.totals = run.availability(cls.areas, cls.sizes)[2]
        cls.tables = run.analyze()

    def test_percentage_margin_and_fallback(self):
        # 20 of 100, count margins 5 and 10 yield 5² - 0.2² × 10² = 21.
        row = run.describe(dict(zip(run.LABELS, (100, 10, 20, 5))))
        self.assertEqual(row["no_vehicle_pct"], 20)
        self.assertAlmostEqual(row["moe_pp"], math.sqrt(21))
        # A negative radicand uses addition, never absolute value.
        row = run.describe(dict(zip(run.LABELS, (100, 10, 20, 1))))
        self.assertAlmostEqual(row["moe_pp"], math.sqrt(5))
        with self.assertRaises(ValueError):
            run.describe(dict(zip(run.LABELS, (0, 10, 0, 1))))
        with self.assertRaises(ValueError):
            run.describe(dict(zip(run.LABELS, (1, 10, 1, 1))))

    def test_reconcile_and_reweight(self):
        self.assertEqual(len(self.tables["strata"]), 16)
        self.assertEqual(round(self.tables["areas"][0]["standardized_pct"], 4), 23.4051)
        self.assertAlmostEqual(sum(r["reference_weight"] for r in self.tables["strata"][:4]), 1)
        for r in self.tables["areas"]:
            self.assertLessEqual(r["lower_pct"], r["no_vehicle_pct"])
            self.assertLessEqual(r["no_vehicle_pct"], r["upper_pct"])
        groups = copy.deepcopy(self.sizes)
        groups[-1]["households"] = "8602"
        with self.assertRaises(ValueError):
            run.availability(self.areas, groups)
        with self.assertRaises(ValueError):
            run.availability(self.areas, self.sizes[:-1]+self.sizes[:1])

    def test_bad_coordinates_and_counts(self):
        for key, value in (("lat","nan"), ("lon","87.4"), ("B08201_E002","-1"),
                           ("B08201_E002","2000"), ("GEO_ID", self.tracts[1]["GEO_ID"])):
            rows = [dict(self.tracts[0], **{key:value})] + self.tracts[1:]
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                run.origins(rows, self.totals)
        with self.assertRaises(ValueError):
            run.origins(self.tracts[:-1], self.totals)

    def test_geographic_reconciliation(self):
        routes = self.tables["routes"]
        self.assertEqual(len(self.tracts), 206)
        self.assertEqual(len(routes), 201)
        self.assertEqual(sum(r["households"] for r in routes), 307402)
        self.assertEqual(sum(r["no_vehicle"] for r in routes), 18435)
        self.assertEqual([r["hub"] for r in self.tables["hubs"]],["18089","18127","18091"])
        # This Lake origin is closer to the fictional Porter hub.
        self.assertEqual(routes[0]["nearest_hub"], "18127")
        self.assertAlmostEqual(routes[0]["route_km"], 19.62577461, places=6)

    def test_inclusive_threshold(self):
        # 8 modeled km at 24 km/h plus 10 min = exactly 30 min.
        a = dict(lat=0,lon=8/83,households=25,no_vehicle=2)
        b = dict(lat=0,lon=8.00001/83,households=75,no_vehicle=6)
        rows = run.model([a,b],[dict(lat=0,lon=0,hub="A")],detour=1)[1]
        r = next(r for r in rows if r["wait_min"]==10 and r["cutoff_min"]==30)
        self.assertEqual(r["eligible_tracts"],1)
        self.assertEqual(r["no_vehicle_coverage_pct"],25)

    def test_monotonicity_and_denominators(self):
        grid = self.tables["scenarios"]
        self.assertEqual(len(grid),12)
        for wait in (0,10,20):
            for k in ("households","no_vehicle"):
                col = [r[k] for r in grid if r["wait_min"] == wait]
                self.assertEqual(col,sorted(col))
        self.assertEqual([r["no_vehicle"] for r in grid if r["cutoff_min"]==30],
                         [17636,3283,462])
        for k in ("households","no_vehicle"):
            values = [r[k] for r in self.tables["sensitivity"] if r["wait_min"]==10]
            self.assertEqual(values,sorted(values,reverse=True))

    def test_saved_csvs(self):
        with tempfile.TemporaryDirectory() as td:
            run.write(Path(td),run.analyze())
            for name in ("areas","strata","hubs","routes","scenarios","sensitivity"):
                filename = name+".csv"
                self.assertEqual((run.ROOT/"results"/filename).read_bytes(),(Path(td)/filename).read_bytes())


if __name__ == "__main__":
    unittest.main()
