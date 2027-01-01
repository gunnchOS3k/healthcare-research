from contextlib import redirect_stdout
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import io
import unittest

from prior import load,replay,HERE,FILES,PREV
from independent import output,group,check_appeals,check_claims,check_sharing
from claims import prompts
import appeals
from propagation import choices,evaluate
from run import build


class Choices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.copy,cls.notices,cls.h,cls.j=load()

    def test_controls(self):
        rows=replay(self.copy,self.notices,self.h,self.j)
        self.assertEqual([sum(r[k] for r in rows) for k in ('summary','trace','lab')],[27,240,27])

    def test_checklist(self):
        self.assertEqual(check_claims(self.copy),(80,1760))
        self.assertEqual(prompts(self.copy[0]),['count'])
        self.assertEqual(prompts(self.copy[1]),['count','accuracy'])
        self.assertEqual(prompts(self.copy[2]),['count','accuracy','audience'])
        for row in output('claims'):
            self.assertEqual(int(row['questions']),22)
            if row['match']=='row':
                self.assertEqual(int(row['concealed']),0)

    def test_channels(self):
        self.assertEqual(check_appeals(),60)
        for key,log in group('appeal_log',4).items():
            self.assertLessEqual(sum(r['receipt']=='web' for r in log),int(key[0]))
            self.assertLessEqual(sum(r['receipt']=='phone' for r in log),int(key[1]))
            self.assertLessEqual(sum(bool(r['review_order']) for r in log),int(key[2]))
            for r in log:
                if r['review_order']:
                    self.assertEqual(int(r['missing_reason']),0)
                    self.assertIn(r['receipt'],('web','phone'))

    def test_no_reason_leak(self):
        revised=deepcopy(self.notices)
        for row in revised:
            row['recorded']='time'
        old,new=[appeals.study(data)['appeal_log'] for data in (self.notices,revised)]
        self.assertEqual([r['receipt'] for r in old],[r['receipt'] for r in new])
        self.assertNotEqual([r['status'] for r in old],[r['status'] for r in new])

    def test_jobs(self):
        self.assertEqual(check_sharing(self.h,self.j),(180,204))
        jobs=group('jobs',3)
        for r in output('sharing'):
            path=jobs[tuple(list(r.values())[:3])]
            for k in ('send','use','wrong_send','wrong_use','renewed_send','renewed_use','blocked_continuous'):
                self.assertEqual(sum(int(x[k]) for x in path),int(r[k]))
            self.assertTrue(all(int(x['use'])<=int(x['send']) for x in path))
            self.assertTrue(all(x['send']=='0' for x in path if x['person'] in ('B','D','E')))
        self.assertEqual([r['use'] for r in jobs['0','0','current'] if r['job']=='7'],['1'])
        self.assertEqual([r['send'] for r in jobs['0','0','continuous'] if r['job']=='7'],['0'])

    def test_boundaries(self):
        timeline=choices(self.h)
        self.assertEqual(evaluate(self.j[1],timeline['A'],0,0,'current')['send'],0)
        self.assertEqual(evaluate(self.j[2],timeline['A'],0,0,'current')['use'],0)
        self.assertEqual(evaluate(self.j[4],timeline['C'],5,0,'current')['renewed_use'],1)
        for r in output('copies'):
            if r['ack_at']:
                self.assertEqual(int(r['ack_at']),int(r['followup_at'])+int(r['ack_lag']))
                self.assertEqual(int(r['pending_at_30']),int(int(r['ack_at'])>30))

    def test_invalid(self):
        self.assertRaises(ValueError,choices,self.h+[self.h[0]])
        self.assertRaises(ValueError,evaluate,dict(queued=6,sent=5,used=8),[],0,0,'current')
        self.assertRaises(ValueError,prompts,dict(wording='Counts movements',audience='unknown'))
        self.assertRaises(ValueError,appeals.allocate,[],{},set(),-1,0,'protect')

    def test_archive_and_page(self):
        with ZipFile(HERE/'results/practice.zip') as z:
            self.assertEqual({n:z.read(n) for n in z.namelist()},
                             {k+'/'+v+'.csv':(PREV/k/'inputs'/(v+'.csv')).read_bytes() for k,v in FILES})
        html=(HERE/'results/choice.html').read_text()
        for forbidden in ('<input','<form','https://','http://','fetch(','localStorage','sessionStorage'):
            self.assertNotIn(forbidden,html)
        self.assertEqual(html.count('aria-pressed="false"'),2)

    def test_rebuild(self):
        def files(d):
            return {p.name:p.read_bytes() for p in d.iterdir() if not p.name.startswith('.')}
        with TemporaryDirectory(dir=HERE) as folder,redirect_stdout(io.StringIO()):
            build(Path(folder))
            self.assertEqual(files(Path(folder)),files(HERE/'results'))
