"""Offline timing checks and explicitly fictitious boundary examples."""
from itertools import product
from unittest import TestCase
from independent import verify
from timing import (CAPS, CLOSE, DRIFTS, HIST, ROOT, analyze, bounds, minimum, need, options,
                    read, reconcile, timetable, windows)


class TimingTests(TestCase):
    def setUp(self):
        self.trips = reconcile()

    def test_empty_cases_and_outages(self):
        self.assertEqual(windows(self.trips,840,0,90,connected=False), {})
        self.assertEqual(options(windows(self.trips,840,0,90,removed=3),15), [])
        self.assertEqual(options(windows(self.trips,840,0,90,removed=2),15), [(660,2,3)])
        self.assertEqual(options(windows(self.trips,840,0,60),1), [])

    def test_wait_and_drift_edges(self):
        self.assertEqual(need(582,882,660,0), 87)
        self.assertEqual(bounds(582,882,840,0,87)[:2], (660,660))
        self.assertEqual(bounds(582,882,840,0,86)[:2], (661,660))
        self.assertEqual(options(windows(self.trips,1020,5,90),1),[(657,2,3)])
        self.assertEqual(options(windows(self.trips,1020,5,90),5),[])
        self.assertEqual(options(windows(self.trips,1020,6,90),1),[])

    def test_earliest_tie(self):
        self.assertEqual(need(462,882,604,15),143)
        self.assertEqual(need(462,882,605,15),143)
        self.assertEqual(minimum(self.trips,840,15,1),(143,604,1,3))

    def test_monotone_constraints(self):
        def action(c,d,q,g=1):
            return set(options(windows(self.trips,c,d,q),g))
        for c,d in product(CLOSE.values(), DRIFTS):
            for low,high in zip(CAPS,CAPS[1:]):
                self.assertLessEqual(action(c,d,low),action(c,d,high))
        for c,q in product(CLOSE.values(), CAPS):
            for low,high in zip(DRIFTS,DRIFTS[1:]):
                self.assertGreaterEqual(action(c,low,q),action(c,high,q))
        for d,q in product(DRIFTS,CAPS):
            self.assertLessEqual(action(840,d,q),action(1020,d,q))
            for g1,g2 in ((1,5),(5,15),(15,30)):
                self.assertLessEqual(action(1020,d,q,g2),action(1020,d,q,g1))

    def test_reject_invalid(self):
        raw = read(HIST/'itinerary.csv')
        for bad in (raw[:-1], [raw[1],*raw[1:]], [dict(raw[0],stop_out='345'),*raw[1:]],
                    [dict(raw[0],stop_back=''),*raw[1:]]):
            with self.assertRaises(ValueError):
                timetable(bad)

    def test_all_uncertainty_corners_and_nearby_minutes(self):
        # Direct event replay for the worked pair with and without each edge condition.
        for s,close,d in product(range(650,666),CLOSE.values(),(0,5)):
            def okay(delay,first,visit,last,slip):
                arrival = 582 + delay + first
                begin = s + slip
                finish = begin + visit
                return (s-10 >= 540 and arrival+10 <= s and begin-arrival-10 <= 90
                        and finish <= close and 0 <= 882-finish-last-10 <= 90)
            brute = all(okay(*x) for x in product((0,30),(5,30),(120,180),(5,30),(0,d)))
            lo,hi,*_ = bounds(582,882,close,d,90)
            self.assertEqual(brute,lo<=s<=hi)

    def test_separate_enumeration(self):
        self.assertEqual(verify(), (640,32,258))

    def test_regeneration(self):
        for name,content in analyze().items():
            self.assertEqual((ROOT/'tables'/name).read_bytes(),content)
