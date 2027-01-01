from pathlib import Path
from itertools import combinations
from fractions import Fraction as F
import csv,tempfile,unittest
import calendar_cost as m

def read(file):
    with (m.D/'results'/(file+'.csv')).open() as f:return list(csv.DictReader(f))
def direct(u,lag,down,pool,x,width,peak):
    # Different representation: start a separate account for each calendar window.
    hours={};overtime={}
    for mi in range(36):
        key=mi//width
        hours[key]=hours.get(key,0)+(mi>=lag)*150*u*(1-down)*x
        overtime[key]=overtime.get(key,0)+pool*(4 if mi%12+1 in peak else 1)/24
    end=-18000
    for y in range(3):
        cash=50*sum(min(hours[j],overtime[j]) for j in range(y*12//width,(y+1)*12//width))
        end=end*1.05+cash-14000-4000*(y==0)
    return end/1.05**3

class Timing(unittest.TestCase):
    def test_repeat(self):
        with tempfile.TemporaryDirectory() as t:
            m.experiment(Path(t))
            data=lambda p:{x.name:x.read_bytes() for x in p.glob('*.csv')}
            self.assertEqual(data(Path(t)),data(m.D/'results'))
    def test_windows(self):
        for rule in m.RULES:
            for lag in (0,6,12):
                sets=m.groups(rule,lag)
                self.assertEqual(sorted(months for z in sets.values() for months in z),list(combinations(range(1,13),4)))
                for sig in sets:
                    self.assertEqual([sum(v for v,_ in z) for z in sig],[12-lag,12])
                    self.assertEqual([sum(c for _,c in z) for z in sig],[24,24])
    def test_full_ledgers(self):
        # Recompute all calendars for each decision where the sign depends on placement.
        a=[r for r in read('comparisons') if r['decision_coverage']=='some']
        self.assertEqual(len(a),3)
        for r in a:
            ledger=[direct(float(r['uptake']),int(r['delay_months']),float(r['downtime']),int(r['paid_pool_h']),float(r['conversion']),3,p) for p in combinations(range(1,13),4)]
            self.assertEqual(sum(v>0 for v in ledger),int(r['positive_calendars']))
            self.assertAlmostEqual(min(ledger),float(r['lowest_usd']),delta=.005)
            self.assertAlmostEqual(max(ledger),float(r['highest_usd']),delta=.005)
    def test_bounds(self):
        for r in read('classes'):
            p=tuple(map(int,r['first_calendar'][1:].split('-')))
            args=(float(r['uptake']),int(r['delay_months']),float(r['downtime']),int(r['paid_pool_h']))
            cash=lambda x:direct(*args,x,{'annual':12,'quarter':3,'month':1}[r['window']],p)
            self.assertLess(cash(0),0)
            if r['threshold_exact']=='unreachable':self.assertLess(cash(1),0)
            else:
                k=float(F(r['threshold_exact']))
                self.assertAlmostEqual(cash(k),0,delta=.0000001)
                self.assertLess(cash(k-.00001),0)
                if k<.99999:self.assertGreater(cash(k+.00001),0)
        self.assertEqual(m.crossing(((m.COST,m.COST),)),1)
        self.assertIsNone(m.crossing(((m.COST,m.COST-1),)))
        self.assertIsNone(m.crossing(((0,0),)))
    def test_decisions(self):
        rows=read('comparisons')
        self.assertEqual(len(rows),432)
        for r in rows:
            if r['paid_pool_h']=='250' or float(r['conversion'])==0:self.assertEqual(r['decision_coverage'],'none')
        for start in range(0,432,12):
            blocks=[rows[start+4*i:start+4*(i+1)] for i in range(3)]
            for key in ('positive_calendars','lowest_usd','highest_usd'):
                cols=[[float(r[key]) for r in z] for z in blocks]
                self.assertTrue(all(sorted(z)==z for z in cols))
                self.assertTrue(all(tuple(sorted(z,reverse=True))==z for z in zip(*cols)))
    def test_budgets(self):
        self.assertTrue(m.permitted(m.A))
        self.assertFalse(m.permitted(dict(m.A,capital_limit_usd=17999)))
        self.assertFalse(m.permitted(dict(m.A,operating_limit_usd=17999)))
        for lag,h in [(5,(1,2,3,4)),(0,(1,1,2,3)),(12,(2,4,5,13))]:
            self.assertRaises(ValueError,m.signature,'quarter',lag,h)
        self.assertRaises(ValueError,m.value,(),1.01)
    def test_chart(self):
        import chart
        self.assertEqual((m.D/'chart.html').read_text(),chart.render())
