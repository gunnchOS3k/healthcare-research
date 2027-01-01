"""Run from this directory with python3 -B -m unittest discover -v."""
from decimal import Decimal
from fractions import Fraction
from itertools import product
import unittest
from verify import read, report, LOCAL, ROOT


class Primary(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(report().encode(), (ROOT / "checks.csv").read_bytes())

    def test_wave_and_abstract_totals_do_not_merge(self):
        rows = {r["stage"]: r for r in read(ROOT / "flow.csv")}
        for stage in ("received", "included_raw", "included_weighted"):
            row = rows[stage]
            self.assertEqual(sum(int(row["wave"+str(y)]) for y in (2021, 2022, 2023)), int(row["overall"]))
        n = int(rows["included_raw"]["overall"])
        self.assertEqual(n, 952+3353)
        self.assertEqual(n-int(rows["abstract"]["overall"]), 106)
        self.assertEqual(int(rows["received"]["overall"])-n, 307)
        self.assertEqual(int(rows["included_weighted"]["overall"]), 2429 + 8550)

    def test_percentages_using_integer_half_up(self):
        rows = read(ROOT / "checks.csv")
        self.assertEqual(len(rows), 4)
        for row, a, b, expected in zip(rows, (2429,952,1416,1416), (8550,3353,2667,2667), (221,221,347,347)):
            self.assertEqual((int(row["numerator"]), int(row["denominator"])), (a, a+b))
            self.assertEqual((2000*a+a+b)//(2*(a+b)), expected)
            self.assertEqual(Fraction(row["rounded_pct"])*10, expected)
        self.assertNotEqual(Fraction(952,4305), Fraction(2429,10979))

    def test_sharp_rounding_limits_at_all_corners(self):
        for row in read(ROOT / "checks.csv"):
            a = int(row["numerator"])
            n = int(row["denominator"])
            if not row["reported_pct"]:
                continue
            corners = [Fraction(100*(2*a+i),2*n+i+j) for i,j in product((-1,1), repeat=2)]
            self.assertLess(abs(Fraction(row["low_pct"])-min(corners)), Fraction(1,10**6))
            self.assertLess(abs(Fraction(row["high_pct"])-max(corners)), Fraction(1,10**6))
            t = Fraction(row["reported_pct"])
            delta = Fraction(1,20)
            if row["check"] == "availability_weighted":
                self.assertTrue(t-delta < min(corners) <= max(corners) < t+delta)
                self.assertEqual(row["agreement"], "inside")
            else:
                self.assertTrue(max(corners) < t-delta)
                self.assertEqual(row["agreement"], "outside")

    def test_ph01_tract_and_household_units(self):
        counties = [r for r in read(LOCAL / "areas.csv") if r["geography"].endswith(", Indiana")]
        routes = read(LOCAL / "routes.csv")
        self.assertEqual((len(counties),len(routes)), (3,201))
        for rows in [counties, routes]:
            self.assertEqual(sum(int(r["households"]) for r in rows),307402)
            self.assertEqual(sum(int(r["no_vehicle"]) for r in rows),18435)
        for wait, expected in [(10,(40,71764,3283)), (20,(6,12205,462))]:
            within = [r for r in routes if Decimal(r["route_km"])*60 <= (30-wait)*24]
            actual = len(within), sum(int(r["households"]) for r in within), sum(int(r["no_vehicle"]) for r in within)
            self.assertEqual(actual,expected)
            saved, = [r for r in read(LOCAL / "scenarios.csv") if (r["mode"],r["cutoff_min"],r["wait_min"]) ==
                      ("shuttle","30",str(wait))]
            self.assertEqual(tuple(int(saved[k]) for k in ("eligible_tracts","households","no_vehicle")),actual)

    def test_time_rows_do_not_count_completed_journeys(self):
        paths = read(ROOT / "../travel_access/results/travel.csv")
        scope = [r for r in paths if [r[k] for k in ("day","link_cap","grid","stress")] == ["Tue","30","15","main"]]
        self.assertEqual({r["choice"]: int(r["wait_for_two"]) for r in scope}, {"fixed":160,"flexible":105})
        self.assertEqual({r["protected_90"] for r in scope},{"1"})
        self.assertEqual({r["verified_routes"] for r in scope},{"0"})


if __name__ == "__main__":
    unittest.main()
