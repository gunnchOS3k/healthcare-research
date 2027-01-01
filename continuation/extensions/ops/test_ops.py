import csv
import itertools
import tempfile
import unittest
from pathlib import Path
import run


class Audit(unittest.TestCase):
    def test_replay(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            run.run(root)
            for key in run.GRID:
                name = key+'.csv'
                self.assertEqual((run.ROOT/'results'/name).read_bytes(), (root/name).read_bytes())

    def test_break_cap(self):
        requests = [4]*12
        self.assertEqual(run.work(requests, [1]*12, [15], 30, 0), (14,0,2,30))
        self.assertEqual(run.work(requests, [1]*12, [15], 30, 2), (14,1,0,0))
        self.assertEqual(run.work(requests, [1]*12, [15], 0, 0), (0,0,0,0))

    def test_supply(self):
        mod = run.load('SC-01')
        p = mod.load(mod.HERE/'inputs.json')
        a, b = list(run.paths(p,1))[:2]
        self.assertNotEqual(a, b)
        self.assertTrue(all(y==z for x,y,z in a+b))
        for mode in ('single','split'):
            test = mod.simulate(p, [(20,False,False)]*6, 70, mode, 'independent', 0)
            self.assertEqual((test['lost'],test['shortage_days']), (20,1))

    def test_resource_charge(self):
        cfg = run.load('EX-01').load()[0]
        rows = [dict(desk=1, bay=1, worker=1, intake_end=590, ready=t) for t in (610,660)]
        # Only each last use incurs a premium.
        self.assertEqual(run.overtime(rows,cfg), 90)
        self.assertEqual(run.overtime([],cfg), 0)

    def test_deferrals(self):
        with (run.ROOT/'results/OR-01.csv').open() as file:
            for row in csv.DictReader(file):
                events, leftover, booked = [int(row[k]) for k in ('deferrals','unresolved','original_cases')]
                self.assertGreaterEqual(events,leftover)
                self.assertLessEqual(leftover,booked)
                if row['setting'].split('-')[1] == '0':
                    self.assertEqual(events, leftover)
                self.assertAlmostEqual((events*60+int(row['overtime_min']))/booked, float(row['score_min']), places=5)

    def test_exhaustive(self):
        for windows in itertools.product([(1,1),(1,2),(2,3),(1,3)], repeat=2):
            for totals in itertools.product((1,2,3), repeat=2):
                group = [dict(ready=a,latest=b,hours=h) for (a,b),h in zip(windows,totals)]
                allowed = [range(a,b+1) for (a,b),h in zip(windows,totals) for _ in range(h)]
                for k in (1,2,3):
                    feasible = any(max(row.count(i) for i in (1,2,3)) <= k
                                   for row in itertools.product(*allowed))
                    self.assertEqual(run.flexible(group,k), feasible)
