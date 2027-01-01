import unittest,tempfile,csv
from pathlib import Path
from run import option,scheduling,board,main,base
class Audit(unittest.TestCase):
    def test_year_one(self):
        for row in board():
            def value(y,z,cost,fee):
                cash=lambda a:50*min(a*1800*row['conversion'],1000)-fee
                return round(-cost+(cash(y)-4000)/1.05+cash(z)*(1-1.05**-4)/.05/1.05,2)
            k=1-row['downtime']
            self.assertEqual(row['purchase_usd'],value(k*row['initial']*(12-row['months'])/12,row['steady']*k,88000,8000))
            self.assertEqual(row['subscribe_usd'],value(.5,.8,5000,30000))
            self.assertEqual(row['purchase_permitted'],row['capital']>=88000)
            self.assertEqual(row['subscribe_permitted'],row['annual']>=34000)
    def test_threshold(self):
        # Independently solve up to two saturated linear segments using 5% three-year future values.
        for row,ledger in scheduling():
            y=row['uptake']*1800*(1-row['downtime']);x=y*(12-row['months'])/12
            cost=18000*1.05**3+18000*1.05**2+14000*2.05
            pool=row['overtime_h']
            k=cost/(50*(x*1.05**2+2.05*y))
            if y*k>pool:k=(cost/50-2.05*pool)/(x*1.05**2) if x>0 else 2
            if k>1 or k*x>pool:self.assertEqual(row['threshold'],'unreachable')
            else:self.assertAlmostEqual(float(row['threshold']),k,9)
            self.assertTrue(all(0<=f[2]<=min(f[1],pool) for f in ledger))
            if row['months']==12:self.assertEqual(ledger[0][3],-18000)
            if not row['conversion']:self.assertEqual(row['decision'],'retain')
    def test_failure_and_bounds(self):
        args=[3,.05,18000,14000,4000,50,1800,1000,.5,.5,0,0,.55,18000,18000]
        self.assertTrue(option(*args)[1])
        args[-1]-=1
        self.assertFalse(option(*args)[1])
        args[10]=13
        with self.assertRaises(ValueError):option(*args)
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            main(Path(temp))
            for p in (base/'results').glob('*.csv'):self.assertEqual((Path(temp)/p.name).read_bytes(),p.read_bytes())
