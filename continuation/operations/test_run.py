import csv
import itertools
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
import run as r


class Rebuild(unittest.TestCase):
    def test_fresh(self):
        with tempfile.TemporaryDirectory() as name:
            dest = Path(name)
            r.run(dest)
            for file in dest.glob('*/*'):
                self.assertEqual(file.read_bytes(), (r.ROOT/file.relative_to(dest)).read_bytes())
            r.table(dest/'visits.csv', 'visit arrival service stay', r.demands(1, 1, 'uniform', 1))
            self.assertEqual((dest/'visits.csv').read_bytes(), (r.ROOT/'HA-01/visits.csv').read_bytes())

    def test_second_queue(self):
        # Direct evaluation with sorted finish lists instead of heaps.
        for key in itertools.product((1, 1.25), ('uniform', 'mixture'), (1, .8, .5)):
            visits = r.demands(1, *key)
            for x, y in [(2, 6), (2, 7), (3, 6)]:
                intake, bay, transfers, answers = [0]*x, [0]*y, [], []
                for i, a, b, c in visits:
                    t = max(a, sorted(intake)[-x])
                    transfers.append((t+b, i, a, t, c))
                    intake.append(t+b)
                for end, i, a, t, c in sorted(transfers):
                    start = max(end, sorted(bay)[-y])
                    bay.append(start+c+10)
                    answers.append((i, a, t, end, start, start+c, start+c+10))
                self.assertEqual(answers, r.queue(visits, x, y))
        self.assertEqual(r.outcomes([]), [0]*5)
        self.assertEqual(r.outcomes([(1, 0, 60, 61, 61, 70, 80)])[1], 0)
        with self.assertRaises(ValueError):
            r.queue([], 0, 1)

    def test_turnover(self):
        self.assertEqual(r.depart(2, 5, 5), 7)
        self.assertEqual(r.depart(0, 1, 1, f=50, t=50), 1)
        with self.assertRaises(ValueError):
            r.depart(20, -1, 3)
        with self.assertRaises(ValueError):
            list(r.clean([], 'standard', 481))
        self.assertEqual(next(r.clean([(855, 'I01', 1)], 'standard', 45))[-1], 900)
        self.assertEqual(next(r.clean([(856, 'I01', 1)], 'standard', 45))[-1], 945)
        releases = r.read('FS-02/releases.csv')
        self.assertEqual(sum(z[2] for z in releases)-sum(x[2] for x in r.read('HA-04/discharges.csv')), 465)

    def test_coupled(self):
        initial, requests = r.read('HA-04/discharges.csv'), r.read('HA-03/requests.csv')
        self.assertEqual(r.ward(initial, requests, 'standard', 300, 0, 1440)[-1][0], 20)
        with self.assertRaises(ValueError):
            r.ward(initial, requests*2, 'standard', 300, 0)
        for e, roster, m, hold in itertools.product(range(17), r.SHIFTS, [300, 900], [0, 2]):
            new = requests[:e]+requests[16:]
            episodes, census, costs, metrics = r.ward(initial, new, roster, m, hold)
            self.assertEqual({i[0] for i in initial+new}, {i[0] for i in episodes})
            self.assertEqual(len(initial+new), len(episodes))
            rooms, staff = defaultdict(set), defaultdict(set)
            days = 0
            for v, rm, a, admit, c, dep, j, day, start, ready in episodes:
                self.assertTrue(a <= admit <= c <= dep <= start < ready)
                opening = r.SHIFTS[roster][j]+day*1440
                self.assertTrue(opening <= start < ready <= opening+480)
                self.assertEqual(ready-start, 45)
                for book, unit, begin in [(rooms, rm, admit), (staff, j, start)]:
                    resource = set(range(begin, ready))
                    self.assertFalse(book[unit] & resource)
                    book[unit].update(resource)
                days = max(days, day+1)
            self.assertEqual(costs, [16*days, 480*days, 2*days, 40*days, len(episodes)*5])
            self.assertEqual(metrics[-1], 520*days+5*len(episodes))
            self.assertEqual(sum(len(x) for x in staff.values()), 45*len(episodes))
            transitions = {t for row in episodes for t in [row[i] for i in (2, 3, 5, 8, 9)]}
            self.assertTrue(transitions.issubset({row[0] for row in census}))
            for t, occ, dirty, busy, vacant, board in census:
                self.assertEqual(occ+dirty+busy+vacant, 8)
                self.assertEqual(8-vacant, sum(t in x for x in rooms.values()))
                self.assertEqual(busy, sum(t in x for x in staff.values()))
                self.assertEqual(occ, sum(row[3] <= t < row[5] for row in episodes))
                self.assertEqual(board, sum(row[2] <= t < row[3] for row in episodes))
