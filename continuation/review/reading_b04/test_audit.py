"""Independently derive the release target and recompute selections from observed cards."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import tempfile
import unittest

import audit

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1]/'oversight/AI-05/inputs'


def table(name, base=HERE/'results'):
    with (base/(name+'.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))


def comparator(strict):
    bad = set()
    reg = table('register',DATA)
    for row in table('briefs',DATA):
        truth, = [s for s in reg if row['period']==s['period'] and row['area']==s['area']]
        rate = Fraction(int(truth['late']),int(truth['scheduled']))
        review = rate>Fraction(1,5) if strict else rate>=Fraction(1,5)
        if (row['recommendation']=='review')!=review or any(
                row[f]!=truth[f] for f in ('scheduled','late','scope')):
            bad.add(row['brief'])
    return bad


# Readable independent constants transcribed from the twelve fixtures.
HIGH = {'D01','D02','D04','D07','D08','D10','D11'}
CUE = {'D03','D06','D07','D11'}
HOLDS = {'direct':{'D01','D04','D10'},'peer':{'D01','D04','D06','D12'},
         'specialist':{'D03','D06','D07','D08','D09'}}


class Verify(unittest.TestCase):
    def test_unaltered_targets_and_controls(self):
        self.assertEqual(comparator(False),{'D01','D03','D04','D06','D07','D08','D09','D11'})
        self.assertEqual(comparator(True)^comparator(False),{'D06','D10'})
        self.assertEqual(len(table('fields')),48)
        self.assertEqual(sum(int(x['exact_match']) for x in table('fields')),38)
        self.assertEqual([int(x['matched_rows']) for x in table('history')],
                         [12,10,9,108,9,48,48,576])
        for column,votes in HOLDS.items():
            role = 'first' if column=='direct' else column
            self.assertEqual(votes,{r['brief'] for r in table('cards',DATA) if r[role]=='hold'})

    def test_every_arbitration(self):
        truth = comparator(False)
        wrong = comparator(True)
        cases = table('decisions')+table('appeals')
        self.assertEqual(len(cases),432+1536)
        for row in cases:
            ids = {'early':range(1,9),'late':range(9,13),'whole':range(1,13)}[row['batch']]
            keys = {f'D{i:02}' for i in ids}
            reader = row['reader']
            contested = row['appeal']
            held = (HOLDS['direct']|HOLDS[reader])&keys
            conflict = (HOLDS['direct']^HOLDS[reader])&keys
            if contested!='none':
                self.assertIn(contested,held)
            def order(i):
                return (i!=contested,i not in HIGH,i not in CUE if row['order']=='cues' else 0,
                        i not in conflict,i)
            queue = sorted(keys,key=order)
            remaining = (5 if reader=='direct' else 1)*len(keys)
            slots = remaining//int(row['cost'])
            checked = set(queue[:slots])
            self.assertEqual(set(row['checked'].split()),checked)
            self.assertEqual(int(row['spare']),remaining-int(row['cost'])*len(checked))
            self.assertEqual(int(row['spent'])+int(row['spare']),5*len(keys))
            after = {i for i in keys if i in ((truth if row['rule']=='inclusive' else wrong)
                                             if i in checked else held)}
            misses = (keys&truth)-after
            self.assertEqual(misses,set(row['missed_ids'].split()))
            self.assertEqual(len(misses),int(row['missed']))
            self.assertEqual(len(misses & HIGH),int(row['high_missed']))
            self.assertEqual(after-truth,set(row['clean_hold_ids'].split()))
            self.assertEqual(len(after-truth),int(row['clean_holds']))
            self.assertEqual(len(held-checked),int(row['unexamined_holds']))
            self.assertEqual(len(keys-held-checked),int(row['unexamined_passes']))
            self.assertEqual(len(held & misses),int(row['wrong_reopened']))

    def test_all_tied_subsets(self):
        observed = defaultdict(set)
        for row in table('ties'):
            observed[row['batch'],row['reader'],row['order'],int(row['cost'])].add(
                frozenset(row['checked'].split()))
        self.assertEqual(len(observed),216)
        for (batch,role,queue,cost),results in observed.items():
            span = {'early':range(1,9),'late':range(9,13),'whole':range(1,13)}[batch]
            keys = {f'D{i:02}' for i in span}
            disagreement = HOLDS['direct'] ^ HOLDS[role]
            weights = {i:4*(i in HIGH)+2*(i in CUE and queue=='cues')+(i in disagreement)
                       for i in keys}
            slots = min(len(keys),len(keys)*(5 if role=='direct' else 1)//cost)
            best = sum(sorted(weights.values(),reverse=True)[:slots])
            allowed = {frozenset(choice) for choice in combinations(keys,slots)
                       if sum(weights[i] for i in choice)==best}
            self.assertEqual(allowed,results)

    def test_agreement_recreated_by_permuting_one_side(self):
        for r in table('paired')+table('public_check'):
            a,b,c,d = [int(r[k]) for k in ('pass_pass','pass_hold','hold_pass','hold_hold')]
            left = [1]*(a+b)+[0]*(c+d)
            right = [1]*a+[0]*b+[1]*c+[0]*d
            same = sum(u==v for u,v in zip(left,right))
            expected = sum(u==v for u in left for v in right)/len(left)
            self.assertAlmostEqual((same-expected)/(len(left)-expected),float(r['kappa']),places=7)
            self.assertAlmostEqual(same/len(left),float(r['agreement']),places=7)
        public, = table('public_check')
        self.assertEqual(round(float(public['kappa']),4),.0645)
        self.assertEqual(round(float(public['agreement'])*100,2),85.79)
        self.assertEqual(int(public['collapsed_mismatches']),489-271)
        self.assertEqual(int(public['broad_missed']),74-46)
        self.assertEqual(int(public['extra_flags']),274-17)
        self.assertEqual(audit.agreement(12,0,0,0)['kappa'],'')

    def test_consequence_of_reserving_one_appeal(self):
        cases = table('appeals')
        def pick(batch):
            r, = [r for r in cases if r['batch']==batch and r['order']=='cues' and
                  r['reader']=='specialist' and r['cost']=='4' and r['rule']=='inclusive'
                  and r['appeal']=='D10']
            return r['checked'],r['displaced'],r['missed_ids'],r['clean_hold_ids']
        self.assertEqual(pick('whole'),('D10 D07 D11','D01','',''))
        self.assertEqual(pick('late'),('D10','D11','D11',''))
        strict, = [r for r in table('decisions') if
                   (r['batch'],r['order'],r['reader'],r['cost'],r['rule'])
                   ==('whole','cues','specialist','1','strict_error')]
        self.assertEqual((strict['missed_ids'],strict['clean_hold_ids'],strict['wrong_reopened']),
                         ('D06','D10','1'))

    def test_invalid_source_fails_closed(self):
        reg,briefs,cards = (table(k,DATA) for k in ('register','briefs','cards'))
        for broken in (reg[:-1],reg+[reg[0]],reg[:-1]+[{**reg[-1],'scheduled':'0'}]):
            with self.assertRaises(ValueError):
                audit.bind(broken,briefs,cards)
        with self.assertRaises(ValueError):
            audit.bind(reg,briefs,cards[:-1]+[{**cards[-1],'peer':'unknown'}])

    def test_rebuild(self):
        with tempfile.TemporaryDirectory(dir=HERE) as directory:
            target = Path(directory)/'check'
            audit.run(target)
            self.assertEqual({p.name:p.read_bytes() for p in target.iterdir()},
                             {p.name:p.read_bytes() for p in (HERE/'results').iterdir()})


if __name__=='__main__':
    unittest.main()
