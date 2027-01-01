"""Local tests only, including an independent event clock and a private temporary rebuild."""
import contextlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from control import ROOT, inputs, read
from study import eligible, endpoint, needed, run, simulate
from independent import field_check,referrals_check


class StudyTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages,cls.routes = inputs()

    def test_date_mask_and_expiry(self):
        gaps = lambda d,m:needed(*self.pages,d,m,'strict')
        self.assertEqual(sum(map(len,gaps('2027-01-26',False).values())),11)
        self.assertEqual(sum(map(len,gaps('2027-01-27',False).values())),15)
        self.assertEqual(gaps('2027-01-01',True),gaps('2027-01-27',False))
        with self.assertRaises(ValueError):
            gaps('2026-12-26',False)

    def test_reuse_and_regions(self):
        self.assertEqual(field_check(),128)
        r = read(ROOT/'results'/'directory.csv')
        self.assertEqual((r[5]['best_complete'],r[5]['guaranteed_one_failure']),('2','1'))
        self.assertEqual((r[5]['min_both_regions'],r[5]['min_both_regions_one_failure']),('4','9'))

    def test_age_and_missing(self):
        units,requests = self.routes
        self.assertTrue(eligible(dict(units['D'],age_days='30'),requests['Q4'],()))
        self.assertFalse(eligible(dict(units['D'],age_days='31'),requests['Q4'],()))
        self.assertFalse(eligible(units['G'],requests['Q6'],('G',)))
        self.assertFalse(eligible(units['H'],requests['Q7'],('H',)))

    def test_send_reply_and_completion_boundary(self):
        event = dict(case='Q1',stage='first',sent=10,received=30,owner='x')
        measure = lambda t:endpoint(['Q1'],[event],t)
        self.assertEqual(measure(9)['unsent'],1)
        self.assertEqual(measure(10)['sent_no_reply'],1)
        self.assertEqual(measure(30)['owner_cases'],1)
        self.assertEqual(measure(89)['possible_max'],0)
        self.assertEqual(measure(90)['possible_max'],1)
        self.assertEqual(measure(90)['actual_service'],'unknown')

    def test_two_cases_share_one_role(self):
        events = [dict(case=k,stage='first',sent=1,received=2,owner='same') for k in ('Q1','Q2')]
        score = endpoint(['Q1','Q2'],events,100)
        self.assertEqual((score['owner_cases'],score['max_no_desk_cap'],score['possible_max']),(2,2,1))

    def test_capacity_and_priority(self):
        a,skip = simulate(*self.routes,'D',0,5,'ascending')
        b,_ = simulate(*self.routes,'D',0,5,'descending')
        c,_ = simulate(*self.routes,'D',0,10,'ascending')
        self.assertEqual(skip,['Q3'])
        self.assertEqual(sum(e['stage']=='backup' for e in a),5)
        self.assertEqual([endpoint(self.routes[1],z,480)['owner_cases'] for z in (a,b,c)],[6,7,7])
        self.assertEqual([endpoint(self.routes[1],z,480)['possible_max'] for z in (a,b,c)],[4,4,4])
        self.assertTrue(all(x['sent']<=y['start'] for x,y in zip(a,a[1:])))

    def test_independent_minute_enumeration(self):
        self.assertEqual(referrals_check(),(80,160,640))

    def test_new_directory_bytes(self):
        with TemporaryDirectory(dir=ROOT) as tmp, contextlib.redirect_stdout(io.StringIO()):
            out = Path(tmp)/'results'
            run(out)
            expected = ROOT/'results'
            self.assertEqual(sorted(i.name for i in out.iterdir()),sorted(i.name for i in expected.iterdir()))
            for item in out.iterdir():
                self.assertEqual(item.read_bytes(),(expected/item.name).read_bytes())
