from itertools import combinations
from pathlib import Path
import unittest,tempfile
import run as m
class Sampling(unittest.TestCase):
    def test_literal_subsets(self):
        for N in range(1,9):
            for d in range(N+1):
                for n in range(N+1):
                    counts=[sum(i<d for i in z) for z in combinations(range(N),n)]
                    for r in (1,2,3):
                        self.assertEqual(m.tail(N,d,n,r),m.F(sum(x>=r for x in counts),len(counts)))
    def test_opposite_count(self):
        # Count error placements at fixed inspected positions, reversing the random object.
        for n in range(117):
            total=m.comb(116,3)
            self.assertEqual(m.tail(116,3,n,1),1-m.F(m.comb(116-n,3),total))
            self.assertEqual(m.tail(116,3,n,3),m.F(m.comb(n,3),total))
    def test_strata(self):
        frame=(29,30,27,30);a=list(m.splits(3,frame))
        self.assertEqual(len(set(a)),20)
        prior=[m.F(0)]*len(a)
        for n in range(117):
            sizes=m.cycle(n,frame)
            self.assertEqual(sum(sizes),n)
            for j,d in enumerate(a):
                p=m.alarm(frame,sizes,d);q=m.F(1)
                for N,k,r in zip(frame,sizes,d):
                    q*=m.F(m.comb(N-k,r),m.comb(N,r))
                self.assertEqual(p,1-q)
                self.assertGreaterEqual(p,prior[j]);prior[j]=p
        self.assertEqual(m.cycle(3,frame),(1,1,1,0))
        self.assertEqual(m.alarm(frame,(1,1,1,0),(0,0,0,3)),0)
    def test_thresholds(self):
        cut=m.F(19,20)
        for n,r in ((73,1),(115,3)):
            self.assertLess(m.tail(116,3,n-1,r),cut)
            self.assertGreaterEqual(m.tail(116,3,n,r),cut)
        self.assertEqual(m.allowance(116,60,15,6),7)
        self.assertEqual(m.allowance(116,60,60,6),0)
        self.assertIsNone(m.allowance(116,60,61,6))
        self.assertEqual(m.allowance(116,300,0,2),116)
        self.assertRaises(ValueError,m.allowance,116,60,0,0)
    def test_denominator(self):
        before=m.read(m.P/'weeks.csv');after=m.read(m.P/'audit.csv')
        self.assertEqual(m.inputs(before,after)[2:],(120,60,3))
        for a in (after[::-1],after[:-1],[dict(after[0],invalid_complete=30)]+after[1:]):
            self.assertRaises(ValueError,m.inputs,before,a)
        self.assertRaises(ValueError,m.tail,3,2,4,1)
        self.assertRaises(ValueError,m.alarm,(2,2),(1,1),(1,))
    def test_repeat(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);m.build(p)
            self.assertEqual({f.name:f.read_bytes() for f in p.glob('*.csv')},{f.name:f.read_bytes() for f in (m.D/'results').glob('*.csv')})
