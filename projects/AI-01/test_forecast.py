from fractions import Fraction as F
from pathlib import Path
import tempfile
import unittest

import generate
import run


class Forecast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = run.read(run.ROOT/"demand.csv")
        cls.tables = run.backtest(cls.data)

    def test_all_files_and_seeded_input(self):
        self.assertEqual(list(generate.generate()), self.data)
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)
            run.write(self.tables, dest)
            for name in self.tables:
                f = name + ".csv"
                self.assertEqual((dest/f).read_bytes(), (run.ROOT/"results"/f).read_bytes())

    def test_first_prediction_by_hand(self):
        p, lags = run.predict([r["Meadow"] for r in self.data[:63]])
        self.assertEqual(lags, [56, 7, 21])
        self.assertEqual(p, {"lag7": 7, "mean7": F(25, 7), "weekday4": F(26, 4), "neighbors3": F(19, 3)})

    def test_constant_and_tied_days(self):
        estimates, lags = run.predict([4]*63)
        self.assertEqual(lags, [7, 14, 21])
        self.assertTrue(all(v == 4 for v in estimates.values()))
        with self.assertRaises(ValueError):
            run.predict([1]*62)

    def test_future_change_cannot_reach_past(self):
        clone = [dict(row) for row in self.data]
        clone[80]["Meadow"] = 999
        other = run.backtest(clone)["predictions"]
        original = self.tables["predictions"]
        des = self.data[80]["date"]
        self.assertEqual([r["forecast"] for r in original if r["target"] <= des],
                         [r["forecast"] for r in other if r["target"] <= des])
        self.assertNotEqual([r["forecast"] for r in original],[r["forecast"] for r in other])

    def test_zero_aggregate_and_sign(self):
        a = run.score([dict(actual=0, forecast=2)])
        self.assertEqual([a["mae"],a["bias"],a["wape_pct"],a["shortfall_pct"]], [2,2,"",""])
        b = run.score([dict(actual=2,forecast=3),dict(actual=4,forecast=1)])
        self.assertEqual((b["under_pct"],b["mae"],b["bias"],b["shortfall_pct"]), (50,2,-1,50))

    def test_complete_panel(self):
        rows = self.tables["predictions"]
        self.assertEqual(len(rows), 4*112*4)
        self.assertEqual(len({(r["area"], r["target"],r["model"]) for r in rows}), len(rows))
        for row in self.tables["summary"][:4]:
            self.assertEqual((row["days"],row["actual"]), (448, 14207))
        self.assertEqual(self.tables["summary"][7]["shortfall"],275)

    def test_invalid_dates_or_counts(self):
        lines = (run.ROOT/"demand.csv").read_text().splitlines()
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder)/"bad.csv"
            for case in (lines[:-1], lines[:2]+lines[1:2]+lines[3:],
                         lines[:1]+["2025-01-06,-1,2,3,4"]+lines[2:]):
                f.write_text("\n".join(case))
                with self.assertRaises(ValueError):
                    run.read(f)


if __name__ == "__main__":
    unittest.main()
