"""Fictional exercise controls, counterexamples and independent checks."""
import contextlib
import io
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import survey, recovery, board, independent
from common import ROOT, read
from run import run


class SurveyTests(TestCase):
    def test_historical_and_sign(self):
        cells = survey.data()['Both']
        self.assertEqual(survey.gap(cells,'Equal'),-F(9,7))
        self.assertEqual(survey.gap(cells,'Pooled'),12)
        self.assertEqual(cells['A_West'],(280,40,16))
        self.assertEqual(independent.survey_bound(),36)

    def test_resolution_impact(self):
        data = read(ROOT/'results'/'survey.csv')
        results = {r['policy']:r for r in data if (r['wave'],r['weighting'],r['checks'])==('Both','Equal','100')}
        self.assertEqual(results['max_width']['remaining_width_pp'],'64.010989')
        self.assertEqual(results['most_missing']['remaining_width_pp'],'74.626068')
        self.assertEqual([results['max_width'][k] for k in ('A_East','A_West','B_East','B_West')],
                         ['20','0','0','80'])
        for r in data:
            self.assertEqual(sum(int(r[k]) for k in ('A_East','A_West','B_East','B_West')),int(r['used']))

    def test_zero_and_one_boundary(self):
        fixture={s+'_'+t:(1,1,1) for s in ('A','B') for t in ('East','West')}
        self.assertEqual(survey.gap(fixture,'Equal',0,100),0)
        self.assertEqual(survey.ordering(fixture,'Equal','max_width'),[])
        fixture['B_West']=(2,1,1)
        self.assertEqual(survey.gap(fixture,'Equal',100,0),25)


class RecoveryTests(TestCase):
    def test_direct_cases(self):
        inputs = recovery.source()
        jobs = recovery.actions(recovery.route(inputs,'unit',0,0),60)
        self.assertEqual(jobs,{'Q02':(90,135),'Q03':(110,130),'Q12':(285,320)})
        self.assertEqual(recovery.assign(jobs,'fifo')['Q03'],(110,130,1))
        self.assertEqual(recovery.oracle(jobs),3)
        self.assertEqual(recovery.oracle({}),0)

    def test_defer_unrecoverable_without_erasing(self):
        jobs = {'a':(0,19),'b':(0,20)}
        fifo = recovery.assign(jobs,'fifo')
        better = recovery.assign(jobs,'feasible_due')
        self.assertEqual(sum(x[2] for x in fifo.values()),0)
        self.assertEqual(sum(x[2] for x in better.values()),1)
        self.assertEqual(len(better),2)
        self.assertEqual(recovery.oracle(jobs),1)

    def test_all_upper_controls(self):
        self.assertEqual(independent.recovery_bound(),84)
        for r in read(ROOT/'results'/'recovery.csv'):
            self.assertEqual(int(r['first_late']),int(r['followup_on_time'])+int(r['followup_late']))
            self.assertEqual(r['actual_resolution'],'unknown')


class BoardTests(TestCase):
    def test_invalid_breaks_streak(self):
        series = {'w':[(12,100),(13,100),(None,100),(12,0),(14,100),(14,100),(12,100)]}
        flags = board.alerts(series,'rate','persistent')
        self.assertEqual([r[-2] for r in flags],[1,2,0,0,1,2,3])
        self.assertEqual([r[1] for r in flags if r[-1]],[7])

    def test_delayed_end_and_pending(self):
        points = {'w':[(0,100)]*7+[(16,100)]}
        f = board.alerts(points,'rate','spike')
        self.assertEqual(board.operational(f,1,1,'oldest'),([],0,1))
        self.assertEqual(board.hindsight(f,{'w':(8,8)},1,1),0)
        self.assertEqual(board.hindsight(f,{'w':(8,8)},1,0),1)

    def test_independent_all_settings(self):
        self.assertEqual(independent.board_bound(),72)
        r = read(ROOT/'results'/'board.csv')
        chosen = [row for row in r if (row['view'],row['trigger'],row['slots'],row['priority'])==
                  ('rate','either','1','oldest')]
        self.assertEqual([(x['detected'],x['ceiling']) for x in chosen],[('3','5'),('2','3')])


class BuildTests(TestCase):
    def test_byte_repeat_private_folder(self):
        with TemporaryDirectory(dir=ROOT) as tmp, contextlib.redirect_stdout(io.StringIO()):
            out = Path(tmp)/'new'
            run(out)
            dest = ROOT/'results'
            self.assertEqual(sorted(p.name for p in out.iterdir()),sorted(p.name for p in dest.iterdir()))
            for p in out.iterdir():
                self.assertEqual((dest/p.name).read_bytes(),p.read_bytes())
