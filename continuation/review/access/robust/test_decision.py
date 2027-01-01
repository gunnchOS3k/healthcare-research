"""Small exhaustive and integration checks. No file writes or network."""
import csv
from itertools import combinations, product
from random import Random
from unittest import TestCase

from decision import RESULTS, analyze, bands, extrema, minimax, order, point, reconcile, worst


def seq(bounds):
    return range(bounds[0], bounds[1] + 1)


def enumerate_x(n, d, h, c, sub):
    # Enumerate primitive category values, including incompatible component assignments.
    def matches():
        if sub is None:
            for dev, gap, comp_broad in product(*map(seq, (d, h, c))):
                a = n - dev - comp_broad
                x = gap - a
                if a >= 0 and 0 <= x <= dev:
                    yield x
        else:
            for q, v, w, z, dev in product(*map(seq, sub + (d,))):
                comp_broad = n - dev - w - z
                x = q - w + v - z
                if w <= q and z <= v and q + v in seq(h) and comp_broad in seq(c) and 0 <= x <= dev:
                    yield x
    return set(matches())


def brute_decision(intervals, points, budget):
    keys = sorted(intervals)
    scenarios = list(product(*(seq(intervals[k]) for k in keys)))
    optima = [sum(sorted(s, reverse=True)[:budget]) for s in scenarios]
    def all_sets():
        for selection in combinations(range(len(keys)), budget):
            loss = max(best - sum(s[i] for i in selection) for best, s in zip(optima, scenarios))
            chosen = tuple(keys[i] for i in selection)
            yield loss, -sum(points[k] for k in chosen), chosen
    return min(all_sets())


class FormulaTests(TestCase):
    def test_integer_endpoints_and_infeasibility(self):
        rng = Random(49287)
        feasible = 0
        for _ in range(1500):
            n = rng.randint(1, 6)
            def draw():
                return tuple(sorted((rng.randint(0, n), rng.randint(0, n))))
            base = n, draw(), draw(), draw()
            for sub in (None, tuple(draw() for _ in range(4))):
                xs = enumerate_x(*base, sub)
                if xs:
                    feasible += 1
                    self.assertEqual(extrema(*base, sub), (min(xs), max(xs)))
                else:
                    with self.assertRaises(ValueError):
                        extrema(*base, sub)
        self.assertTrue(500 < feasible < 2900)

    def test_all_choices_and_integer_scenarios(self):
        rng = Random(9190)
        for _ in range(180):
            size = rng.randint(2, 6)
            intervals, points = {}, {}
            for key in range(size):
                lo = rng.randint(0, 5)
                hi = lo + rng.randint(0, 2)
                intervals[key] = lo, hi
                points[key] = rng.randint(lo, hi)
            for budget, chosen in minimax(intervals, points, range(1, size + 1)).items():
                optimum, _, expected = brute_decision(intervals, points, budget)
                self.assertEqual(expected, chosen)
                self.assertEqual(optimum, worst(intervals, chosen)[0])

    def test_ties(self):
        iv = {'c': (0, 2), 'b': (0, 2), 'a': (0, 2)}
        v = {'c': 2, 'b': 0, 'a': 0}
        self.assertEqual(minimax(iv, v, [2])[2], ('a', 'c'))
        self.assertEqual(order(v), ['c', 'a', 'b'])

    def test_reject_invalid(self):
        with self.assertRaises(ValueError):
            minimax({'a': (1, 2)}, {'a': 5}, [1])
        with self.assertRaises(ValueError):
            minimax({'a': (1, 2)}, {'a': 2}, [2])
        with self.assertRaises(ValueError):
            worst({'a': (1, 2)}, ('a', 'a'))


class ReleaseTests(TestCase):
    def test_hand_example_and_bad_partition(self):
        r = reconcile()['1400000US18089010100']
        self.assertEqual(point(r), (1813, 95, 259, 85))
        self.assertEqual(extrema(*bands(r, 1, True)), (16, 114))
        with self.assertRaises(ValueError):
            point(dict(r, B28003_E006=96))
        with self.assertRaises(ValueError):
            point(dict(r, B28003_E003=8, B28003_E005=166))

    def test_stored_results(self):
        for name, output in analyze().items():
            self.assertEqual(output, (RESULTS / name).read_bytes())

    def test_independent_witness_sums(self):
        def rows(name):
            with (RESULTS / (name + '.csv')).open(newline='') as f:
                return list(csv.DictReader(f))
        witnesses = rows('primary_witness')
        for r in rows('decisions'):
            if (r['model'], r['width'], r['objective'], r['k']) != ('nested', '1/4', 'X', '10'):
                continue
            chosen = [w for w in witnesses if w['frame'] == r['frame'] and w['rule'] == r['rule']]
            for flag in ['selected', 'challenger']:
                self.assertEqual(10, sum(int(w[flag]) for w in chosen))
            self.assertEqual(int(r['point']), sum(int(w['X']) for w in chosen if w['selected'] == '1'))
            low = sum(int(w['low']) for w in chosen if w['selected'] == '1')
            high = sum(int(w['high' if w['selected'] == '0' else 'low'])
                       for w in chosen if w['challenger'] == '1')
            self.assertEqual(high - low, int(r['max_regret']))
            self.assertEqual(high - low, sum(int(w['net']) for w in chosen))
