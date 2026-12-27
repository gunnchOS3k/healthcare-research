"""Independent arithmetic, policy and reproducibility checks for HF-01."""
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("hf01", HERE / "run.py")
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
        self.base = self.data["base"]

    def test_subscription_by_hand(self):
        entries = list(model.ledger(self.data, self.base, "subscribe"))
        self.assertEqual([e["year"] for e in entries], list(range(6)))
        # Year 1 releases 900 h, removes 495 h of overtime and costs $34k.
        net = [-5000, -9250] + [9600] * 4
        for row, target in zip(entries, net):
            self.assertAlmostEqual(row["net_usd"], target)
        expected = -5000 - 9250 / 1.05 + 9600 * (1 - 1.05**-4) / 0.05 / 1.05
        self.assertAlmostEqual(sum(e["discounted_net_usd"] for e in entries), expected)

    def test_winners_and_limits(self):
        summary, details = model.evaluate(self.data)
        self.assertEqual(len(details), 126)
        winners = [(s["scenario"], s["option"]) for s in summary if s["preferred"]]
        self.assertCountEqual(winners, [
            ("base", "subscribe"), ("low_conversion", "manual"),
            ("slow_adoption", "manual"), ("capital_relief", "purchase"),
            ("operating_freeze", "manual"), ("no_cash_savings", "manual"),
            ("high_conversion", "subscribe"),
        ])
        purchase = next(s for s in summary if s["scenario"] == "base" and s["option"] == "purchase")
        self.assertFalse(purchase["feasible"])
        self.assertEqual(purchase["capital_room_usd"], -18000)
        self.assertEqual(purchase["npv_usd"], 30859.08)

    def test_cap_and_no_double_counting(self):
        case = dict(self.base, conversion=1)
        ledger = list(model.ledger(self.data, case, "purchase"))
        self.assertEqual(ledger[2]["hours_released"], 1440)
        self.assertEqual(ledger[2]["overtime_hours_avoided"], 1000)
        self.assertEqual(ledger[2]["savings_usd"], 50000)
        self.assertEqual(ledger[2]["operating_usd"], 8000)

    def test_threshold_and_unreachable_case(self):
        cutoff = model.threshold(self.data, self.base, "subscribe")
        self.assertAlmostEqual(cutoff, 0.48492981722)
        for delta in [-0.001, 0.001]:
            flows = model.ledger(self.data, dict(self.base, conversion=cutoff+delta), "subscribe")
            self.assertGreater(delta * sum(r["discounted_net_usd"] for r in flows), 0)
        self.data["annual_overtime_hours"] = 0
        self.assertIsNone(model.threshold(self.data, self.base, "subscribe"))

    def test_zero_discount_equal_budgets_and_tie(self):
        self.data["discount_rate"] = 0
        self.base.update(capital_limit=5000, annual_operating_limit=34000)
        summary, _ = model.evaluate(self.data)
        self.assertEqual(summary[1]["npv_usd"], 24150)
        self.assertTrue(summary[1]["preferred"])
        self.base["conversion"] = 0
        self.data["options"]["subscribe"] = model.MANUAL.copy()
        self.assertTrue(model.evaluate(self.data)[0][0]["preferred"])

    def test_reject_invalid_inputs(self):
        for change in ({"conversion": 1.01}, {"capital_limit": -1}, {"adoption_y1": True},
                       {"adoption_y1": float("nan")}, {"typo": 10}):
            self.data["overrides"]["invalid"] = change
            with self.assertRaises(ValueError):
                model.evaluate(self.data)

    def test_calculator_has_same_reference_inputs(self):
        markup = (HERE / "calculator.html").read_text(encoding="utf-8")
        data = re.search(r'<script id="stock" type="application/json">(.*?)</script>', markup, re.S)
        self.assertEqual(json.loads(data.group(1)), self.data)

    def test_reproduce_committed_tables(self):
        with tempfile.TemporaryDirectory() as directory:
            results = model.evaluate(self.data)
            for name, rows in zip(("decisions.csv", "budget.csv"), results):
                target = Path(directory) / name
                model.write_csv(target, rows)
                self.assertEqual(target.read_bytes(), (HERE / "results" / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
