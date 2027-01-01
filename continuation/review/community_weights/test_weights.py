"""Exact geometry, representation and historical controls. Only temporary local writes."""
from itertools import combinations
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest import TestCase
from fractions import Fraction as F

from control import ROOT, EQUAL, rank, read, verify, weighted
from independent import primary
from weights import TRIANGLE, area, clip, geometry, radius, represent, run


class Checks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n, cls.frames = verify()

    def test_triangle_and_degenerate(self):
        self.assertEqual(area(TRIANGLE),1)
        self.assertEqual(area(clip(TRIANGLE,(1,-1,0))),F(1,2))
        self.assertEqual(area(clip(TRIANGLE,(-1,0,0))),0)
        self.assertEqual(area(clip(TRIANGLE,(-1,-1,-1))),0)
        self.assertEqual(geometry({'a':(1,1,1),'b':(0,0,0)},1)[1],None)

    def test_ties_and_mass(self):
        self.assertEqual(radius((1,1,-1),True)[0],F(1,6))
        self.assertEqual(radius((4,3,-1),False)[0],F(5,12))
        self.assertEqual(radius((1,1,0),True)[0],F(2,3))
        self.assertIsNone(radius((1,1,0),False))
        p,t = geometry({'A':(1,0,0),'B':(0,1,0)},1)
        self.assertEqual(area(p),F(1,2))
        self.assertEqual((t['attained'],t['exact_mass']),(0,'0'))

    def test_direct_polygon_certificate(self):
        lines,count,_,threshold = primary()
        self.assertEqual((lines,count,threshold),(260,6,F(2266,155253)))

    def test_small_group_choices(self):
        rng = Random(400)
        for _ in range(100):
            scores = {i:rng.randrange(21) for i in range(8)}
            groups = {k:k%3 for k in scores}
            n = rng.randrange(3,8)
            kept = represent(scores,n,groups)
            best = max(sum(scores[i] for i in ids) for ids in combinations(scores,n)
                       if len({groups[i] for i in ids})==3)
            self.assertEqual(sum(scores[i] for i in kept),best)
        with self.assertRaises(ValueError):
            represent(scores,2,groups)

    def test_all_witnesses(self):
        for r in read(ROOT/'results'/'boundaries.csv'):
            rates,_ = self.frames[r['view']]
            count = int(r['slots'])
            before = set(rank(weighted(rates,EQUAL))[:count])
            w = tuple(F(r[k+'_at_tie']) for k in ('device','broadband','vehicle'))
            tied = weighted(rates,w)
            self.assertEqual(tied[r['incumbent']],tied[r['challenger']])
            self.assertEqual(F(r['exact_mass']),sum(abs(a-b) for a,b in zip(w,EQUAL))/2)
            self.assertEqual(int(before!=set(rank(tied)[:count])),int(r['attained']))
            after = set(rank(weighted(rates,list(map(F,r['probe_weights'].split()))))[:count])
            self.assertEqual(before-after,set(r['lost'].split()))
            self.assertEqual(after-before,set(r['gained'].split()))
            self.assertNotEqual(before,after)

    def test_legacy_and_table_shape(self):
        self.assertEqual(len(self.n),201)
        self.assertEqual(sum(self.n.values()),307402)
        records = read(ROOT/'results'/'comparison.csv')
        self.assertEqual((len(records),len(records[0])),(54,19))
        self.assertEqual(len({(r['view'],r['slots'],r['rule']) for r in records}),54)

    def test_repeat_in_temporary_folder(self):
        with TemporaryDirectory(dir=ROOT) as workspace:
            fresh = Path(workspace)/'results'
            run(fresh)
            expected = ROOT/'results'
            self.assertEqual({p.name for p in fresh.iterdir()},{p.name for p in expected.iterdir()})
            for path in fresh.iterdir():
                self.assertEqual(path.read_bytes(),(expected/path.name).read_bytes())
