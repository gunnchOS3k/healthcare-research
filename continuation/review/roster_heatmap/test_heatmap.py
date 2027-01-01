"""Compare the embedded worked examples with direct arithmetic on original records."""
import csv
import importlib.util
import json
from pathlib import Path
import re
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("hw02_map", HERE / "build.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class Heatmap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (HERE / "index.html").read_text()
        cls.data = json.loads(cls.source.split('id="payload">')[1].split('</script>')[0])

    def test_reconstruct_all_and_links(self):
        self.assertEqual(builder.generate(), (HERE / "index.html").read_bytes())
        files = re.findall('href="([^"]+\\.csv)"', self.source)
        self.assertEqual(len(files), 6)
        for f in files:
            self.assertTrue((HERE / f).is_file())
        for token in ["fetch(", "XMLHttpRequest", "localStorage", "sessionStorage",
                      "https://", "<script src", "document.cookie"]:
            self.assertNotIn(token, self.source)

    def test_east_base_example(self):
        d = self.data["East"]["base"]
        self.assertIn("preset('East','middle','PCT focus','gap',8)", self.source)
        for plan, rn, pct in [("middle", 253, 209), ("PCT focus", 394, 29), ("late", 40, 35)]:
            p = d[plan]
            for role, tasks, hours in [("RN", 676, rn), ("PCT", 941, pct),
                                       ("both", 1617, rn + pct)]:
                self.assertAlmostEqual(p[role]["arrivals"] * 14, tasks)
                self.assertAlmostEqual(p[role]["mean_wait_min"], hours * 60 / tasks)
        self.assertEqual(d["middle"]["both"]["overtime_usd"], 2160 / 14)
        self.assertEqual(d["PCT focus"]["both"]["overtime_usd"], 1740 / 14)

    def test_uncovered_and_old_work(self):
        # H8. Seven new tasks and eight slots leave room for only one older task in net.
        d = self.data["West"]["base"]
        for name, old in (("middle", 3), ("RN focus", 2)):
            self.assertEqual(d[name]["RN"]["hours"][7][1], [old, 7, 8, 8, old - 1, 0])
            self.assertEqual(d[name]["RN"]["hours"][7][0][-1], 0)
        self.assertEqual(d["middle"]["RN"]["hours"][7][0][4], 33 / 14)

    def test_reference_rows_against_day_paths(self):
        with (builder.ROOT / "results/daily.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 672)
        for row in rows:
            p = self.data[row["department"]][row["scenario"]][row["roster"]][row["role"]]
            day = int(row["day"])
            left, waited, short = 0, 0, 0
            for hour in p["hours"]:
                enter, arrivals, slots, done, remain, uncovered = hour[day]
                self.assertEqual(left, enter)
                left += arrivals - done
                self.assertEqual(remain, left)
                waited += remain
                short += max(arrivals - slots, 0)
            self.assertEqual(left, int(row["closing"]))
            while left > 4:
                left -= 4
                waited += left
            self.assertEqual(waited, int(row["wait_hours"]))
            self.assertEqual(short / 4, float(row["gap_hours"]))

    def test_wave_staff_and_distinct_minima(self):
        for dep in self.data.values():
            for scene in dep.values():
                for plan, p in scene.items():
                    self.assertEqual(p["both"]["scheduled_usd"], 1040)
                    for role in ("RN", "PCT"):
                        original = dep["base"][plan][role]["hours"]
                        for i, h in enumerate(p[role]["hours"]):
                            for day in range(1, 15):
                                self.assertEqual(h[day][2], original[i][day][2])
                                self.assertEqual(h[day][1] - original[i][day][1],
                                                 2 if scene is dep["late wave"] and i >= 10 else 0)
                minima = []
                for role in ("RN", "PCT"):
                    low = min(r[role]["gap_hours"] for r in scene.values())
                    minima.append({name for name, r in scene.items() if r[role]["gap_hours"] == low})
                self.assertFalse(minima[0] & minima[1])
        self.assertEqual(self.data["East"]["base"]["PCT focus"]["PCT"]["hours"][4][1][2], 12)


if __name__ == "__main__":
    unittest.main()
