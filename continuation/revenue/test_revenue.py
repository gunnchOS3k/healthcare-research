import unittest
import tempfile
from pathlib import Path
import run
import generate


class Audit(unittest.TestCase):
    def test_replay(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            run.run(root)
            self.assertEqual(len(list(root.glob('*.csv'))),7)
            for path in root.glob('*.csv'):
                self.assertEqual(path.read_bytes(),(run.ROOT/'results'/path.name).read_bytes())

    def test_denials(self):
        data = run.read('HF-03/inputs/denied.csv')
        self.assertEqual(data,[list(map(str,r)) for r in generate.records()])
        for slots in (3,5):
            for kind in ('old','value'):
                rows = list(run.trace(data,slots,kind,30))
                self.assertEqual(len(set(r[0] for r in rows)),360)
                self.assertEqual(sum(r[2] for r in rows if r[6]),143650)
                self.assertTrue(all(r[3]<=r[4]<r[5] for r in rows))
        edge=[['X',1,'coding',400,30,1]]
        self.assertEqual(next(run.trace(edge,1,'old',30))[-1],'paid')
        self.assertEqual(next(run.trace(edge,1,'old',31))[-1],'due')
        with self.assertRaises(ValueError):
            list(run.trace(edge*2,3,'old',7))

    def test_gain(self):
        self.assertEqual(run.value(10,0),-1)
        self.assertEqual(run.value(10,-2),-1)
        self.assertEqual(run.value(10,2),5)
        rows = run.months('HF-04/inputs/bookings.csv')
        self.assertEqual(sum(r[1] for r in rows),1708)
        self.assertEqual(sum(r[2]+r[4] for r in rows),257)

    def test_contracts(self):
        raw = run.months('VC-02/inputs/network.csv')
        for gate, amount in ((90000,45000),(90001,0)):
            values,path = run.account(raw,0,gate,.5,.25,1,40000,3)
            self.assertEqual(values[1],amount)
            self.assertEqual(values[-1],amount-8000)
            self.assertEqual(path[12][2],990)
            self.assertEqual(path[-1][3],amount)
        values,_ = run.account(raw,10,50000,.5,.25,0,40000,0)
        self.assertEqual(values[3],-7500)
        with self.assertRaises(ValueError):
            run.account(raw,0,50000,0,.25,1,40000,3)
