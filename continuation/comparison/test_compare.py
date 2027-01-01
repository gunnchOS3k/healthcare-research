from run import *
import unittest,tempfile
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
class Audit(unittest.TestCase):
    def test_results(self):
        with tempfile.TemporaryDirectory() as t:
            main(Path(t))
            for p in (D/'results').glob('*.csv'):
                self.assertEqual((Path(t)/p.name).read_bytes(),p.read_bytes())
    def test_ledger(self):
        for r in rows(D/'results/GH-02.csv'):
            self.assertAlmostEqual(float(r['payer_extra'])+float(r['provider_net_cost']),105)
        self.assertEqual(balance(read('GH-02'),50,30,'case'),(55,50,-55))
        for rate in [0,20,35,100]:
            for fee in (30,45,60):
                values,trace=finance(read('HP-04'),rate,fee,1)
                instant,_=finance(read('HP-04'),rate,fee,0)
                self.assertEqual(values[-1],instant[-1])
                self.assertEqual(sum(t[3] for t in trace),20400)
                self.assertEqual(sum(t[4] for t in trace)+values[4],fee*values[0])
                if rate==100:self.assertEqual(values[2],'undefined')
    def test_restrictions(self):
        pair=lambda k:{r['setting']:r for r in rows(D/'results'/(k+'.csv'))}
        g=pair('GH-03')
        self.assertEqual([k for k,r in g.items() if k.endswith('all-fields') and r['would_compare']=='1'],['test-d all-fields'])
        self.assertEqual(pair('GH-01')['5 base']['unresolved'],'1')
        self.assertEqual(pair('HP-01')['r4 UK one']['missed_hold'],'1')
        self.assertEqual(pair('GH-05')['x vs s']['order_vs_x'],'lower')
    def test_boundaries(self):
        a=read('GH-04')
        self.assertEqual(journey(a[3],0),(100,200,1,0))
        self.assertEqual(journey(a[1],0),(50,200,1,0))
        with self.assertRaises(ValueError):journey(a[0],-100)
        with self.assertRaises(ValueError):churn({'start':2,'confirmed_exit':2,'unknown':1})
