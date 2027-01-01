"""Offline reconstruction, timing and small-case checks."""
from itertools import product
from unittest import TestCase

from independent import validation
from model import (ROOT, ORIGINAL, BUDGETS, allocate, calendar, capacity, load, losses, paths,
                   predict, profile, read, snapshot, weekday_sums)
from reconcile import verify
from run import analyze, plan


class DataTests(TestCase):
    def test_reconciliation(self):
        self.assertEqual(verify(load()), (1792, 28, 196))

    def test_reject_calendar_defects(self):
        rows = read(ORIGINAL / 'demand.csv')
        for bad in (rows[:-1], [rows[1], *rows[1:]], [dict(rows[0], Meadow='-1'), *rows[1:]],
                    [dict(rows[0], Meadow=None), *rows[1:]]):
            with self.assertRaises(ValueError):
                calendar(bad)
        self.assertEqual(calendar([dict(rows[0], Meadow='0'), *rows[1:]])[0][0], 0)

    def test_scenario_pairing(self):
        for seed in range(4100, 4132):
            pair = paths(weekday_sums(load()), seed)
            for t, (a, b) in enumerate(zip(pair['stable'], pair['shift'])):
                self.assertEqual(sum(a), sum(b))
                self.assertEqual(tuple(y-x for x, y in zip(a, b)),
                                 (6, 4, -6, -4) if 28 <= t < 56 else (0, 0, 0, 0))

    def test_revision_and_recency(self):
        h = [(11, 14, 13, 15)]*63
        snap = snapshot(h, True)
        self.assertEqual(snap[0], (11,)*56 + (8,)*7)
        self.assertEqual(snap[1], (14,)*56 + (10,)*7)
        self.assertEqual(snap[2], (13,)*63)
        self.assertEqual(snap[3], (15,)*63)
        self.assertEqual(profile(snap[2])[1], (7, 14, 21))
        with self.assertRaises(ValueError):
            predict(h[1:], True, (0,)*4)

    def test_frozen_training_boundary_and_target_isolation(self):
        train = load()
        levels = weekday_sums(train)
        self.assertEqual(levels[0], (51, 88, 631, 450))
        self.assertEqual(capacity(levels[0], 100), 153)
        self.assertEqual(weekday_sums(train[:-7] + [(999,)*4]*7), levels)
        future = paths(levels, 4100)['shift']
        # Replace the first target of the shift and all later values by an extreme calendar.
        altered = future[:28] + [(999,)*4]*56
        def action(path, t):
            h = train + path
            return plan(h[t+112:t+175], True, levels[t%7], t, BUDGETS)
        for t in range(29):
            self.assertEqual(action(future, t), action(altered, t))
        self.assertNotEqual(action(future, 29), action(altered, 29))


class DecisionTests(TestCase):
    def test_hand_check(self):
        seats = allocate((18,25,225,165), 153, 28)
        self.assertEqual(seats, (6,9,80,58))
        self.assertEqual(losses((11,13,81,57), seats), ((5,4,1,0),9,1))

    def test_ties_and_zero_weights(self):
        self.assertEqual(allocate((0,0,0,0), 6, 3), (2,1,1,2))
        self.assertEqual(allocate((1,1,1,1), 2, 1), (0,1,1,0))
        self.assertEqual(allocate((1,1,1,1), 0, 2), (0,0,0,0))
        with self.assertRaises(ValueError):
            allocate((-1,4,4,5), 8, 0)

    def test_oracle_by_exhaustion(self):
        for b in range(7):
            options = [r for r in product(range(b+1),repeat=4) if sum(r) == b]
            for y in product(range(4), repeat=4):
                lowest = min(sum(max(a-b, 0) for a, b in zip(y, proposal)) for proposal in options)
                current = allocate((0,3,1,2), b, 2)
                short, pooled, avoidable = losses(y, current)
                self.assertEqual(pooled, lowest)
                self.assertEqual(avoidable, sum(short)-lowest)

    def test_primary_dated_replay(self):
        self.assertEqual(validation(), (13440,160))

    def test_all_tables(self):
        for name, data in analyze().items():
            self.assertEqual((ROOT/'tables'/name).read_bytes(), data)


if __name__ == '__main__':
    import unittest
    unittest.main()
