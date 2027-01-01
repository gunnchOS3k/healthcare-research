"""Independent expanded-count checks in integer PV units, plus byte regeneration."""
import csv
import importlib.util
import itertools
import tempfile
import unittest
from collections import defaultdict
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('local_a05_threshold', HERE/'run_a05.py')
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
ORDER = ('manual', 'subscribe', 'purchase')
SCALE = 6 * 21**6


def rows(path):
    with (HERE/path).open(newline='') as f:
        return list(csv.DictReader(f))


def units(year):
    return 20**year * 21**(6-year)


def cents(value):
    return str((D(value)/SCALE).quantize(D('0.01')))


def best(scores, allowed):
    return max(allowed, key=scores.__getitem__)


def key(r):
    return tuple(r[k] for k in ('block_minutes', 'subscribe_pattern', 'purchase_pattern',
                   'capital', 'annual', 'scope', 'exposure', 'timing'))


class TestContractThreshold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = rows('results/limits.csv')
        cls.traces = defaultdict(list)
        for w in rows('results/witnesses.csv'):
            cls.traces[key(w)].append(w)
        cls.paid = {}
        for line in rows('../finance/realization/results/calendar.csv'):
            if int(line['paid_units']):
                cls.paid[int(line['adoption_pct']), line['pattern'], int(line['shift'])] = (
                    line['role'], 6*min(int(line['paid_units']), int(line['released_units'])))

    def test_rebuild_all_controls_and_files(self):
        with tempfile.TemporaryDirectory(dir=HERE) as path:
            target = Path(path)
            model.run(target)
            for stem in ['limits.csv', 'witnesses.csv']:
                self.assertEqual((target/stem).read_bytes(), (HERE/'results'/stem).read_bytes())

    def test_full_key_space(self):
        expected = set(itertools.product(('6','30','60','120'), ('aligned','crossed'),
                    ('aligned','crossed'), ('70000','90000'), ('30000','35000'),
                    ('launch','full'), ('specific','common'), ('locked','cutoff','deferred')))
        self.assertEqual(len(self.results), len(expected))
        self.assertEqual(set(map(key, self.results)), expected)
        self.assertEqual(set(self.traces), {key(r) for r in self.results if r['first_possible']})
        self.assertEqual(len(self.traces), 100)

    def independent_case(self, r):
        # All values in 6 * 21^6 units per dollar. Read prior calendar directly.
        q, ps, pp, cap, ann, scope, exposure, timing = key(r)
        allowed = ['manual']
        if int(cap) >= 5000 and int(ann) >= 34000:
            allowed.append('subscribe')
        if int(cap) >= 88000 and int(ann) >= 12000:
            allowed.append('purchase')
        scores = dict(zip(ORDER, [0, -5000*SCALE, -88000*SCALE]))
        reductions = {}
        for year in range(1, 6):
            for j, pattern, pct, annual in (('subscribe', ps, 50, 30000),
                                            ('purchase', pp, 30, 8000)):
                scores[j] -= 6*units(year)*(annual + (4000 if year == 1 else 0))
                for i in range(1, 11):
                    role, available = self.paid[pct if year == 1 else 80, pattern, i]
                    minutes = available - available % int(q)
                    scores[j] += 25*5*minutes*units(year)
                    if scope == 'full' or year == 1:
                        returned = (timing == 'deferred' or (timing == 'cutoff' and year < 5))
                        factor = units(year) - (units(year+1) if returned else 0)
                        reductions.setdefault((year, i, role), {'manual': 0})[j] = 5*minutes*factor
        w = best(scores, allowed)
        if exposure == 'specific':
            for loss in reductions.values():
                for j in ORDER:
                    if j != w:
                        loss[j] = 0
        return allowed, scores, w, reductions

    def test_all_pairwise_bounds_and_joint_witnesses(self):
        for r in self.results:
            with self.subTest(case=key(r)):
                allowed, scores, w, losses = self.independent_case(r)
                total = 25*len(losses)
                self.assertEqual((r['initial'], r['initial_usd'], int(r['paid_occurrences'])),
                                 (w, cents(scores[w]), total))
                reversals = []
                for other in allowed:
                    if other == w:
                        continue
                    # Expand multiplicity as independent integer coefficients. Zero-padding
                    # permits leaving events unused when the effect favors the incumbent.
                    erosions = [max(0, d[w]-d[other]) for d in losses.values()]*25
                    residual = scores[w]-scores[other]
                    if not any(erosions):
                        continue
                    for count, delta in enumerate(sorted(erosions, reverse=True), 1):
                        previous = residual
                        residual -= delta
                        if residual < 0 or (residual == 0 and ORDER.index(other)<ORDER.index(w)):
                            reversals.append((count, ORDER.index(other), other, previous, residual))
                            break
                if not reversals:
                    self.assertEqual(int(r['guaranteed_through']), total)
                    self.assertFalse(any(list(r.values())[-8:]))
                    continue
                n, _, challenger, prev, post = min(reversals)
                self.assertEqual((int(r['guaranteed_through']), int(r['first_possible']),
                                  r['challenger']), (n-1, n, challenger))
                self.assertEqual((r['initial_margin_usd'], r['previous_margin_usd'],
                                  r['final_margin_usd']),
                                 tuple(map(cents, (scores[w]-scores[challenger], prev, post))))
                updated = scores.copy()
                used = 0
                for item in self.traces[key(r)]:
                    idx = (int(item['year']), int(item['shift']), item['role'])
                    d = losses.pop(idx)
                    c = int(item['copies'])
                    self.assertTrue(1 <= c <= 25)
                    used += c
                    for j in ORDER[1:]:
                        updated[j] -= c*d[j]
                        self.assertEqual(cents(c*d[j]), item[j+'_loss_usd'])
                self.assertEqual(used, n)
                self.assertEqual(updated[w]-updated[challenger], post)
                new = best(updated, allowed)
                self.assertNotEqual(new, w)
                self.assertEqual((new, cents(updated[w]), cents(updated[new])),
                                 (r['new_choice'], r['incumbent_after_usd'], r['new_choice_usd']))

    def test_tie_rule_and_all_zero_exposure(self):
        self.assertEqual(model.pick({j: 0 for j in ORDER}, ORDER[::-1]), 'manual')
        step = [(Fraction(3), 1, 1)]
        self.assertEqual(model.first_flip(Fraction(6), step, True)[0], 2)
        self.assertEqual(model.first_flip(Fraction(6), step, False)[0], 3)
        self.assertIsNone(model.first_flip(20, [(0, 1, 1), (-1, 2, 1)], True))
        self.assertIsNone(model.first_flip(75, step, False))

    def test_worked_case(self):
        selected = {key(r)[5:]: r['first_possible'] for r in self.results if
                    key(r)[:5] == ('60','aligned','aligned','90000','35000')}
        self.assertEqual([selected[scope, exposure, timing] for scope, exposure, timing
                         in itertools.product(('launch','full'), ('specific','common'),
                                              ('locked','deferred','cutoff'))],
                         ['8','152','152','','','','3','54','3','89','','103'])


if __name__ == '__main__':
    unittest.main()
