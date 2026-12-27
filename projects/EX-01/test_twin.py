from pathlib import Path
import tempfile
import unittest

import run


def toy():
    return [dict(visit=i, arrival=0, intake=1, observation=10) for i in (1, 2, 3, 4)]


class Hospital(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg, cls.days = run.load()
        cls.counts = dict(intake=2, bay=2, reset=1)
        cls.tables = run.experiment(cls.cfg, cls.days)

    def test_tied_departures_and_final_reset(self):
        events = run.simulate(toy(), self.counts, 5, "linked")
        self.assertEqual([e["bay_start"] for e in events], [1, 1, 16, 21])
        self.assertEqual([e["ready"] for e in events], [16, 21, 31, 36])
        self.assertEqual([e["wait_min"] for e in events], [0, 0, 15, 20])
        audit = run.reconcile(events, self.counts, dict(self.cfg, planned_end_min=26),
                              [1, 2, 3, 4], 5, "linked")
        self.assertEqual((audit["done"], audit["remaining"], audit["overrun_min"]), (3, 1, 10))
        self.assertEqual(audit["tracked_usd"], 1632)

    def test_parallel_conflict(self):
        events = run.simulate(toy(), self.counts, 5, "split")
        audit = run.reconcile(events, self.counts, self.cfg, [1, 2, 3, 4], 5, "split")
        self.assertEqual((audit["peak_resets"], audit["short_day"], audit["wait_min"]), (2, 1, 7.5))
        for r in events:
            r["worker"] = 1
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            run.reconcile(events, self.counts, self.cfg, [1, 2, 3, 4], 5, "linked")

    def test_enough_workers_reproduce_parallel_flow(self):
        visits = self.days["surge", 1]
        counts = dict(self.counts, reset=2)
        x, y = [run.simulate(visits, counts, 20, mode) for mode in ("split", "linked")]
        self.assertEqual([e["ready"] for e in x], [e["ready"] for e in y])

    def test_count_defects_and_bad_capacity(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            run.simulate(toy() * 2, self.counts, 5, "linked")
        with self.assertRaisesRegex(ValueError, "imbalance"):
            run.reconcile([], self.counts, self.cfg, [4], 5, "linked")
        with self.assertRaises(ValueError):
            run.simulate(toy(), dict(self.counts, reset=0), 5, "linked")
        with self.assertRaisesRegex(ValueError, "No feasible"):
            run.experiment(dict(self.cfg, payroll_cap_usd=3199), self.days)

    def test_all_days_and_reconciliation(self):
        rows = self.tables["daily"]
        self.assertEqual(len(rows), 1920)
        self.assertEqual(sum(len(v) for v in self.days.values()), 3801)
        self.assertTrue(all(r["visit_gap"] == r["cost_gap_usd"] == 0 for r in rows))
        self.assertFalse(any(r["short_day"] for r in rows if r["model"] == "linked"))
        for r in rows:
            self.assertEqual(r["visits"], len(self.days[r["demand"], r["day"]]))
            self.assertEqual(r["tracked_usd"], 8*r["visits"] +
                             dict(base=3200, intake=3500, bay=3600, reset=3400)[r["plan"]])

    def test_decision_boundary_and_cap(self):
        for r in self.tables["decisions"]:
            self.assertEqual(r["split_pick"], "bay")
            self.assertEqual(r["linked_pick"], "bay" if r["reset_min"] == 10 else "reset")
        cheaper = run.experiment(dict(self.cfg, payroll_cap_usd=3500), self.days)
        self.assertTrue(all(r["linked_pick"] == "reset" and r["split_pick"] == "intake"
                            for r in cheaper["decisions"]))

    def test_new_duration_and_different_days(self):
        subset = {k: v for k, v in self.days.items() if k[1] in (3, 4)}
        changed = run.experiment(dict(self.cfg, reset_minutes=[12]), subset)
        self.assertEqual({(r["reset_min"], r["day"]) for r in changed["ledger"]}, {(12, 3)})
        self.assertEqual(len(changed["decisions"]), 2)

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as temp:
            run.save(Path(temp), self.tables)
            for name in self.tables:
                path = Path(temp) / (name+".csv")
                self.assertEqual(path.read_bytes(), (run.ROOT / "results" / path.name).read_bytes())


if __name__ == "__main__":
    unittest.main()
