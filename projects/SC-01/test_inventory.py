"""Regression, conservation and independent hand checks."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import run


class InventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = run.load(run.HERE/"inputs.json")
        cls.tables = run.analyze(cls.p)

    def test_one_receipt_beyond_horizon(self):
        p = dict(self.p, initial_units=15)
        trace = []
        r = run.simulate(p,[(10,True,False),(5,False,False),(12,False,False)],
                         5,"split","independent",420,trace)
        self.assertEqual([d["receipts"] for d in trace], [0,0,20])
        self.assertEqual((r["lost"],r["end_stock"],r["end_pipeline"]),(0,8,20))
        self.assertEqual(r["holding_usd"],.52)
        self.assertEqual(r["committed_usd"],420)

    def test_insufficient_budget(self):
        p = dict(self.p, initial_units=10)
        path = [(10,False,False)]*3
        r = run.simulate(p,path,0,"split","independent",419)
        self.assertEqual((r["committed_usd"],r["blocked_days"],r["lost"]),(0,1,20))

    def test_matching_and_mass_balance(self):
        for r in self.tables["trials"]:
            lot_price = 400 if r["source"]=="single" else 420
            self.assertLessEqual(r["committed_usd"], r["budget_usd"])
            self.assertEqual(r["committed_usd"] % lot_price, 0)
            bought = 40*r["committed_usd"]//lot_price
            self.assertEqual(100+bought, r["demand"]-r["lost"]+r["end_stock"]+r["end_pipeline"])
        for i in range(100):
            self.assertEqual(len({r["demand"] for r in self.tables["trials"][i::100]}),1)

    def test_policy_decisions(self):
        a = self.tables["decisions"]
        self.assertEqual(len(a),18)
        self.assertEqual(len(self.tables["trials"]),6000)
        self.assertEqual([r["fewest_shortages"] for r in a if r["minimum_fill_pct"]==98],
                         ["none","none","split-110","single-110","split-110","split-110"])
        self.assertEqual(self.tables["ledger"][1]["commitment_usd"],400)

    def test_pairing(self):
        sample = lambda x:{"shortage_days":x}
        q = run.contrast([sample(1),sample(5)], [sample(0),sample(2)])
        self.assertEqual((q["split_minus_single"],q["mcse"]),(-2,1))
        with self.assertRaises(ValueError):
            run.contrast([sample(1)],[])

    def test_reject_odd_lot(self):
        with TemporaryDirectory() as t:
            f=Path(t)/"bad.json"
            f.write_text(json.dumps(dict(self.p,lot=41)),encoding="utf8")
            with self.assertRaises(ValueError):
                run.load(f)

    def test_reproduction(self):
        with TemporaryDirectory() as t:
            run.save(Path(t), self.tables)
            for name in ("policies","paired","trials","ledger","decisions"):
                f = name+".csv"
                self.assertEqual((Path(t)/f).read_bytes(),(run.HERE/"results"/f).read_bytes())


if __name__ == "__main__":
    unittest.main()
