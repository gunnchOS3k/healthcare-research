"""Independent item-level comparator, assignment bounds and reproducibility."""
import csv
from functools import lru_cache
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import audit

HERE = Path(__file__).resolve().parent
DAYS = [('flat', 1), ('flat', 3), ('flat', 6), ('surge', 1), ('surge', 3), ('surge', 6)]
HOURS = range(1, 7)
OFFERS = {'relay': (4, 5, 0), 'satellite': (8, 20, 15)}
RULES = ('priority', 'fifo')


def rows(name):
    with (HERE / 'results' / (name + '.csv')).open() as stream:
        return list(csv.DictReader(stream))


def messages(profile, h, link, rule, j):
    arrivals = ([10] * 6 if profile == 'flat' else [2, 4, 19, 10, 7, 18])[:h]
    rate, hourly, setup = OFFERS[link]
    pending, receipt = [], {}
    for hour, size in enumerate(arrivals, 1):
        new = [(hour, i) for i in range(1, size + 1)]
        if rule == 'priority':
            pending = new[::3] + [a for a in new if a[1] % 3 != 1] + pending
        else:
            pending.extend(new)
        take = len(pending) if hour == h else (rate if j != hour else 0)
        for item in pending[:take]:
            if item in receipt:
                raise ValueError('Duplicate')
            receipt[item] = hour
        pending = pending[take:]
    if len(receipt) != sum(arrivals) or pending:
        raise ValueError('Missing')
    extra = [i for (t, i), done in receipt.items() if t == done and t != h]
    p = sum(i % 3 == 1 for i in extra)
    o = len(extra) - p
    cost = setup + hourly * h
    mean_delay = sum(done + 1 - t for (t, i), done in receipt.items()) / len(receipt)
    return p, o, cost, 9 * p + 3 * o - cost, round(mean_delay, 6)


def independent_bounds(rule, link, key):
    # Subset dynamic program. Only the unused hours and remaining counts matter.
    @lru_cache(None)
    def solve(left, overlap, early):
        if not left:
            return (1, 0, 0) if overlap == early == 0 else (0, None, None)
        profile, h = DAYS[6 - len(left)]
        n = 0
        lower, upper = [], []
        for j in left:
            size, low, high = solve(left - {j}, overlap - int(j <= h), early - int(j < h))
            if size:
                value = messages(profile, h, link, rule, j)[key]
                n += size
                lower.append(low + value)
                upper.append(high + value)
        return n, min(lower, default=None), max(upper, default=None)

    return {(a, b): solve(frozenset(HOURS), a, b) for a in range(7) for b in range(a + 1)
            if solve(frozenset(HOURS), a, b)[0]}


