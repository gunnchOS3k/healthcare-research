"""Fictional controls, calendar edges, policy and independent verification."""
from itertools import product
from unittest import TestCase

from controls import HERE, PROJECT, OPEN, flows, read, reconcile, service
from daily_check import verify
from timing import (ALL, GRID, PRIMARY, Score, analyze, evaluate, month_events, prepare, rank, stamp)


class Tests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = reconcile()

    def test_invalid_month(self):
        s = read(PROJECT/'months.csv')
        for wrong in (s[:-1], [s[1],*s[1:]], [dict(s[0],process_pct='101'),*s[1:]],
                      [dict(s[0],months='0'),*s[1:]]):
            with self.assertRaises(ValueError):
                service(wrong)

    def test_threshold_and_sign(self):
        pay, cost, adj = flows(self.data)
        self.assertEqual(pay[2],1441440)
        self.assertEqual((sum(pay),sum(cost),adj),(16913120,16200000,300000))
        self.assertEqual(flows(self.data,scale=120)[2],-840000)

    def test_precedence_and_odd_cent(self):
        closing, score, events = month_events(1,5,11,6,False,0,28)
        self.assertEqual(events[1]['end_of_day'],'0.00')
        self.assertEqual((closing,score.low,score.days,score.first,score.depth,score.hidden),(0,-6,3,25,18,3))
        self.assertEqual(stamp(30),'M01D30')
        self.assertEqual(stamp(31),'M02D01')
        self.assertEqual(stamp(720),'M24D30')

    def test_coincident_events(self):
        ending, score, _ = month_events(1,0,0,100,True,-100,5)
        self.assertEqual((ending,score.days,score.first,score.low),(0,0,0,0))
        _, score, _ = month_events(1,0,0,100,False,-100,5)
        self.assertEqual((score.days,score.depth,score.first),(23,2300,5))

    def test_hand_check_and_one_cent_boundary(self):
        parts, monthly, _, _ = prepare(self.data,PRIMARY)
        all_late = evaluate(parts,(),monthly)
        self.assertEqual((all_late.extra,all_late.days,all_late.hidden),(970380,120,120))
        self.assertEqual(stamp(all_late.first),'M03D10')
        self.assertEqual(stamp(all_late.low_day),'M04D25')
        self.assertEqual(min(monthly),349620)
        self.assertEqual(evaluate(parts,ALL,monthly).extra,0)
        augment = all_late.extra
        self.assertEqual(month_events(4,349620+augment,1320000,1441440,False,0,28)[1].low,0)
        self.assertEqual(month_events(4,349620+augment-1,1320000,1441440,False,0,28)[1].low,-1)

    def test_rank_ties(self):
        a = Score(-2,1,1,3,4,3)
        b = Score(-2,1,1,3,5,3)
        self.assertEqual(rank([((4,),a),((1,),a),((2,),b),((3,),b)]),(((1,),a),((2,),b)))

    def test_all_timing_controls(self):
        for setting in GRID:
            parts, monthly, margin, _ = prepare(self.data,setting)
            late, early = [evaluate(parts,x,monthly) for x in ((),ALL)]
            self.assertLessEqual(early.extra,late.extra)
            self.assertLessEqual(early.days,late.days)
            self.assertLessEqual(early.depth,late.depth)
            self.assertEqual(monthly[-1],OPEN+margin)
            self.assertEqual(margin,1013120 if setting[1]==100 else -126880)

    def test_independent_daily_reconstruction(self):
        self.assertEqual(verify(),(4096,2949120,13))

    def test_all_tables(self):
        for name,output in analyze().items():
            self.assertEqual(output,(HERE/'tables'/name).read_bytes())
