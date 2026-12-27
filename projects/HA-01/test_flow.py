"""Run from this directory with python3 -m unittest -v."""
import csv
import random
import tempfile
import unittest
from pathlib import Path

import run


class FlowTests(unittest.TestCase):
    def test_overtaking_and_cleaning(self):
        # With two desks, the later arrival can be first into the single bay.
        visits = [run.Visit(0, 12, 30), run.Visit(1, 5, 40), run.Visit(2, 6, 35)]
        events = run.simulate(visits, 2, 1)
        self.assertEqual(events, [
            run.Event(2, 1, 1, 6, 6, 46, 56),
            run.Event(1, 0, 0, 12, 56, 86, 96),
            run.Event(3, 2, 6, 12, 96, 131, 141),
        ])
        metrics = run.measures(events)
        self.assertEqual(metrics["person_min"], 132)
        self.assertEqual(metrics["total_min"], 44)

    def test_inclusive_close_and_final_turnover(self):
        events = run.simulate([run.Visit(470, 20, 110), run.Visit(471, 20, 110)], 2, 2)
        metrics = run.measures(events)
        self.assertEqual(metrics["departed_by_close"], 1)
        self.assertEqual(metrics["remaining"], 1)
        self.assertEqual(metrics["overrun_min"], 11)

    def test_empty_and_invalid_capacity(self):
        self.assertTrue(all(v == 0 for v in run.measures(run.simulate([], 2, 6)).values()))
        with self.assertRaises(ValueError):
            run.simulate([], 0, 1)
        with self.assertRaises(ValueError):
            run.simulate([], 1, 0)

    def test_daily_conservation_and_staffed_limits(self):
        visits = run.generate(random.Random(180), 2)
        for desks, bays in run.POLICIES.values():
            events = run.simulate(visits, desks, bays)
            self.assertEqual(sorted(e.visit for e in events), list(range(1, 1 + len(visits))))
            for e in events:
                self.assertEqual(list(e[1:]), sorted(e[1:]))
                self.assertLessEqual(sum(o.intake_start <= e.intake_start < o.intake_end
                                         for o in events), desks)
                self.assertLessEqual(sum(o.bay_start <= e.bay_start < o.bay_ready
                                         for o in events), bays)
            m = run.measures(events)
            self.assertEqual(m["visits"], m["departed_by_close"] + m["remaining"])
            self.assertAlmostEqual(m["total_min"] * len(visits), m["person_min"])

    def test_pairing_and_surge(self):
        tables = run.experiment(5, 14)
        self.assertEqual(tables, run.experiment(5, 14))
        inputs = {}
        for e in tables["day_one"]:
            key = e["demand"], e["policy"]
            inputs.setdefault(key, {})[e["visit"]] = (
                e["arrival"], round(e["intake_end"] - e["intake_start"], 8),
                round(e["departure"] - e["bay_start"], 8))
        for demand in ("usual", "surge"):
            for policy in run.POLICIES:
                self.assertEqual(inputs[demand, "current"], inputs[demand, policy])
        for visit, values in inputs["usual", "current"].items():
            self.assertEqual(values, inputs["surge", "current"][visit])

    def test_interval_uses_paired_day_differences(self):
        a = [{"total_min": 99}, {"total_min": 4}]
        b = [{"total_min": 100}, {"total_min": 7}]
        # Two paired differences of -1 and -3 yield mean -2 and standard error 1.
        result = run.paired(a, b)
        self.assertAlmostEqual(result["difference_min"], -2)
        self.assertAlmostEqual(result["mcse_min"], 1)
        self.assertAlmostEqual(result["upper_min"], -0.04)
        self.assertEqual(result["better_days"], 2)
        with self.assertRaises(ValueError):
            run.paired(a, b[:1])

    def test_wait_boundary_and_pair_order(self):
        fixture = [run.Event(1, 0, 30, 40, 70, 90, 100),
                   run.Event(2, 0, 31, 40, 70, 90, 100)]
        self.assertEqual(run.long_waits(fixture), 1)
        self.assertEqual(run.long_waits([]), 0)
        grid = run.frontier(5, 13, [50, 100])
        for row in grid:
            self.assertAlmostEqual(row["bay_min"] - row["intake_min"], row["difference_min"])
            self.assertEqual(row["better_days"] + row["worse_days"] + row["tied_days"], 5)
            self.assertAlmostEqual(row["bay_long_pct"], row["bay_long"] * 100 / row["visits"])

    def test_reference_csvs_and_effect_direction(self):
        tables = run.reference()
        self.assertEqual(len(tables["daily"]), 4000)
        self.assertEqual(len(tables["frontier"]), 22)
        for key in ("frontier", "recheck"):
            at80 = next(r for r in tables[key] if r["demand"]=="usual" and r["stay_pct"]==80)
            self.assertLess(at80["lower_min"], 0)
            self.assertGreater(at80["upper_min"], 0)
            self.assertLess(at80["bay_long_pct"], at80["intake_long_pct"])
        for r in tables["case_mix"]:
            point = next(pt for pt in tables["frontier"] if pt["demand"]==r["demand"]
                         and pt["stay_pct"]==100*r["stay_scale"])
            self.assertEqual(point["difference_min"],r["difference_min"])
        for row in tables["case_mix"]:
            self.assertAlmostEqual(row["bay_total_min"] - row["intake_total_min"],
                                   row["difference_min"])
            self.assertEqual(row["difference_min"] < 0, row["stay_scale"] == 1)
        self.assertEqual(tables["paired"][3]["better_days"], 458)
        self.assertAlmostEqual(tables["paired"][3]["difference_min"], -11.807525, places=5)
        with tempfile.TemporaryDirectory(dir=run.ROOT) as tmp:
            run.save(Path(tmp), tables)
            for name in tables:
                path = run.ROOT / "results" / (name + ".csv")
                with path.open(newline="", encoding="utf-8") as ref, (
                        Path(tmp) / path.name).open(newline="", encoding="utf-8") as actual:
                    self.assertEqual(list(csv.reader(ref)), list(csv.reader(actual)), name)


if __name__ == "__main__":
    unittest.main()
