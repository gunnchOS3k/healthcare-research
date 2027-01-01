from itertools import combinations,product
from fractions import Fraction as F
from pathlib import Path
import unittest,tempfile,csv
import linkage as m
class Aggregate(unittest.TestCase):
    def test_small(self):
        # Enumerate a 7-person list directly. Two known yes and three known no.
        for e in (1,2):
            points=set()
            for other in product((0,1),repeat=2):
                x=(1,1,0,0,0)+other
                for departed in combinations(range(7),e):
                    for q in range(e+1):
                        for seen in combinations(departed,q):
                            y=sum(x[i] for i in departed)
                            yes=sum(x)
                            points.add((q,sum(x[i] for i in seen),100*(F(y,yes)-F(e-y,7-yes))))
            for q in range(e+1):
                for s in range(q+1):
                    vals=[v for a,b,v in points if (a,b)==(q,s)]
                    self.assertEqual(m.band((7,e,2,4),q,s)[:2],(min(vals),max(vals)))
    def test_all_signs(self):
        stop={}
        for q in range(66):
            for s in range(q+1):
                d=m.band((1000,65,271,496),q,s)[-1]
                expected='positive' if 1000*s>496*65 else 'negative' if 1000*(s+65-q)<271*65 else 'unresolved'
                self.assertEqual(d,expected);stop.setdefault(d,q)
        self.assertEqual(stop,{'unresolved':0,'positive':33,'negative':48})
    def test_constructions(self):
        rows=m.read()
        for k in range(271,497):
            for j in range(66):
                z=list(m.witness(rows,k,j))
                self.assertEqual(sum(x[6] for x in z),k)
                self.assertEqual(sum(x[7] for x in z),j)
                for _,n,e,r,y,u,a,b,c in z:
                    self.assertTrue(b+c==e and a==y+u and 0<=u<=n-r and 0<=b<=y and 0<=c<=r-y)
    def test_control(self):
        with (m.D.parent/'results/bounds.csv').open() as f:
            old=next(x for x in csv.DictReader(f) if x['stratum']=='all staff')
        lo,hi,_=m.band(m.frame(m.read()),0,0)
        self.assertEqual([f'{float(v):.6f}' for v in (lo,hi)],[old['lower_pp'],old['upper_pp']])
        self.assertRaises(ValueError,m.frame,[('x',10,4,6,3)])
        self.assertRaises(ValueError,m.frame,[('x',10,1,6,3)]*2)
        self.assertRaises(ValueError,m.band,(1000,65,271,496),5,6)
        self.assertRaises(ValueError,m.diff,10,2,9,0)
    def test_regenerate(self):
        with tempfile.TemporaryDirectory() as d:
            m.run(Path(d))
            def tables(p):return {f.name:f.read_bytes() for f in p.glob('*.csv')}
            self.assertEqual(tables(Path(d)),tables(m.D/'results'))
