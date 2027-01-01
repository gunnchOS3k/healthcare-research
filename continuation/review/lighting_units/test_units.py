"""Independent arithmetic on recorded tables and negative controls."""
import csv
from decimal import Decimal as D
from fractions import Fraction
from itertools import product
from pathlib import Path
import unittest

import audit

ROOT = Path(__file__).resolve().parent


def read_table(name):
    with (ROOT / name).open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class Reconciliation(unittest.TestCase):
    def test_frozen_inputs_and_byte_replay(self):
        generated = audit.build()
        self.assertEqual(set(generated), {"scales.tsv", "power.tsv", "decision.tsv"})
        for name, body in generated.items():
            self.assertEqual(body.encode(), (ROOT / name).read_bytes())

    def test_fixed_clock_direct_by_minutes(self):
        # Daily active minutes and nominal W, recomputed with no clock differences.
        self.assertEqual([int(r["minutes"]) for r in read_table("table4.tsv")],
                         [390, 90, 120, 240, 480, 120])
        for r in read_table("scales.tsv"):
            base = D(816) * 930 * int(r["days"]) / 60000
            self.assertEqual(base, D(r["annual_fixed34_kWh"]))
            if r["rule"] in ("nearest100", "exact"):
                self.assertEqual(r["status"], "empty")
                continue
            if r["rule"] == "first_touch":
                self.assertLess(abs(D(r["halfwidth"]) * 3 - 500), D("0.000000002"))
                continue
            possible = [n for n in range(1, 100)
                        if abs(base * n - 138500) <= 250 and abs(base * n / 2 - 69000) <= 250]
            self.assertEqual(possible, [30] if r["days"] == "365" else [])
            self.assertEqual(r["whole_multipliers"], ",".join(map(str, possible)) or "none")
            for edge, target in (("scale_lo", 138250), ("scale_hi", 138500)):
                self.assertLess(abs(base * D(r[edge]) - target), D("0.000003"))

    def test_common_scale_can_fit_without_being_identified(self):
        # Strict interiors avoid endpoint rounding conventions. Same untuned
        # reports and both % directions at two different real multipliers.
        for factor in (D("29.97"), D("30")):
            base = D("4.61652") * 1000 * factor
            controlled = base * D("0.593")
            self.assertEqual([500 * round(v / 500) for v in (base, base / 2, controlled)],
                             [138500, 69000, 82000])
            self.assertEqual([round((controlled - v) * 100 / v) for v in (base, base / 2)],
                             [-41, 19])

    def test_independent_ratios_and_daypart_bounds(self):
        # Enumerate every whole printed unit inside both fixed tolerances.
        common = [n for n in range(138250, 138751) if abs(n / 2 - 69000) <= 250]
        # The continuous endpoints coincide with integers on this input.
        amount_limits = (D(81750) / max(common), D(82250) / min(common))
        # Grid of relative changes in tenths of a percentage point on both bases.
        possible = [D(n) / 10000 for n in range(10001)
                    if 5850 <= n <= 5950 and 11850 <= 2 * n <= 11950]
        limits = {"amounts": amount_limits, "percentages": (min(possible), max(possible)),
                  "both": (min(possible), amount_limits[1])}
        nominal = (4, 19, 55, 22)
        profiles = [q for q in product(*[range(n * 2 - 1, n * 2 + 2) for n in nominal])
                    if sum(q) == 200 and 147 <= sum(q[1:3]) <= 149]
        labels = ("06:30-08:00", "08:00-10:00", "10:00-14:00", "14:00-22:00")
        rows = read_table("power.tsv")
        self.assertEqual({(r["basis"], r["band"]) for r in rows}, set(product(limits, labels)))
        for r in rows:
            index = labels.index(r["band"])
            for edge, col, x in zip(("low", "high"), ("min_W", "max_W"), limits[r["basis"]]):
                witness = tuple(2 * D(s) for s in r[edge + "_share_witness_pct"].split(","))
                self.assertIn(witness, profiles)
                share = (min if col == "min_W" else max)(q[index] for q in profiles)
                self.assertEqual(share, witness[index])
                # 12,648 Wh daily across the fixed 34. Integrate the segment back.
                observed = D(r[col]) * 34 * (90, 120, 240, 480)[index] / 60
                self.assertLess(abs(observed - 12648 * x * share / 200), D("0.000001"))
                self.assertLess(abs(D(r["x_" + edge]) - x), D("0.000000001"))
            self.assertLess(D(r["max_W"]), 32)
            self.assertEqual(D(r["min_W"]) > D("29.75"), index == 2)
            if index == 2:
                threshold = D(r["fixed_W_at_low_edge_for_29_75"])
                self.assertLess(abs(D(r["min_W"]) * threshold / 24 - D("29.75")), D("0.000001"))
                self.assertTrue(23 < threshold < 24)

    def test_historical_plans_and_consequence(self):
        rows = read_table("decision.tsv")
        self.assertEqual(len(rows), 2)
        for r, mask, cost, expected in zip(rows, (24, 20), (5150, 5850),
                                           (30 * 50 * 3400, 150 * 20 * 2000)):
            saving = (expected + 60 * 30 * 5000) // 1000
            self.assertEqual((int(r["mask"]), int(r["capital_USD"])), (mask, cost))
            self.assertEqual(int(r["fictional_before_kWh"]) - int(r["fictional_after_kWh"]), saving)
            self.assertEqual(saving, int(r["floor_kWh"]))
            self.assertEqual(int(r["literal_drop_unverified"]), 56500)
            self.assertEqual(D(r["continuous_leap_ceiling_kWh"]), D(8784 * 816) / 1000)
            self.assertTrue(D(r["continuous_leap_ceiling_kWh"]) < saving < 56500)
            self.assertEqual([r[k + "_reaches"] for k in ("literal", "scheduled", "continuous")],
                             ["yes", "no", "no"])

    def test_reject_inconsistent_inputs(self):
        data = audit.read()
        for index, field, value in [(1, "from", "06:31"), (4, "minutes", "481"),
                                    (2, "tunable_share_pct", "18"), (5, "tunable_share_pct", "1")]:
            clock = read_table("table4.tsv")
            clock[index][field] = value
            with self.assertRaises(ValueError):
                audit.bands(data, clock)
        with self.assertRaises(ValueError):
            audit.ratios(dict(data, reduced=Fraction(60000)))
        with self.assertRaises(ValueError):
            audit.ratios(dict(data, reduced_pct=Fraction(-19)))
        with self.assertRaises(ValueError):
            audit.controls(dict(data, hours=Fraction(24)))


if __name__ == "__main__":
    unittest.main()
