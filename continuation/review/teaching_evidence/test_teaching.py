"""Independent closed forms, ID witnesses and archive checks for the offline exercises."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import unittest
from common import ROOT,FILES,source,read
from scripts import blind
from run import run


def results(name):
    return read(ROOT/'results'/(name+'.csv'))


def key(row,n):
    return tuple(list(row.values())[:n])


class Evidence(unittest.TestCase):
    def test_dashboards_by_signed_difference(self):
        summaries = results('HE-02')
        self.assertEqual(len({key(r,4) for r in summaries}),256)
        for r in summaries:
            name,method,order,count = key(r,4)
            edited = name.split('_')
            abnormal = ('B' if 'copy' in edited or 'mix' in edited else '')+('C' if 'drop' in edited else '')
            sequence = 'ABCD' if order=='alphabetical' else abnormal+''.join(k for k in 'ABCD' if k not in abnormal)
            unchecked = sequence[int(count):]
            x = int(method=='rows' and 'copy' in edited and 'B' in unchecked)
            y = int('drop' in edited and 'C' in unchecked)
            z = int('swap' in edited and 'D' in unchecked)
            self.assertEqual(int(r['reported']),3+x-y+z)
            self.assertEqual(int(r['absolute_error']),x+y+z)
            self.assertEqual(int(r['masked']),int(y==1 and x+z==1))
            self.assertEqual(int(r['changed_ids']),sum(k in unchecked for k in abnormal)+z)
            self.assertEqual(int(r['conflicts']),int('mix' in edited and 'B' in unchecked))

    def test_correct_count_can_hide_a_clean_looking_swap(self):
        rows = results('visits')
        self.assertEqual(len(rows),1024)
        details = [r for r in rows if key(r,4)==('swap_drop','visits','flagged','0')]
        self.assertEqual([int(r['delta']) for r in details],[0,0,-1,1])
        final = [r for r in rows if key(r,4)==('swap_drop','visits','flagged','2')]
        self.assertEqual([int(r['delta']) for r in final],[0,0,0,1])

    def test_support_assignments_using_explicit_worklists(self):
        logs = {}
        for r in results('tickets'):
            logs.setdefault(key(r,4),[]).append(r)
        self.assertEqual(len(logs),240)
        self.assertEqual(len(results('HE-03')),240)
        for r in results('HE-03'):
            course,day,failures,check = key(r,4)
            rows = logs[key(r,4)]
            self.assertEqual(sorted(int(i['ticket']) for i in rows),list(range(1,15)))
            requires = {6,12}
            if course in ('Intro','Rights'):
                requires.update((4,9,11))
            missing = {'day':{1,2},'night':{10,14},'balanced':{1,10}}[failures]
            checked = {'day':set(range(1,9)),'night':set(range(9,15)),'both':set(range(1,15)),'neither':set()}[check]
            hidden = missing-checked
            requires |= (missing & checked)
            staff = ([6]+sorted(i for i in requires if i<6))[:int(day)]
            staff += ([12]+sorted(i for i in requires if i>8 and i!=12))[:4-int(day)]
            actual = {int(t['ticket']) for t in rows if t['disposition']=='desk'}
            self.assertEqual(actual,set(staff))
            self.assertEqual({int(t['ticket']) for t in rows if int(t['hidden'])},hidden)
            self.assertEqual({int(t['ticket']) for t in rows if int(t['unresolved'])},(requires-actual)|hidden)
            self.assertEqual(int(r['visible_open']),len(requires-actual))
            self.assertEqual(int(r['unresolved']),len(requires-actual)+len(hidden))
            self.assertEqual(int(r['mandatory_open']),int(day in ('0','4')))
            self.assertEqual(int(r['day_unresolved'])+int(r['night_unresolved']),int(r['unresolved']))

    def test_coaching_bound_and_no_carryover(self):
        cases = {key(r,4):r for r in results('HE-03')}
        for k,r in cases.items():
            limit = min(int(cases[k[:3]+(s,)]['unresolved']) for s in ('day','night','neither'))
            self.assertLessEqual(int(cases[k[:3]+('both',)]['unresolved']),limit)
        self.assertEqual(cases[('Reports','2','day','day')]['desk_used'],'3')

    def test_blind_scripts_against_manual_reading(self):
        clean = set('N7 X4 R9 D4'.split())
        bad_gap = set('T2 R2 F1 T6'.split())
        initial_swap = set('W8 M9 Q4 H1'.split())
        bad_gain = set('F4 C3 K5 L9'.split())
        update_swap = set('P1 Z6 A9 J8'.split())
        bad_days = set('L3 G7 B3 Y2'.split())
        labels = clean|bad_gap|initial_swap|bad_gain|update_swap|bad_days
        self.assertEqual(len(labels),24)
        rows = results('ratings')
        self.assertEqual(len(rows),144)
        for r in rows:
            k = r['id']
            self.assertIn(k,labels)
            linked = r['phase']=='linked'
            correct = k in clean if linked else k not in bad_gap|initial_swap
            fatal = (bad_gap|bad_gain|bad_days) if linked else bad_gap
            expected = {'mentions':True,'values':k not in fatal,'roles':correct}[r['rubric']]
            self.assertEqual(int(r['supported']),correct)
            self.assertEqual(int(r['passed']),expected)
            self.assertEqual(int(r['words']),33 if linked else 17)

    def test_phrase_order_and_action_do_not_decide(self):
        rows = results('HE-04')
        self.assertEqual(len(rows),24)
        for phase,rule in product(('first','linked'),('mentions','values','roles')):
            matches = [r for r in rows if key(r,4)[2:]==(phase,rule)]
            self.assertEqual(len(matches),4)
            self.assertEqual(len({tuple(list(r.values())[4:]) for r in matches}),1)
            self.assertEqual(int(matches[0]['unique_excerpts']),6 if phase=='linked' else 3)

    def test_pack_is_input_only(self):
        with ZipFile(ROOT/'results/inputs.zip') as z:
            self.assertEqual(tuple(z.namelist()),FILES)
            for k in FILES:
                self.assertEqual(z.read(k),source(k).read_bytes())
            self.assertEqual(z.read('HE-04/stimuli.csv'),blind())
            self.assertEqual(blind().splitlines()[0],b'id,first,update')
            self.assertFalse(any('features' in k or 'answers' in k for k in z.namelist()))

    def test_reproduction(self):
        self.assertEqual(sum(int(r['exact_matches']) for r in results('controls')),4228)
        with TemporaryDirectory(dir=ROOT) as scratch:
            target = Path(scratch)/'run'
            run(target)
            expected = ROOT/'results'
            self.assertEqual(sorted(p.name for p in expected.iterdir()),sorted(p.name for p in target.iterdir()))
            for p in target.iterdir():
                self.assertEqual(p.read_bytes(),(expected/p.name).read_bytes(),p.name)


if __name__=='__main__':
    unittest.main()
