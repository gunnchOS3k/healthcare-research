"""Temporary replay, original controls and independent calculations."""
import bisect
import csv
import itertools
import math
import tempfile
import unittest
from pathlib import Path

import motion
import receiver
import run


def rows(name):
    with (run.HERE/'results'/name).open() as f:
        return list(csv.DictReader(f))


class Motion(unittest.TestCase):
    def test_controls_and_cap(self):
        arrays = motion.traces()
        self.assertEqual(len(motion.controls(arrays)),123)
        for a in arrays.values():
            self.assertLess(max(abs(x-y) for x,y in zip(a,a[1:])),45)
        for rate in (6*math.pi,7*math.sqrt(2/math.e)/.16,7*math.pi):
            self.assertLess(math.degrees(rate)/50,45)

    def test_hand_cases(self):
        self.assertEqual(motion.envelopes(5,{0:10,4:10},3),
                         ([10,7,4,7,10],[10,13,16,13,10]))
        self.assertEqual(motion.envelopes(3,{2:1},2),([0,0,1],[5,3,1]))
        with self.assertRaises(ValueError):
            motion.envelopes(3,{0:1,2:7},2)
        self.assertEqual(motion.decide(200,200),'at_most')
        self.assertEqual(motion.decide(200,201),'unresolved')

    def test_all_tiny_completions(self):
        # Integer values and cap make every endpoint integral.
        for a,b in itertools.product(range(4),repeat=2):
            completions = [[a,x,y,b] for x,y in itertools.product(range(8),repeat=2)
                           if max(abs(a-x),abs(x-y),abs(y-b))<=2]
            lo,hi = motion.envelopes(4,{0:a,3:b},2)
            self.assertEqual(max(lo),min(map(max,completions)))
            self.assertEqual(max(hi),max(map(max,completions)))

    def test_all_saved_masks(self):
        arrays = motion.traces()
        cases = rows('WR_cases.csv')
        self.assertEqual(len(cases),996)
        for row in cases:
            values = arrays[row['motion']]
            k = int(row['start_or_residue'])
            absent = list(range(k,k+40) if row['gap']=='burst' else range(k,200,5))
            visible = sorted(set(range(200))-set(absent))
            cap = (45 if row['cap_rule']=='generator' else
                   max(abs(values[j]-values[i])/(j-i) for i,j in zip(visible,visible[1:])))
            lo = max(values[i] for i in visible)
            hi = lo
            # At missing positions only, evaluate the two nearest observation cones.
            for i in absent:
                j = bisect.bisect_left(visible,i)
                neighbors = visible[max(0,j-1):j+1]
                hi = max(hi,min(values[idx]+cap*abs(i-idx) for idx in neighbors))
            for field,estimate in [('lower',lo),('upper',hi),('cap',cap)]:
                self.assertAlmostEqual(float(row[field]),estimate,places=8)
            self.assertEqual(int(row['peak_outside']),max(values)>hi+1e-8)
            if row['cap_rule']=='generator':
                self.assertGreaterEqual(hi+1e-8,max(values))
                self.assertEqual(int(row['wrong_definite']),0)

    def test_summary(self):
        cases = rows('WR_cases.csv')
        for item in rows('WR_summary.csv'):
            selected = [x for x in cases if all(x[f]==item[f] for f in ('motion','gap','cap_rule'))]
            self.assertEqual(len(selected),int(item['masks']))
            for c in ('above','at_most','unresolved'):
                self.assertEqual(sum(x['decision']==c for x in selected),int(item[c]))
            for c in ('cap_violated','peak_outside','wrong_definite'):
                self.assertEqual(sum(int(x[c]) for x in selected),int(item[c]))


class Receiver(unittest.TestCase):
    def test_original_controls(self):
        self.assertEqual(len(receiver.controls(receiver.windows())),18)

    def test_offset_and_access(self):
        units = set()
        for messages in receiver.windows().values():
            view = messages[:8]
            for position in range(8):
                altered = receiver.changed_source(view,position)
                m = altered[position]
                units.add(m.unit)
                factor = 180/math.pi if m.unit=='rad/s' else 1
                self.assertAlmostEqual((m.value-view[position].value)*factor,1)
                self.assertEqual(sum(a!=b for a,b in zip(altered,view)),1)
                self.assertTrue(receiver.verify(view,altered,position))
                self.assertFalse(receiver.verify(view,altered,position+1))
        self.assertEqual(units,{'deg/s','rad/s'})

    def test_all_views(self):
        source = receiver.windows()
        data = rows('HI_views.csv')
        self.assertEqual(len(data),2160)
        seen = set()
        for row in data:
            device,m,i,j = row['device'],int(row['minute']),int(row['missing_1']),int(row['missing_2'])
            self.assertTrue(0<=i<j<10)
            entries = [a for a in source[device,m] if a.seq%10 not in (i,j)]
            self.assertEqual([m.seq for m in entries],list(map(int,row['retained_seq'].split('|'))))
            self.assertEqual(len(entries),8)
            self.assertEqual(int(row['strict']),all(a.unit=='deg/s' and
                             abs(a.ms-3000-6000*a.seq)<=50 for a in entries))
            self.assertEqual((row['rows'],row['reconcile']),('1','1'))
            seen.add((device,m,i,j))
        self.assertEqual(len(seen),2160)

    def test_reconciliation_counts(self):
        views = rows('HI_views.csv')
        for s in rows('HI_summary.csv'):
            rule = s['rule']
            verified = int(s['checks_per_view'])
            released = sum(int(v[rule]) for v in views) if rule in receiver.RULES else 2160
            self.assertEqual(int(s['correct_release']),released)
            self.assertEqual(int(s['false_hold']),2160-released)
            self.assertEqual(int(s['false_release']),released*(8-verified))
            self.assertEqual(int(s['correct_hold']),17280-released*(8-verified))
            for i in range(8):
                self.assertEqual(int(s['miss_pos_'+str(i)]),released if i>=verified else 0)

    def test_invalid(self):
        sample = receiver.windows()['A',1]
        with self.assertRaises(ValueError):
            receiver.credit(sample+sample[1:2],'reconcile')
        with self.assertRaises(ValueError):
            receiver.verify(sample,sample,-1)


class Replay(unittest.TestCase):
    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=run.HERE) as tmp:
            out = Path(tmp)/'fresh'
            run.run(out)
            self.assertEqual(len(list(out.iterdir())),8)
            for file in out.iterdir():
                self.assertEqual(file.read_bytes(),(run.HERE/'results'/file.name).read_bytes())
            with self.assertRaises(FileExistsError):
                run.run(out)
