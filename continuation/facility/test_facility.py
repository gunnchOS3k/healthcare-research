import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import generate
import run


class Facility(unittest.TestCase):
    def test_paths(self):
        edges = run.raw('FS-01/inputs/edges.csv')
        for col in (0, 1):
            for closure in (0, 1, 2):
                d = {(i,j):0 if i==j else 10000 for i in 'ABCDEFGH' for j in 'ABCDEFGH'}
                for a,b,kind,*cost in edges:
                    if kind in ['stairs','bridge','connector'][:closure+1]:
                        continue
                    d[a,b] = d[b,a] = int(cost[col])
                for k in 'ABCDEFGH':
                    for i,j in d:
                        d[i,j] = min(d[i,j], d[i,k]+d[k,j])
                for pair,distance in d.items():
                    self.assertEqual(run.route(edges,*pair,col,closure)[0], distance)

    def test_edge(self):
        self.assertEqual(run.route([], 'A','B',0,0)[0], -1)
        with self.assertRaises(ValueError):
            run.route([('A','B','bridge',-1)],'A','B',0,0)

    def test_boundary(self):
        plan=list(run.replay([(1,100,4),(2,3,7),(3,5,7),(5,2,5)],4,2,75))
        self.assertEqual([x[-1] for x in plan], [300,925,925,300])
        with self.assertRaises(ValueError):
            list(run.replay([(1,101,4)],4,2,75))

    def test_schedules(self):
        self.assertEqual([list(map(int,x)) for x in run.raw('FS-05/inputs/weeks.csv')], list(generate.records()))
        year = [(w,100,12) for w in range(1,53)]
        for p,n in ((1,52),(2,26),(4,13),(8,7),(13,4)):
            self.assertEqual(sum(x[-1] for x in run.replay(year,p,5,75)), 300*n)

    def test_rebuild(self):
        with TemporaryDirectory() as d:
            run.run(Path(d))
            def contents(f):
                return {p.name:p.read_bytes() for p in f.iterdir()}
            self.assertEqual(contents(Path(d)),contents(run.ROOT/'results'))
