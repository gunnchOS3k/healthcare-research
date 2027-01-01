"""Timing, attribution and reconstruction tests. No writes outside a private temporary folder."""
import contextlib
import io
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from common import ROOT, read
from journey import Input, simulate, measures, requests
from forms import checked_forms, classify
from independent import pe_check,hi_check
from run import run


class QueueTests(TestCase):
    def test_tied_desk_return(self):
        day = {1:Input(-10,1,3,5,10),2:Input(1,0,5,4,10)}
        # Both become eligible at minute 16, one after an 8-minute form.
        returning = simulate(day,2,0,1,'return_first')
        fresh = simulate(day,2,0,1,'fresh_first')
        self.assertEqual((returning[1][3],returning[2][1]),(16,21))
        self.assertEqual((fresh[1][3],fresh[2][1]),(21,16))
        self.assertEqual(returning,simulate(day,2,0,1,'ascending'))
        self.assertEqual(fresh,simulate(day,2,0,1,'descending'))

    def test_positive_duration_preserved(self):
        day = requests()[1]
        for spaced, expected in [(0,(8,21,42,50)),(1,(26,4,25,51))]:
            logs = simulate(day,2,spaced,0,'ascending')
            scores,_ = measures(day,logs,0)
            self.assertEqual(scores[4][:4],expected)
            self.assertEqual(scores[4].active,21)
            self.assertEqual(logs[4][3]-logs[4][2],8)
            self.assertEqual(logs[4][3],logs[4][4])

    def test_minute_replay(self):
        self.assertEqual(pe_check(),(60,7200))


class FormsTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = checked_forms()
        cls.counts = Counter(r['intake_id'] for r in cls.data)

    def test_late_blank_and_disagreement(self):
        v2,v4 = self.data[1],self.data[3]
        self.assertEqual(classify(v2,'CID','last',0,self.counts),'discrepant')
        self.assertEqual(classify(v2,'IDC','last',0,self.counts),'match')
        self.assertEqual(classify(v4,'DCI','last',0,self.counts),'missing')
        self.assertEqual(classify(v4,'DCI','last_nonempty',0,self.counts),'match')

    def test_unreliable_link(self):
        for r in self.data:
            expected = 'attribution_hold' if r['visit'] in ('v1','v3') else 'match'
            self.assertEqual(classify(r,'IDC','confirmed',1,self.counts),expected)
            self.assertEqual(classify(r,'IDC','require_timestamp',0,self.counts),'policy_hold')
            self.assertEqual(classify(dict(r,desk_route=''),'IDC','confirmed',0,self.counts),'attribution_hold')

    def test_joint_order_enumeration(self):
        self.assertEqual(hi_check(),(40,10*(6**4+3**4+2**4+2**4)))

    def test_witnesses(self):
        for row in read(ROOT/'results'/'hi.csv'):
            for kind in ('min','max'):
                orders = dict(p.split('=') for p in row[kind+'_witness'].split())
                hits = sum(classify(r,orders[r['visit']],row['rule'],int(row['masked_visit']),
                                    self.counts)=='match' for r in self.data)
                self.assertEqual(hits,int(row[kind+'_matches']))


class BuildTests(TestCase):
    def test_private_temporary_build(self):
        with TemporaryDirectory(dir=ROOT) as temp, contextlib.redirect_stdout(io.StringIO()):
            fresh = Path(temp)/'results'
            run(fresh)
            held = ROOT/'results'
            self.assertEqual(sorted(p.name for p in fresh.iterdir()),sorted(p.name for p in held.iterdir()))
            for f in fresh.iterdir():
                self.assertEqual(f.read_bytes(),(held/f.name).read_bytes())