class Margins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = {(r['loss_order'], r['link'], r['dispatch']): r for r in rows('campaign')}

    def test_original_replays_and_fingerprints(self):
        audit.verify()
        checks = audit.reconcile(audit.profiles())
        self.assertEqual([row[1:] for row in checks], [(324, 8), (96, 19), (320, 14)])

    def test_item_oracle_all_days(self):
        self.assertEqual(len(rows('days')), 144)
        for r in rows('days'):
            p, o, c, net, delay = messages(r['profile'], int(r['hours']), r['link'],
                                           r['dispatch'], int(r['loss']))
            self.assertEqual([int(r[k]) for k in ('extra_priority', 'extra_ordinary',
                                                 'cost_usd', 'net_usd')], [p, o, c, net])
            self.assertEqual(float(r['backup_mean_h']), delay)
            self.assertEqual(r['cost_per_priority'], str(round(c / p, 6)) if p else '')
            self.assertEqual(r['break_even_priority'], str(round((c - 3 * o) / p, 6)) if p else '')

    def test_duration_and_undefined_ratios(self):
        for r in rows('duration'):
            gains = [messages(r['profile'], int(r['hours']), r['link'], r['dispatch'], j)[0]
                     for j in HOURS]
            values = [round(int(r['cost_usd']) / p, 6) for p in gains if p]
            self.assertEqual((min(gains), max(gains), gains.count(0)),
                             tuple(int(r[k]) for k in ('min_extra_priority', 'max_extra_priority',
                                                       'undefined_of_six')))
            self.assertEqual((r['min_finite_usd_per_priority'], r['max_finite_usd_per_priority']),
                             (str(min(values)), str(max(values))) if values else ('', ''))

    def test_fixed_margins_and_paired_cases(self):
        self.assertEqual(len(self.plans), 2880)
        for (code, link, rule), r in self.plans.items():
            self.assertEqual(sorted(code), list('123456'))
            data = [messages(p, h, link, rule, int(j)) for (p, h), j in zip(DAYS, code)]
            p, o, c, net = [sum(x[k] for x in data) for k in range(4)]
            self.assertEqual([int(r[k]) for k in ('messages', 'primary_timely', 'timely',
                                                 'priority_timely', 'cost_usd', 'net_usd')],
                             [187, 69, 69 + p + o, 26 + p, c, net])
            self.assertEqual(int(r['positive']), int(net > 0))
            self.assertEqual(float(r['cost_per_priority']), round(c / p, 6))
            self.assertEqual(float(r['break_even_priority']), round((c - 3 * o) / p, 6))
            self.assertEqual(int(r['early']), sum(int(j) < h for (_, h), j in zip(DAYS, code)))
            self.assertEqual(int(r['overlap']), sum(int(j) <= h for (_, h), j in zip(DAYS, code)))

    def test_incremental_contract_and_dispatch(self):
        zero = 0
        for table in ('thresholds', 'dispatch'):
            self.assertEqual(len(rows(table)), 1440)
            for r in rows(table):
                code = r['loss_order']
                if table == 'thresholds':
                    a, b = [self.plans[code, l, r['dispatch']] for l in ('satellite', 'relay')]
                else:
                    a, b = [self.plans[code, r['link'], d] for d in RULES]
                p, o, net = [int(a[k]) - int(b[k]) for k in ('extra_priority', 'extra_ordinary', 'net_usd')]
                self.assertEqual([int(r[k]) for k in ('delta_priority', 'delta_ordinary',
                                                     'delta_net_usd')], [p, o, net])
                if table == 'thresholds':
                    self.assertLess(net, 0)
                    self.assertEqual(int(r['gap_after_ordinary_usd']), 390 - 3 * o)
                    if p:
                        self.assertEqual(float(r['parity_per_priority_usd']), round((390 - 3 * o) / p, 6))
                    else:
                        zero += 1
                        self.assertEqual(r['dispatch'], 'priority')
                        self.assertEqual(code[-1], '3')
                        self.assertGreater(390 - 3 * o, 0)
                        self.assertEqual(r['parity_per_priority_usd'], '')
        self.assertEqual(zero, 120)

    def test_independent_assignment_extrema(self):
        for link, rule in product(OFFERS, RULES):
            subset = [r for r in rows('bounds') if r['link'] == link and r['dispatch'] == rule]
            for k, field in ((0, 'p'), (3, 'net_usd')):
                expected = independent_bounds(rule, link, k)
                observed = {(int(r['overlap']), int(r['early'])):
                            tuple(int(r[t]) for t in ('schedules', 'min_' + field, 'max_' + field))
                            for r in subset if r['overlap'] != 'any'}
                self.assertEqual(expected, observed)
                total, = [r for r in subset if r['overlap'] == 'any']
                uniform = sum(messages(p, h, link, rule, j)[k] for p, h in DAYS for j in HOURS) / 6
                self.assertEqual(float(total['uniform_mean_' + field]), round(uniform, 6))
            for r in subset:
                for order, value in [('worst_order', 'min_net_usd'), ('best_order', 'max_net_usd')]:
                    self.assertEqual(self.plans[r[order], link, rule]['net_usd'], r[value])

    def test_zero_crossing_with_two_hour_swap(self):
        for code, p, net in [('651243', 37, -43), ('653241', 43, 11)]:
            plan = self.plans[code, 'satellite', 'priority']
            self.assertEqual([int(plan[k]) for k in ('overlap', 'early', 'extra_priority',
                                                     'extra_ordinary', 'net_usd')], [2, 2, p, 38, net])

    def test_byte_rebuild(self):
        with TemporaryDirectory(dir=HERE) as directory:
            out = Path(directory)
            audit.run(out)
            self.assertEqual({f.name: f.read_bytes() for f in out.glob('*.csv')},
                             {f.name: f.read_bytes() for f in (HERE / 'results').glob('*.csv')})


if __name__ == '__main__':
    unittest.main()
