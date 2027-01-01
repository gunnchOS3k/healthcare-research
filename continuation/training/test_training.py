import csv
import tempfile
import unittest
from pathlib import Path
import run as m


def output(name):
    with (m.ROOT/'results'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class Training(unittest.TestCase):
    def test_map(self):
        roles={r['setting']:r for r in output('HE-01')}
        self.assertEqual(roles['desk Export']['incomplete_tasks'],'1')
        self.assertEqual(roles['union baseline']['missing_drills'],'3')
        self.assertEqual(roles['union baseline']['exam_only'],'2')
        # Assurance+Export costs 18. Correction+Export costs 20.
        choice=output('minutes')[2]
        self.assertEqual((choice['minutes'],choice['tied_plans']),('18','2'))

    def test_lesson(self):
        self.assertEqual(m.count_cards([('A','p','attended'),('A','p','canceled'),('B','p','attended')]),
                         ([2,2,1,1],1))
        with self.assertRaises(ValueError):
            m.count_cards([('A','p','')])
        rows={r['setting']:r for r in output('HE-02')}
        self.assertEqual(rows['Rows repeat 1 wrong 0 missing 1 conflict 0']['hidden_errors'],'1')
        self.assertEqual(rows['People repeat 0 wrong 0 missing 0 conflict 0']['count_error'],'-1')

    def test_desk(self):
        tickets=m.load('HE-03','queue')
        intro,_,rights,both=m.load('HE-03','practice')
        self.assertEqual(m.route(tickets,intro,2,0,0,0)[0],[3,5,9,3,0,2,1])
        self.assertEqual(m.route(tickets,rights,2,1,0,1)[0],[2,5,9,2,0,3,0])
        self.assertEqual(m.route(tickets,both,1,1,1,1)[0],[2,4,10,1,1,2,0])
        self.assertTrue(all(t[-1]!='course' for t in m.route(tickets,both,2,2,0,0)[1] if t[2]=='permission'))
        with self.assertRaises(ValueError):
            m.route(tickets,intro,1,-1,0,0)

    def test_scoring(self):
        rows={r['setting']:r for r in output('HE-04')}
        self.assertEqual(rows['linked 0 style 4 threshold 4 gate 0']['unsupported_passes'],'4')
        self.assertEqual(rows['linked 0 style 0 threshold 5 gate 1']['missed_supported'],'3')
        for k,r in rows.items():
            if k.endswith('gate 1'):
                self.assertEqual(r['unsupported_passes'],'0')
        detail={r['code']:r['supported'] for r in output('scores') if r['setting']=='linked 1 style 0 threshold 4 gate 0'}
        self.assertEqual({k for k,v in detail.items() if v=='1'},set('ADG'))

    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            m.run(out)
            for file in (m.ROOT/'results').iterdir():
                self.assertEqual(file.read_bytes(),(out/file.name).read_bytes())
            for name,n in zip(['HE-01','HE-02','HE-03','HE-04'],[24,64,256,36]):
                rows=output(name)
                self.assertEqual(len(rows),n)
                self.assertEqual(len({r['setting'] for r in rows}),n)
