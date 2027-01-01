"""Frozen-file and independent integer checks. No simulated observations."""
from decimal import Decimal as D
import importlib.util
from pathlib import Path
from fractions import Fraction as F
import unittest
import csv

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("f02_read_only",HERE/'check_f02.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def read(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))


class Audit(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(m.audit(),([2186,421,214,74867],(108,36,8)))
        self.assertEqual(m.ORIGINAL.read_bytes(),(HERE.parents[1]/'labs/EX-03/comparison.csv').read_bytes())

    def test_annual_budget_from_manual_and_components(self):
        used=[x for x in read(m.ENTRY) if x['outage']=='0']
        seconds=sum(int(x['manual_s']) for x in used)-4*60*60
        seconds-=sum(int(x['hands_free_s'])+int(x['verify_s'])+20*int(x['mismatch']) for x in used)
        self.assertEqual(seconds,60467)
        # One half-converted second = 5 mills. One fully paid second = 10 mills.
        remaining=5*seconds-300000
        self.assertEqual(remaining,2335)
        net,slack,cost,paid,u,o,e,f,n,q=m.threshold([2186,421,214,74867])
        self.assertEqual((seconds,remaining,remaining,remaining),(net,slack*5,cost*1000,paid*10))
        self.assertEqual((u*2186,o*214,e*421),(467,467,467))
        self.assertEqual(f*421*20,467)
        self.assertEqual(n,23)
        self.assertEqual((remaining-100*n,remaining-100*(n+1)),(35,-65))
        self.assertEqual(q*10*seconds,300000)

    def test_checkpoint_from_raw(self):
        mismatch=[x for x in read(m.ENTRY) if x['outage']=='0' and x['mismatch']=='1']
        affected=mismatch[4::5]
        charge=sum(8+int(x['verify_s']) for x in affected)
        self.assertEqual((len(affected),charge),(84,2108))
        subset=[r for r in read(m.WORK) if
            (r['uptake'],r['repair_s'],r['interrupt_every'],r['policy'])==('100','20','5','checkpoint')]
        self.assertEqual(len(subset),4)
        for r in subset:
            if r['access'] in ('text','both'):
                self.assertEqual(D(r['net_usd'])*1000,2335-5*charge)
            else:
                self.assertEqual((int(r['held']),r['net_usd']),(84,''))
        nonnegative=[r for r in read(m.WORK) if r['net_usd'] and D(r['net_usd'])>=0]
        self.assertEqual({tuple(r[k] for k in ('uptake','repair_s','interrupt_every','net_usd'))
                          for r in nonnegative},{('100','20','0','2.335')})

    def test_spanish_scales(self):
        share,mix,pct,_=m.published()
        self.assertEqual(share*2277744,1032558)
        self.assertEqual(mix*2277744*10,1032558*457+1245186*604)
        self.assertEqual(round(share*1000),453)
        self.assertEqual(round(1000*mix),53736)
        self.assertEqual(round(100*pct),2434)
        self.assertLess(abs(mix-F('53.8')),F('0.1'))
        self.assertGreater(100*(F('60.35')-F('45.75'))/F('60.35'),F('21.85'))
        self.assertLess(F('60.85')-F('47.55'),F('13.35'))

    def test_hawaii_rounding(self):
        checks=m.published()[-1]
        self.assertEqual([b[-1] for b in checks],[-21,-21,-13,7])
        values=[(714,563,-207,-37),(6624,5263,-1818,-835),(2747,2389,-577,120),(5741,6121,234,898)]
        for (x,y,l,h),(_,d,c,g,tol,_) in zip(values,checks):
            # Twice the difference minus the sum of interval endpoints.
            self.assertGreater(abs(2*y-2*x-l-h),3)
            self.assertGreater(g,tol)
            self.assertEqual(abs(2*y-2*x-l-h)*tol,3*g)
