"""Independent counters use aggregate counts and direct enumeration."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import audit

HERE = Path(__file__).resolve().parent
# Original staff, voluntary, respondents and respondent yes. Last column is
# the constructed all-cause count held fixed in the main case.
CELLS = [(100,10,75,28,12),(400,36,280,135,44),(400,16,350,82,24),(100,3,70,26,5)]


def read(name):
    with (HERE / 'results' / (name + '.csv')).open(newline='') as file:
        return list(csv.DictReader(file))


def diff(values):
    a,b,c,d = values
    return ((b-a)+(d-c))*50


def match_rule(e,v,n,r):
    # e is respondent exits out of v, reversed from the replay's parametrization.
    return F(e,r) <= F(v-e,n-r) <= 3*F(e,r)


def enumerate_main(restrict):
    # Start with independent completions among survey respondents by reason.
    alternatives = []
    for n,v,r,y,t in CELLS:
        allowed = []
        for vr, other in product(range(v+1),range(t-v+1)):
            if restrict and not match_rule(vr,v,n,r):
                continue
            if r-vr-other < 0 or n-r < t-vr-other:
                continue
            allowed.append((vr,other))
        alternatives.append(allowed)
    return alternatives


class Check(unittest.TestCase):
    def test_public_aggregate_arithmetic(self):
        observed = read('external')
        self.assertAlmostEqual(float(observed[0]['value']),207*100/348,places=6)
        self.assertAlmostEqual(float(observed[1]['value']),83*100/143,places=6)
        self.assertEqual([int(F(r['value'])) for r in observed[2:]],
                         [206+41,154+23,447-443,154-206,23-41,624-690])

    def test_standardization_shift_and_selection(self):
        rows = read('scenarios')
        self.assertEqual(len(rows),250)
        self.assertEqual(len(read('margins')),500)
        self.assertEqual([int(r['rows']) for r in read('prior')],[6,11,363,76,27,6,3,1])
        for row in rows:
            k,d = int(row['other_pct']),int(row['shift_each_unit'])
            self.assertEqual(F(row['voluntary_std_pp']), -1)
            self.assertEqual(F(row['all_std_pp']), -1 + F(5*d,4))
            self.assertEqual(F(row['all_pool_pp']), F(26+8*d,10))
            self.assertEqual(F(row['raw_item_low_pp']),F(-105,8))
            self.assertEqual(F(row['raw_item_high_pp']),F(285,8))
            if not int(row['assignments']):
                self.assertEqual((row['direction'],row['lower_pp'],row['upper_pp']),('infeasible','',''))
            if k==2 and d==1 and row['target_rr']=='2':
                self.assertGreater(F(row['all_std_pp']),0)
                self.assertLess(F(row['all_respondent_std_pp']),0)
        for row in read('margins'):
            n,r = int(row['staff']),int(row['respondents'])
            x,b = int(row['nonrespondent_all']),int(row['respondent_all'])
            target = F(row['target_rr'])
            # Choose the closest pair by searching for minimum cross-product residual.
            expected = min(range(x+b+1),key=lambda q:(abs(q*r-target*(n-r)*(b+x-q)),-q))
            self.assertEqual(x,expected)

    def test_observationally_indistinguishable_main(self):
        for label in ('free','one_to_three'):
            fixed = []
            for j, choices in enumerate(enumerate_main(label!='free')):
                fixed.append([(v,o) for v,o in choices if v+o == (7,24,19,3)[j]])
            predicted = {}
            for assignment in product(*fixed):
                counts = tuple(c[1]-v for c,(v,o) in zip(CELLS,assignment))
                predicted[counts] = diff([F(v,c[2]) for c,(v,o) in zip(CELLS,assignment)])
            actual = [r for r in read('main_assignments') if r['voluntary_rr']==label]
            self.assertEqual(len(actual),len(predicted))
            self.assertEqual(len(actual), 486 if label=='free' else 81)
            for r in actual:
                key = tuple(int(r[f]) for f in ('NL','NH','SL','SH'))
                self.assertAlmostEqual(float(predicted.pop(key)),float(r['gap_pp']),places=6)
            self.assertFalse(predicted)
        tight = [r for r in read('witnesses') if r['voluntary_rr']=='one_to_three']
        self.assertEqual([int(r['respondent_voluntary']) for r in tight],[7,16,14,2,5,24,12,2])
        self.assertEqual([int(r['respondent_voluntary'])+int(r['respondent_other']) for r in tight],
                         [7,24,19,3]*2)

    def test_ratio_envelope_without_target_rounding(self):
        possibilities = []
        for (n,v,r,y,t), choices in zip(CELLS,enumerate_main(True)):
            possibilities.append([(v0+o,F(v0,r)) for v0,o in choices if match_rule(v0+o,t,n,r)])
        paired = defaultdict(list)
        for choices in product(*possibilities):
            key = tuple(c[4]-p[0] for c,p in zip(CELLS,choices))
            paired[key].append(diff([p[1] for p in choices]))
        actual = read('ratio_envelope')
        self.assertEqual(len(actual),len(paired))
        self.assertEqual(len(actual),220)
        counts = Counter()
        for row in actual:
            key = tuple(int(row[f]) for f in ('NL','NH','SL','SH'))
            data = paired.pop(key)
            self.assertEqual(len(data),int(row['assignments']))
            self.assertAlmostEqual(float(min(data)),float(row['lower_pp']),places=6)
            self.assertAlmostEqual(float(max(data)),float(row['upper_pp']),places=6)
            counts['both' if min(data)<0<max(data) else 'tie' if 0 in data else 'negative']+=1
        self.assertEqual(counts,{'both':128,'tie':4,'negative':88})

    def test_item_bounds_via_joint_counts(self):
        # Enumerate every possible yes count among respondent leavers.
        ranges = []
        for (n,v,r,y,t),e in zip(CELLS,[7,24,19,3]):
            possible = []
            for a in range(y+1):
                if a<=e and y-a<=r-e:
                    possible.append((F(t*a,e)+F((n-t)*(y-a),r-e))/n)
            ranges.append(possible)
        extrema = [diff(xs) for xs in product(*ranges)]
        target, = (r for r in read('scenarios') if r['other_pct']=='2' and
                   r['shift_each_unit']=='0' and r['target_rr']=='2' and r['voluntary_rr']=='free')
        self.assertAlmostEqual(float(target['conditional_item_low_pp']),float(min(extrema)),places=6)
        self.assertAlmostEqual(float(target['conditional_item_high_pp']),float(max(extrema)),places=6)

    def test_failures_and_empty_strata(self):
        toy = audit.Cell(10,1,5,2)
        self.assertEqual(audit.target_count(toy,1,F(1)),1)
        self.assertEqual(audit.item(toy,5,5),(F(1,5),F(7,10)))
        self.assertEqual(audit.item(toy,5,0),(F(1,5),F(7,10)))
        self.assertEqual(audit.support(toy,1,1,True),[])
        with self.assertRaises(ValueError):
            audit.support(toy,3,4,False)
        with self.assertRaises(ValueError):
            audit.target_count(toy,10,F(10))

    def test_byte_rebuild(self):
        with TemporaryDirectory(dir=HERE) as folder:
            out = Path(folder)/'fresh'
            audit.run(out)
            self.assertEqual({f.name:f.read_bytes() for f in out.iterdir()},
                             {f.name:f.read_bytes() for f in (HERE/'results').iterdir()})


if __name__ == '__main__':
    unittest.main()
