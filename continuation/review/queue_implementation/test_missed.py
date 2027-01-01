"""Direct event sensitivity. Preserve v1 checks."""
from statistics import mean, stdev
from pathlib import Path
import tempfile
import unittest
import missed
from test_dispatch import calendar, read, rush, scores, ROOT, OUT


class Missed(unittest.TestCase):
    def test_each_missing_outcome(self):
        rows = read(ROOT / "failure.csv")
        initial = {int(r["stale_pct"]): r for r in read(OUT / "decisions.csv")
                   if (r["regime"], r["handoff_min"], r["verify_min"]) == ("usual_short", "10", "15")}
        daily = read(OUT / "primary.csv")
        missed_totals, base_totals, perfect_totals = [], [], []
        for d in range(1, 1025):
            stream = rush("usual_short", d)
            base_totals.append([scores(calendar(stream, c, "bay", 0))[0] for c in (0, 3, 6)])
            missed_totals.append([scores(calendar(stream, c, "desk", 25))[0] for c in (0, 3, 6)])
            perfect_totals.append([scores(calendar(stream, c, "bay", 15))[0] for c in (3, 6)])
        self.assertEqual(len(rows), 25)
        for row in rows:
            pct = int(row["stale_pct"])
            p = pct / 100
            f = int(row["missed_pct"]) / 100
            if not f or not p:
                self.assertEqual(row["mean_min"], initial[pct]["verify_mean_min"])
            gains, relative = [], []
            for day, base, failed, corrected in zip(daily, base_totals, missed_totals, perfect_totals):
                delta = failed[0] - base[0]
                for k in (1, 2):
                    delta += p * (f * failed[k] + (1 - f) * corrected[k-1] - base[k])
                gains.append(delta / 6)
                relative.append(delta / 6 - p * float(day["direct_p1"]) - (1-p)*float(day["direct_p0"]))
            self.assertAlmostEqual(mean(gains), float(row["mean_min"]), places=9)
            self.assertAlmostEqual(mean(relative), float(row["vs_direct"]), places=9)
            self.assertAlmostEqual(stdev(gains)/32, float(row["mcse"]), places=9)
            self.assertAlmostEqual(stdev(relative)/32, float(row["vs_direct_mcse"]), places=9)
            self.assertAlmostEqual((25 + 2*p*(15 + 10*f)) / 6, float(row["unavailable_min"]))
            region = row["beats_both_f"]
            inside = region != "empty" and f < float(region.split(",")[1][:-1])
            self.assertEqual(inside, max(mean(gains), mean(relative)) < 0)

    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            fresh = Path(tmp) / "failure.csv"
            missed.run(fresh)
            self.assertEqual(fresh.read_bytes(), (ROOT / "failure.csv").read_bytes())


if __name__ == "__main__":
    unittest.main()
