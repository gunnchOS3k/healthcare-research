"""Independent schedule checks and regeneration of all F01 tables."""
import csv
from pathlib import Path
import tempfile
import unittest

import run


class ReviewTests(unittest.TestCase):
    def test_short_example_matches_original(self):
        counts = run.load_example(run.HERE / "windows.csv")
        self.assertEqual(counts[0], 60)  # valid zero angular speed
        self.assertEqual(counts[6], 0)  # missing reading
        with (run.HERE / "results.csv").open(encoding="utf-8") as file:
            for row in csv.DictReader(file):
                log = run.process(counts, int(float(row["threshold_pct"])), int(row["width_min"]),
                                  0, check=0, extra=0)
                summary = run.metrics(log)
                held = [r for r in log if r["held"]]
                self.assertEqual("|".join(str(r["minute"]) for r in held), row["held_minutes"])
                self.assertEqual(summary["held"], int(row["held"]))
                self.assertEqual(summary["reviews"], int(row["reviews"]))
                self.assertEqual(summary["mean_lag_sec"], 60 * float(row["mean_lag_min"]))
                self.assertEqual(summary["worst_hold_sec"], 60 * int(row["max_hold_detection_min"]))

    def test_lost_keys_and_zero_threshold_boundary(self):
        values = run.align({3: 57, 1: 54}, duration=3)
        self.assertEqual(values, [54, 0, 57])
        for cutoff, expected in ((90, [0, 1, 0]), (95, [1, 1, 0])):
            self.assertEqual([r["held"] for r in run.process(values, cutoff, 1, 0)], expected)
        self.assertEqual(run.align({}, duration=2), [0, 0])

    def test_invalid_inputs(self):
        for entries in ({0:60}, {61:10}, {1:-1}, {2:61}, {1:True}):
            with self.assertRaises(ValueError):
                run.align(entries)
        for args in (([],95,1,1), ([60],95,0,0), ([60],0,1,0), ([40],95,1,-1)):
            with self.assertRaises(ValueError):
                run.process(*args)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "trace.csv"
            f.write_text((run.HERE / "windows.csv").read_text().replace("7,60,0,\n", "7,60,0,0\n"))
            with self.assertRaises(ValueError):
                run.load_example(f)

    def test_partial_batch_and_work(self):
        rows = run.process([0, 60, 40, 60, 57], 95, 4, 15)
        self.assertEqual([r["ready_sec"] for r in rows], [240, 240, 240, 240, 300])
        self.assertEqual([r["finish_sec"] for r in rows], [325, 325, 325, 325, 345])
        self.assertEqual([r["lag_sec"] for r in rows], [265, 205, 145, 85, 45])
        self.assertEqual(run.metrics(rows)["work_sec"], 105)
        self.assertEqual(run.metrics(rows)["breaches"], 1)

    def test_queue_and_equal_deadline(self):
        batch = run.process([0]*6 + [60]*2, 95, 1, 45)
        self.assertEqual([r["lag_sec"] for r in batch], [75,90,105,120,135,150,140,130])
        self.assertEqual(run.metrics(run.process([0], 95, 1, 150))["breaches"], 0)
        self.assertEqual(run.metrics(run.process([0], 95, 1, 151))["breaches"], 1)

    def test_rotation_preserves_losses(self):
        for pattern, total in zip(run.PATTERNS, (3600, 3240, 3240, 3570, 3210)):
            for shift in range(60):
                self.assertEqual(sum(run.align(run.trace(pattern,shift))), total)
        self.assertEqual(run.align(run.trace("burst", 58))[:5], [0,0,0,0,60])

    def test_factorial_design_and_mechanism(self):
        summary, sessions, events = run.experiment()
        self.assertEqual([len(t) for t in (summary,sessions,events)], [90,5400,180])
        keys = {(r["pattern"], r["threshold_pct"], r["width_min"], r["setup_sec"],
                 r["shift"]) for r in sessions}
        self.assertEqual(len(keys), 5400)
        for row in summary:
            self.assertEqual(row["work_sec"], 300 + row["held"] * 25 +
                             (60//row["width_min"]) * row["setup_sec"])
            if not row["held"]:
                self.assertEqual((row["breach_pct"],row["worst_hold_sec"]), ("",""))
            elif row["width_min"] <= 2:
                self.assertEqual(row["breach_pct"],0)
        worst = next(r for r in summary if r["pattern"]=="burst" and r["threshold_pct"]==95
                     and r["width_min"]==4 and r["setup_sec"]==45)
        self.assertEqual(worst["worst_hold_sec"],345)
        self.assertAlmostEqual(worst["breach_pct"],100*255/360)

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as directory:
            fresh = Path(directory)
            run.save(fresh)
            for name in ("example.csv", "summary.csv", "sessions.csv", "burst.csv"):
                self.assertEqual((fresh / name).read_bytes(),(run.HERE / "results" / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
