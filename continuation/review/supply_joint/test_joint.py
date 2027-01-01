"""Run from this directory with python3 -B -m unittest -v."""
import csv
import itertools
import math
import tempfile
import unittest
from pathlib import Path

import joint as j
import prefix_check as p


def records(name):
    with (j.HERE/name).open() as f:
        return list(csv.DictReader(f))


class Joint(unittest.TestCase):
    def test_controls(self):
        j.reference_controls(j.inputs())
        self.assertEqual(len(j.extension_controls()),18)

    def test_miniature(self):
        demand = [20]*8
        orders,blocked = j.calendar(demand)
        self.assertEqual((orders,blocked), ([2,4,6],0))
        a,b = [j.ledger(demand,orders,0,[(True,False)]*3,split) for split in [False,True]]
        self.assertEqual(a,j.Result(160,40,2,880,1200,0,20,80))
        self.assertEqual(b,j.Result(160,0,0,1120,1200,0,20,40))
        self.assertFalse(j.below(a._replace(demand=100,lost=2)))
        self.assertTrue(j.below(a._replace(demand=100,lost=3)))

    def test_terminal_and_cap(self):
        demand = [0]*57+[30,0,0]
        self.assertEqual(j.calendar(demand),([58],0))
        a = j.ledger(demand,[58],0,[(False,True)],True)
        self.assertEqual((a.committed_usd,a.end_stock,a.end_pipeline),(400,90,20))
        self.assertEqual(j.calendar([0]*58+[30,0]),([],0))
        orders,blocked = j.calendar([28]*60)
        self.assertEqual(len(orders),30)
        self.assertGreater(blocked,0)
        for source in [True,False]:
            x = j.ledger([28]*60,orders,blocked,[(False,True)]*30,source)
            self.assertEqual(x.committed_usd,12000)

    def test_persistence_and_joint(self):
        innovations = [(.1,.8,.25,.1),(.8,.1,.25,.2),(.4,.2,.75,.7)]
        self.assertEqual(j.shocks(innovations,.5,.5),([(True,True),(True,True),(False,True)],1))
        self.assertEqual(j.shocks(innovations,0,0),([(True,False),(False,True),(False,True)],0))
        self.assertEqual(j.shocks(innovations,1,1),([(True,True)]*3,2))
        # Finite independent quartiles and an independent fair copy coin.
        fixture = [(a/4,b/4,c/2,0) for a,b,c in itertools.product(range(4),range(4),range(2))]
        for c,num in [(0,2),(.5,5),(1,8)]:
            shock,_ = j.shocks(fixture,c,0)
            self.assertEqual(sum(a and b for a,b in shock),num)
            self.assertEqual(sum(a for a,b in shock),8)
            self.assertEqual(sum(b for a,b in shock),8)

    def test_invalid(self):
        for c,h in [(-1,0),(1,1.1)]:
            with self.assertRaises(ValueError):
                j.shocks([],c,h)
        for days in [[1,1],[4]]:
            with self.assertRaises(ValueError):
                j.ledger([20]*5,days,0,[(False,True)]*len(days),True)
        with self.assertRaises(ValueError):
            j.calendar([1,-1])

    def test_separate_stock_identity(self):
        # Direct matching of arrivals to demands on every 4-day binary test pattern.
        combos = list(itertools.product((0,2),repeat=4))
        for needs in combos:
            for receipts in combos:
                lost,closing = p.prefixes(needs,receipts,1)
                inventory = 1
                for i in range(4):
                    inventory += receipts[i]
                    sent = min(needs[i],inventory)
                    inventory -= sent
                    self.assertEqual((lost[i],closing[i]),(needs[i]-sent,inventory))

    def test_counterexample(self):
        requests,orders,_,innovations = j.draws(17)
        flags,_ = j.shocks(innovations,0,0)
        trajectories = p.compare(requests,orders,flags)
        self.assertEqual([(sum(loss),sum(v>0 for v in loss)) for loss,_ in trajectories],
                         [(38,3),(47,3),(18,4)])

    def test_summary_and_change(self):
        data = records('results/pairs.csv')
        grouped = {}
        for row in data:
            key = (row['copy'],row['retain'])
            r = int(row['rep'])
            xs = grouped.setdefault(key,{})
            self.assertNotIn(r,xs)
            self.assertEqual(row['single_committed_usd'],row['split_committed_usd'])
            self.assertEqual(row['single_demand'],row['split_demand'])
            n = int(row['single_demand'])
            diff = lambda field: int(row['split_'+field])-int(row['single_'+field])
            missed = lambda a: int(row[a+'_lost'])*50>n
            xs[r] = (diff('shortage_days'),diff('lost'),100*(missed('split')-missed('single')))
            if key[0]=='1':
                self.assertEqual(xs[r],(0,0,0))
        self.assertEqual(len(grouped),9)
        for xs in grouped.values():
            self.assertEqual(set(xs),set(range(1200)))
        for file in ['summary','change']:
            table = records('results/'+file+'.csv')
            self.assertEqual(len(table),9 if file=='summary' else 6)
            for row in table:
                sel = grouped[row['copy'],row['retain']]
                ref = grouped[row['copy'],'0']
                for i,k in enumerate(['days','lost','failure_pp']):
                    v = [sel[r][i]-(ref[r][i] if file=='change' else 0) for r in range(1200)]
                    mean = sum(v)/1200
                    se = math.sqrt(sum((x-mean)**2 for x in v)/(1199*1200))
                    z = 3.260767488420533
                    for field,value in [('mean',mean),('se',se),('lo',mean-z*se),('hi',mean+z*se)]:
                        self.assertAlmostEqual(float(row[k+'_'+field]),value,places=9)

    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=j.HERE) as tmp:
            out = Path(tmp)/'new'
            j.run(out)
            p.run(Path(tmp)/'prefix.csv')
            self.assertEqual(sorted(x.name for x in out.iterdir()),
                             ['change.csv','controls.csv','delays.csv','first.csv','pairs.csv','summary.csv'])
            for path in Path(tmp).rglob('*.csv'):
                ref = j.HERE/'results'/path.name if path.parent==out else j.HERE/path.name
                self.assertEqual(path.read_bytes(),ref.read_bytes())
