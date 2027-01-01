"""Run from the validation folder with python3 -B -m unittest -v."""
import csv
import math
import statistics
import tempfile
import unittest
from pathlib import Path

import opening as op


class Validation(unittest.TestCase):
    def test_batch_closed_form(self):
        # Two simultaneous completions every 15 min. Two bays recycle every 50.
        trace = op.calendar([(0, 15, 40)] * 8, 2, 2)
        for i, row in enumerate(trace):
            k = i // 2
            self.assertEqual(row, (0, 15*k, 15*(k+1), 15 + 50*k, 55 + 50*k, 65 + 50*k))
        self.assertEqual(op.summarize(trace), op.Day(75, 50, 8, 0, 0))

    def test_opening_residual(self):
        # Same first six requests, all at opening. A seventh bay starts free.
        rows = [(0, 15, 40)] * 6
        desk, bay = [op.summarize(op.calendar(rows, *capacity, 6))
                     for capacity in [(3, 6), (2, 7)]]
        self.assertEqual(desk.mean_min, 45)
        self.assertEqual(bay.mean_min, 37.5)

    def test_crossover_and_tie(self):
        trace = op.calendar([(0, 20, 40), (2, 12, 40), (8, 12, 40)], 2, 1)
        self.assertEqual([r[3] for r in trace], [64, 14, 114])
        # ID 0 entered earlier. ID 1 finishes at the same time.
        tied = op.calendar([(0, 20, 40), (8, 12, 40)], 2, 1)
        self.assertEqual([r[3] for r in tied], [20, 70])

    def test_clock_boundaries(self):
        trace = op.calendar([(0, 15, 50), (0, 15, 40)], 2, 1)
        self.assertEqual(op.summarize(trace), op.Day(30, 0, 2, 0, 0))
        trace = op.calendar([(445, 15, 140), (446, 15, 140)], 2, 2)
        self.assertEqual(op.summarize(trace), op.Day(0, 0, 1, 1, 11))
        self.assertEqual(op.summarize(op.calendar([], 1, 1, 1)), op.Day(0, 0, 0, 0, 0))

    def test_retime_preserves_work(self):
        rows = op.holdout(1, *op.CELLS[0])
        early = op.compress(rows, 6)
        self.assertEqual([r[0] for r in early[:6]], [0]*6)
        self.assertEqual(early[6:], rows[6:])
        self.assertEqual([r[1:] for r in early], [r[1:] for r in rows])
        self.assertEqual(op.compress([(3, 13, 44)], 6), [(0, 13, 44)])

    def test_invalid(self):
        for row in [(480, 1, 1), (0, 0, 1), (0, 12, math.nan)]:
            with self.assertRaises(ValueError):
                op.calendar([row], 1, 1)
        with self.assertRaises(ValueError):
            op.calendar([], 2, 6, 7)

    def test_thresholds(self):
        self.assertEqual(op.screen((-3, 3), (0, 0)), ('within', 0))
        self.assertEqual(op.screen((-4, -3), (3, 4)), ('unresolved', 0))
        self.assertEqual(op.screen((-5, -4), (2.1, 3)), ('bay', 1))
        self.assertEqual(op.screen((4, 5), (-3, -2)), ('desk', 0))

    def test_replay(self):
        op.verify_inputs()
        checks = op.replay()
        self.assertEqual(len(checks), 8)
        self.assertTrue(all(r[4] == 900 for r in checks))
        self.assertEqual(checks[0][5], 35756)

    def test_replay_rejects_damage(self):
        header, row = op.HISTORY.read_text().splitlines()[:2]
        with tempfile.TemporaryDirectory(dir=op.HERE) as tmp:
            path = Path(tmp) / 'fixture.csv'
            for rows, exc in [([row], ValueError), ([row, row], ValueError),
                              ([row.replace('46.374792', '46.384792')], ArithmeticError)]:
                path.write_text('\n'.join([header] + rows))
                with self.assertRaises(exc):
                    op.replay(path)

    def test_release_boundary(self):
        # Post-run analytical explanation for a six-arrival batch. See learn.md.
        rows = [(0, 15, 40)] * 6
        for k in range(20, 121):
            r = k / 2
            with self.subTest(release=r):
                desk, bay = [op.summarize(op.calendar(rows, *c, 6, release=r)).mean_min
                             for c in [(3, 6), (2, 7)]]
                self.assertEqual(desk, (max(15, r) + max(30, r))/2 - 15)
                self.assertAlmostEqual(bay - desk,
                    (15 - 2*max(15, r) - max(30, r) + 2*max(45, r))/6)

    def test_archive(self):
        # Independent reduction of saved daily contrasts, keyed by day before subtraction.
        def read(file):
            with (op.HERE / 'results' / file).open() as f:
                return list(csv.DictReader(f))

        def key(r):
            return tuple(r[m] for m in ('rate', 'shape', 'scale', 'rush', 'occupied'))

        by_day = {}
        for row in read('daily.csv'):
            series = by_day.setdefault(key(row), {})
            day = int(row['day'])
            self.assertNotIn(day, series)
            series[day] = row
        self.assertEqual(len(by_day), 24)
        for dates in by_day.values():
            self.assertEqual(set(dates), set(range(1, 901)))
        for mode in ['levels', 'changes']:
            saved = read(mode+'.csv')
            target = {k for k in by_day if mode == 'levels' or k[-2:] != ('0','0')}
            self.assertEqual({key(x) for x in saved}, target)
            self.assertEqual(len(saved), len(target))
            for row in saved:
                k = key(row)
                days, original = by_day[k], by_day[k[:3]+('0','0')]
                self.assertTrue(all(days[d]['visits'] == original[d]['visits'] for d in days))
                for suffix in ('min', 'pp'):
                    measure = 'diff_' + suffix
                    obs = [float(days[d][measure]) -
                           (float(original[d][measure]) if mode == 'changes' else 0)
                           for d in sorted(days)]
                    avg = sum(obs) / len(obs)
                    se = math.sqrt(sum((x-avg)**2 for x in obs)/(899*900))
                    z = statistics.NormalDist().inv_cdf(1-.025/(2*(24+20)))
                    for field, expected in [('mean', avg), ('se', se), ('lo', avg-z*se),
                                            ('hi', avg+z*se)]:
                        self.assertAlmostEqual(float(row[field+'_'+suffix]), expected, places=10)
                if mode == 'levels':
                    for field in ('desk_over_min', 'bay_over_min'):
                        self.assertAlmostEqual(float(row[field]), sum(float(x[field])
                                               for x in days.values())/900, places=10)
                    lo, hi = float(row['lo_min']), float(row['hi_min'])
                    choice = 'unresolved'
                    if hi < -3:
                        choice = 'bay'
                    if lo > 3:
                        choice = 'desk'
                    if lo >= -3 and hi <= 3:
                        choice = 'within'
                    self.assertEqual(row['decision'], choice)
                    warning = ((choice == 'bay' and float(row['lo_pp']) > 2)
                               or (choice == 'desk' and float(row['hi_pp']) < -2))
                    self.assertEqual(int(row['tail_warning']), int(warning))

    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=op.HERE) as tmp:
            out = Path(tmp) / 'rerun'
            op.experiment(out)
            self.assertEqual(sorted(p.name for p in out.iterdir()),
                             ['changes.csv', 'daily.csv', 'levels.csv', 'replay.csv'])
            for p in out.iterdir():
                self.assertEqual(p.read_bytes(), (op.HERE / 'results' / p.name).read_bytes())
