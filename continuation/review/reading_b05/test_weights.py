"""Second calculation from archived counts, exact breakpoints and negative time controls."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import unittest

import compare as model

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / 'forecast_holdout/tables'
RULES = ('frozen', 'lag7', 'mean7', 'weekday4', 'neighbors3')
PRIMARY = ('shift', 'lag7low', '100', 'all')


def read(name, source=False):
    folder = ARCHIVE if source else HERE / 'results'
    with (folder / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


def key(r):
    return tuple(r[f] for f in ('path', 'feed', 'pct', 'block'))


def best(costs):
    return '|'.join(m for m in RULES if costs.get(m) == min(costs.values()))


def loss(v, w):
    return v[0] * w + v[1]


class Thresholds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = defaultdict(dict)
        cls.paths = defaultdict(lambda: defaultdict(dict))
        cls.demand = defaultdict(dict)
        for r in read('seeds', True):
            cls.paths[key(r)][r['seed']][r['model']] = int(r['low_short']), int(r['high_short'])
        for k, cases in cls.paths.items():
            for m in RULES:
                cls.lines[k][m] = tuple(map(sum, zip(*(r[m] for r in cases.values()))))
        for r in read('group_scores', True):
            if r['group'] in ('low', 'high') and r['model'] == 'frozen':
                cls.demand[key(r)][r['group']] = int(r['actual'])

    def test_exact_envelope_all_crossings(self):
        intervals = defaultdict(list)
        for r in read('envelope'):
            intervals[key(r)].append((r['model'], Q(r['lower_inclusive']),
                                      Q(r['upper_inclusive']) if r['upper_inclusive'] else None))
        self.assertEqual(len(intervals), 48)
        for k, lines in self.lines.items():
            points = {Q(1)}
            for (a, b), (c, d) in combinations(lines.values(), 2):
                if a != c and Q(d - b, a - c) >= 1:
                    points.add(Q(d - b, a - c))
            order = sorted(points)
            probes = points | {(a + b) / 2 for a, b in zip(order, order[1:])} | {max(points) + 1}
            for w in probes:
                costs = {m: loss(v, w) for m, v in lines.items()}
                indicated = {m for m, lo, hi in intervals[k] if w >= lo and (hi is None or w <= hi)}
                self.assertEqual(indicated, {m for m in RULES if costs[m] == min(costs.values())})
            self.assertTrue(all(lo in points and (hi is None or hi in points)
                                for _, lo, hi in intervals[k]))

    def test_rankings_and_case_removal(self):
        output = read('choices')
        self.assertEqual(len(output), 240)
        for r in output:
            k, w = key(r), Q(r['low_weight'])
            if r['score'] == 'equal_rates':
                self.assertEqual(w, Q(self.demand[k]['high'], self.demand[k]['low']))
            cases = self.paths[k]
            paths = [{m: loss(x, w) for m, x in v.items()} for v in cases.values()]
            totals = {m: sum(v[m] for v in paths) for m in RULES}
            self.assertEqual(r['best'], best(totals))
            self.assertEqual(r['best_simple'], best({m: totals[m] for m in RULES[:-1]}))
            changes = 0
            for i in range(32):
                other = {m: totals[m] - paths[i][m] for m in RULES}
                changes += best(other) != r['best']
            self.assertEqual(changes, int(r['omissions_changed']))
            vals = [v['neighbors3'] - v['weekday4'] for v in paths]
            self.assertEqual((sum(vals), min(vals), max(vals)),
                             tuple(Q(r[a]) for a in ('delta_total', 'delta_min', 'delta_max')))
            self.assertEqual((sum(x < 0 for x in vals), vals.count(0), sum(x > 0 for x in vals)),
                             tuple(int(r[a]) for a in ('wins', 'ties', 'losses')))
        special = self.paths[PRIMARY]['4102']
        self.assertEqual(loss(special['neighbors3'], 2) - loss(special['weekday4'], 2), 58)
        costs = {m: loss(v, 2) - loss(special[m], 2) for m, v in self.lines[PRIMARY].items()}
        self.assertEqual(best(costs), 'neighbors3')
        self.assertEqual(costs['neighbors3'] - costs['weekday4'], -4)

    def test_worst_regret_and_perfect_information(self):
        for r in read('regret'):
            lines = self.lines[key(r)]
            m = r['model']
            regrets = []
            for w in (Q(1), Q(5, 4), Q(3, 2), Q(7, 4), Q(2)):
                costs = {k: loss(v, w) for k, v in lines.items()}
                regrets.append(costs[m] - min(costs.values()))
            self.assertEqual(max(regrets), int(r['worst_regret']))
        for need in product(range(3), repeat=4):
            for n in range(5):
                for w in (Q(1), Q(3, 2), Q(4)):
                    costs = []
                    for a in product(range(n + 1), repeat=4):
                        if sum(a) == n:
                            costs.append(sum(c * max(0, y - b) for y, b, c in zip(need, a, (w, w, 1, 1))))
                    self.assertEqual(model.lower(need, n, w), min(costs))
        report = read('ranking')
        self.assertEqual(len(report), 1200)
        pool = {key(r): int(r['pooled']) for r in read('totals', True)}
        for r in report:
            # Every actual ticket level here exceeds the low group total on every day.
            self.assertEqual(float(r['lower_bound']), pool[key(r)])
            line = self.lines[key(r)][r['model']]
            self.assertAlmostEqual(float(loss(line, Q(r['low_weight']))), float(r['loss']), delta=0.00000051)

    def test_full_future_evaluation(self):
        observed = read('timing')
        self.assertEqual(len(observed), 1024)
        for r in observed:
            w = int(r['weight'])
            k = PRIMARY[:3] + (r['block'],)
            values = self.paths[k][r['seed']]
            costs = {m: loss(v, w) for m, v in values.items()}
            self.assertEqual(costs[r['assigned']], int(r['loss']))
            self.assertEqual(int(r['regret']), costs[r['assigned']] - min(costs.values()))
            if r['selector'] == 'leaked':
                before = '01-28' if r['block'] == '29-56' else '29-56'
                h = self.paths[PRIMARY[:3] + (before,)][r['seed']]
                self.assertEqual(r['assigned'], min(RULES, key=lambda m: loss(h[m], w)))
        for r in read('next_block'):
            selected = [s for s in observed if (s['weight'], s['selector']) == (r['weight'], r['selector'])
                        and r['block'] in ('both', s['block'])]
            self.assertEqual(len(selected), int(r['decisions']))
            for field in ('loss', 'regret', 'changed_vs_leaked', 'loss_vs_leaked'):
                self.assertEqual(sum(int(s[field]) for s in selected), int(r[field]))

    def test_no_future_and_visible_snapshot(self):
        raw = read('example', True)
        appointments = defaultdict(list)
        for r in raw:
            appointments[r['method']].append((tuple(map(int, r['actual'].split())),
                                               tuple(map(int, r['allocations'].split()))))
        for start in (0, 28):
            block = {m: a[start:start+28] for m, a in appointments.items()}
            for w, strategy in product((1, 2), ('mature', 'visible', 'leaked')):
                totals = {}
                for m, jobs in block.items():
                    parts = []
                    for t, (y, slots) in enumerate(jobs):
                        if strategy == 'mature' and t >= 21:
                            break
                        for i, count in enumerate(y):
                            observed = count
                            if i < 2 and t >= 21 and strategy == 'visible':
                                observed = int(Q(3, 4) * count)
                            parts.append((w if i < 2 else 1) * max(0, observed - slots[i]))
                    totals[m] = sum(parts)
                pick = min(totals, key=totals.get)
                self.assertEqual(pick, model.choose_block(block, w, strategy))
                expected_block = '29-56' if start == 0 else '57-84'
                result, = [r for r in read('timing') if r['seed'] == '4100' and r['block'] == expected_block
                           and r['selector'] == strategy and int(r['weight']) == w]
                self.assertEqual(pick, result['assigned'])
                extra = {m: a + [((100, 0, 0, 0), (0, 0, 0, 100))] for m, a in block.items()}
                with self.assertRaises(ValueError):
                    model.choose_block(extra, w, strategy)
                altered = {m: a[:21] + [((800, 800, 0, 0), x) for y, x in a[21:]] for m, a in block.items()}
                if strategy == 'mature':
                    self.assertEqual(pick, model.choose_block(altered, w, strategy))
        # Final counts 4 and 5 have the same displayed count at 3/4 precision.
        def stub(total):
            return {m: [((0, 0, 0, 0), (0, 0, 0, 5))] * 21 +
                    [((total, 0, 0, 0), (4 if m == 'frozen' else 5, 0, 0, 1 if m == 'frozen' else 0))]
                    * 7 for m in RULES}
        self.assertEqual(model.choose_block(stub(4), 2, 'visible'), model.choose_block(stub(5), 2, 'visible'))
        self.assertNotEqual(model.choose_block(stub(4), 2, 'leaked'), model.choose_block(stub(5), 2, 'leaked'))

    def test_frozen_rebuild(self):
        with TemporaryDirectory(dir=HERE) as name:
            out = Path(name)
            model.build(out)
            self.assertEqual([int(r['rows']) for r in read('controls')], [1792, 7680, 1680, 240])
            self.assertEqual({p.name: p.read_bytes() for p in out.glob('*.csv')},
                             {p.name: p.read_bytes() for p in (HERE / 'results').glob('*.csv')})


if __name__ == '__main__':
    unittest.main()
