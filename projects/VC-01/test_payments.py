import csv
import tempfile
import unittest
from pathlib import Path

import run


class Ledger(unittest.TestCase):
    def setUp(self):
        self.rows = run.read_months()

    def test_simple_annual_book(self):
        # Constant adjusted receipts 14,560, costs 13,500, settlement 6,000.
        rows = [dict(month=m, members=1000, visits=100, process_pct=90,
                     outside_dollars=9000) for m in range(1, 13)]
        s, ledger = run.scenario(rows, "linked", 1, 50, 100)
        self.assertEqual(s["margin"], 18720)
        self.assertEqual(s["pending12"], 20560)
        self.assertEqual(ledger[0]["closing"], 16500)
        self.assertEqual(ledger[12]["ordinary_paid"], 14560)
        self.assertEqual(ledger[13]["adj_paid"], 6000)
        self.assertEqual(s["close16"], 48720)

    def test_signed_repayment(self):
        s, ledger = run.scenario(self.rows, "linked", 0, 50, 120)
        self.assertEqual(ledger[0]["ordinary_paid"], 13171.2)
        self.assertEqual(ledger[11]["adj_earned"], -8400)
        self.assertEqual(ledger[11]["adj_paid"], 0)
        self.assertEqual(ledger[12]["adj_paid"], -8400)
        self.assertEqual(s["pending12"], -8400)
        self.assertEqual(s["margin"], -1268.8)

    def test_lag_and_reconciliation(self):
        for share in run.SHARES:
            for scale in run.OUTSIDE:
                margins = set()
                for lag in run.LAGS:
                    s, ledger = run.scenario(self.rows, "linked", lag, share, scale)
                    margins.add(s["margin"])
                    self.assertAlmostEqual(s["close12"] + s["pending12"], s["close16"])
                    self.assertAlmostEqual(s["close16"] - run.OPENING, s["margin"])
                    total = 0
                    for row in ledger:
                        total += row["net_earned"]
                        self.assertAlmostEqual(row["closing"] + row["pending"], run.OPENING + total)
                self.assertEqual(len(margins), 1)

    def test_workbook(self):
        with (run.HERE / "starter.csv").open(newline="") as f:
            sheet = list(csv.reader(f))
        self.assertEqual(sheet, [list(map(str, row)) for row in run.workbook(self.rows)])
        self.assertEqual(sum(v.startswith("=") for row in sheet for v in row), 208)
        self.assertEqual(sheet[1][18:], ["3", "50", "100", "30000"])

    def test_bounds(self):
        with self.assertRaises(ValueError):
            run.scenario(self.rows, "linked", 4, 50, 100)
        with self.assertRaises(ValueError):
            run.scenario(self.rows, "visit", 1, 100, 100)

    def test_reproduction(self):
        tables = run.analyze(self.rows)
        self.assertEqual(len(tables["summary"]), 28)
        self.assertEqual(len(tables["cash"]), 448)
        with tempfile.TemporaryDirectory() as tmp:
            run.export(Path(tmp), tables)
            for name in tables:
                self.assertEqual((Path(tmp)/(name+".csv")).read_bytes(),
                                 (run.HERE/"results"/(name+".csv")).read_bytes())


if __name__ == "__main__":
    unittest.main()
