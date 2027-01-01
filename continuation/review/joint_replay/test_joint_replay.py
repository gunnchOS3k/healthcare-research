import csv
from decimal import Decimal
from itertools import combinations,product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import evidence as e
import joint
import kit

ROOT=Path(__file__).resolve().parent
RESULTS=ROOT/'results'


def rows(name):
    with (RESULTS/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class Arithmetic(unittest.TestCase):
    def test_finite_intersections(self):
        for n in range(1,8):
            for a,b in product(range(n+1),repeat=2):
                # Fix the first set and enumerate every second set with b members.
                possible={sum(j<a for j in subset) for subset in combinations(range(n),b)}
                self.assertEqual(possible,set(joint.overlaps(n,a,b)))
        for args in [(0,0,0),(2,3,1),(2,-1,1),(2,1.5,1)]:
            with self.assertRaises(ValueError):
                joint.overlaps(*args)

    def test_unavailable_or_tied(self):
        with self.assertRaises(ValueError):
            joint.verdict([])
        with self.assertRaises(ValueError):
            joint.budget_rule(0,0,0,5)
        self.assertTrue(joint.budget_rule(20,20,15,5))
        self.assertEqual(joint.conditions(42,0,48,8,3),(True,True,True))
        self.assertEqual(joint.conditions(43,1,49,8,3),(False,False,False))

    def test_last_reset_and_kit_exclusion(self):
        config=json.loads((e.PROJ/'EX-01/assumptions.json').read_text())
        # Desk until 610, bay and worker until 660. $7.50 + $60 + $30.
        self.assertEqual(e.run_day([(590,20,40)],'base',10,config),(3200,97.5,0.))
        self.assertEqual(e.run_day([],'bay',10,config),(3600,0.,0.))

    def test_equal_margins_distinct_decisions(self):
        r=[x for x in rows('budget_tables') if (x['factor'],x['reset_min'],x['new_limit'])==('1','10','5')]
        self.assertEqual(len(r),16)
        for row in r:
            x,y,z,n=map(int,[row[k] for k in ('both','bay_only','reset_only','neither')])
            self.assertEqual((x+y,x+z,x+y+z+n),(35,15,100))
            self.assertEqual(int(row['pass_screen']),int(x>=10))
            self.assertEqual(int(row['matches_keyed']),int(x==15))

    def test_joint_impossibility(self):
        pair=[r for r in rows('error_tables') if
              [r[k] for k in ('rule_a','rule_b','evidence','review_fraction','false_fraction')]==
              ['strict','reconcile','pooled','1/8','1/4']]
        # Disagreement is the symmetric difference of 68 and 48 false alarms.
        self.assertEqual({int(r['review']) for r in pair},set(range(20,117,2)))
        self.assertEqual(min(int(r['review']) for r in pair if int(r['shared_false'])<=36),44)
        self.assertEqual(min(int(r['shared_false']) for r in pair if int(r['review'])<=42),37)
        self.assertTrue(all(r['pass_screen']=='0' for r in pair))


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily=e.payroll_inputs()
        cls.alarms=e.alarm_observations()
        cls.ex=e.read(e.LAB/'EX-01/comparison.csv')
        cls.hi=e.read(e.LAB/'HI-03/comparison.csv')

    def test_daily_costs_and_keys(self):
        data=rows('days')
        self.assertEqual(len(data),2400)
        self.assertEqual(len(set((r['factor'],r['reset_min'],r['day'],r['plan']) for r in data)),2400)
        def cost(r):
            return Decimal(r['scheduled_usd'])+Decimal(r['overtime_usd'])
        self.assertEqual(sum(cost(r)==3600 for r in data),96)
        self.assertTrue(all(int(r['over'])==(cost(r)>3600) for r in data))
        for target in rows('EX-01'):
            subset=[r for r in data if r['factor']==target['factor'] and r['reset_min']==target['reset_min']]
            bay={r['seed'] for r in subset if r['plan']=='bay' and cost(r)>3600}
            reset={r['seed'] for r in subset if r['plan']=='reset' and cost(r)>3600}
            self.assertEqual([int(target[k]) for k in ('both_actual','restored','new')],
                             [len(bay&reset),len(bay-reset),len(reset-bay)])
            valid=len(bay-reset)/len(bay)>=.25 and len(reset-bay)<=int(target['new_limit'])
            self.assertEqual(target['matched'],'pass' if valid else 'fail')

    def test_variant_deductions(self):
        # Rebuild the ten strict clean alarms without receiver code.
        strict=set()
        for row in e.read(e.PROJ/'HI-03/clean.csv'):
            seq=int(row['seq'])
            if row['unit']!='deg/s' or abs(int(row['time_ms'])-3000-6000*seq)>50:
                strict.add((row['device'],seq//10+1))
        self.assertEqual(len(strict),10)
        expected_disagreements={(v,d,m) for v in ['original','reverse'] for d,m in strict}
        disagreed={(r['variant'],r['device'],r['minute']) for r in self.alarms if r['strict']!=r['reconcile']}
        self.assertEqual(expected_disagreements,disagreed)
        for r in rows('HI-03'):
            if r['evidence']=='by variant':
                self.assertEqual(r['joint'],'forced '+r['matched'])
                self.assertEqual(r['min_review'],r['max_review'])

    def test_missing_duplicate_and_wrong_day(self):
        for damaged in (self.daily[:-1],self.daily+[self.daily[0]],
                        [dict(self.daily[0],seed=9200001)]+self.daily[1:]):
            with self.assertRaises(ValueError):
                joint.budget_study(damaged,self.ex)
        for report in (self.ex[1:],self.ex+[self.ex[0]],
                       [dict(self.ex[0],over_cap_days='0')]+self.ex[1:]):
            with self.assertRaises(ValueError):
                joint.budget_study(self.daily,report)

    def test_wrong_class_invalid_alarm_and_denominator(self):
        for damaged in (self.alarms[:-1],self.alarms+[self.alarms[0]],
                        [dict(self.alarms[0],faulty=1)]+self.alarms[1:],
                        [dict(self.alarms[0],reconcile=2)]+self.alarms[1:]):
            with self.assertRaises(ValueError):
                joint.alarm_study(damaged,self.hi)
        for report in (self.hi[1:],self.hi+[self.hi[-1]],
                       self.hi[:-1]+[dict(self.hi[-1],clean='336')]):
            with self.assertRaises(ValueError):
                joint.alarm_study(self.alarms,report)

    def test_unrelated_order_changes(self):
        self.assertEqual(joint.budget_study(self.daily,self.ex)[1:],
                         joint.budget_study(self.daily[::-1],self.ex[::-1])[1:])
        self.assertEqual(joint.alarm_study(self.alarms,self.hi)[1:],
                         joint.alarm_study(self.alarms[::-1],self.hi[::-1])[1:])

    def test_byte_rebuild_and_practice(self):
        with TemporaryDirectory(dir=ROOT) as folder:
            out=Path(folder)
            totals=joint.export(out)
            self.assertEqual(totals,{'days':2400,'alerts':336,'payroll_controls':24,'receiver_controls':32,
                   'EX-01':18,'HI-03':36,'budget_tables':156,'error_tables':180})
            for name in totals:
                f=name+'.csv'
                self.assertEqual((out/f).read_bytes(),(RESULTS/f).read_bytes())
            kit.build(out/'practice.zip')
            self.assertEqual((out/'practice.zip').read_bytes(),(ROOT/'practice.zip').read_bytes())
            with ZipFile(out/'practice.zip') as z:
                self.assertEqual(sorted(z.namelist()),['EX-01.csv','HI-03.csv','assumptions.json','clean.csv','practice.md'])
                self.assertEqual(z.read('practice.md').count(b'## '),7)
                for f in z.namelist():
                    self.assertEqual(z.read(f),kit.FILES[f].read_bytes())


if __name__=='__main__':
    unittest.main()
