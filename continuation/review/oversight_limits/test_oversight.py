from contextlib import redirect_stdout
from copy import deepcopy
import io
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from controls import BASE,HERE,load,replay,decision,read
from independent import (rows,audit_scores,audit_routes,audit_ledger,DEFECTS,FIRST,
                         SEQUENCES,ACCEPTED,CORRECTED)
from evidence import audit,replay_row
from review import plan
from run import build


class Oversight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b,cls.s,cls.c,cls.h,cls.l=load()

    def test_controls(self):
        counts=replay(self.b,self.s,self.c,self.h,self.l)
        self.assertEqual([sum(r[k] for r in counts) for k in ('summary','trace','lab')],[26,276,26])

    def test_exchanges(self):
        self.assertEqual(audit_scores(self.b,self.s),8989)
        records=rows('scored_tasks')
        self.assertEqual(sum(int(r['correct_fields']) for r in records),38)
        self.assertEqual([r['brief'] for r in records if int(r['masked'])],['D01','D08'])
        self.assertEqual(sum(int(r['wrong_action']) for r in records),4)
        self.assertEqual(sum(int(r['faulty']) for r in records),8)
        self.assertEqual(decision({'scheduled':95,'late':19}),'review')
        self.assertEqual(decision({'scheduled':95,'late':18}),'monitor')

    def test_review_costs(self):
        self.assertEqual(audit_routes(self.c),96)
        for r in rows('routing'):
            self.assertEqual(int(r['spent']),4*int(r['reads'])+int(r['check_cost'])*int(r['source_checks']))
            self.assertLessEqual(int(r['spent']),int(r['minutes']))

    def test_trace(self):
        traces=rows('tabletop')
        for r in rows('routing'):
            detail=[t for t in traces if list(t.values())[:4]==list(r.values())[:4]]
            self.assertEqual(len(detail),12)
            line=SEQUENCES[r['order']].split()
            spent=0
            for t in sorted(detail,key=lambda v:int(v['position'])):
                i=t['brief']
                if i in FIRST:
                    self.assertEqual((t['held'],t['second'],t['position']),('1','unread','0'))
                else:
                    index=line.index(i)
                    self.assertEqual(int(t['position']),index+1)
                    if index<int(r['reads']):
                        self.assertGreaterEqual(int(r['minutes'])-spent,4+int(r['check_cost']))
                        spent+=4+int(r['check_cost'])*int(t['source_checked'])
                        self.assertEqual(int(t['minutes_after']),spent)
                        self.assertEqual(t['second'],self.c[i][r['role']])
                    else:
                        self.assertEqual(t['second'],'unread')
                self.assertEqual(int(t['miss']),int(i in DEFECTS and t['held']=='0'))
            self.assertEqual(int(r['spent']),spent)

    def test_no_hidden_lookahead(self):
        # Change an unread card and a hidden source label, keeping priority unchanged.
        old,detail=plan(self.b,self.s,self.c,'specialist','visible',28,4)
        altered=deepcopy(self.c)
        altered['D03']['specialist']='pass'
        labels=deepcopy(self.s)
        labels['D09']['scope']='complete'
        new,other=plan(self.b,labels,altered,'specialist','visible',28,4)
        self.assertEqual(new['all_missed'],old['all_missed']-1)
        for field in ('position','first','second','source_checked','minutes_after','held'):
            self.assertEqual([r[field] for r in detail],[r[field] for r in other])

    def test_ledger_and_recovery(self):
        self.assertEqual(audit_ledger(self.l),(14,90))
        for row in rows('data_use'):
            i=row['brief']
            expect=i in (ACCEPTED|CORRECTED) and row['period']!=row['history_gap']
            self.assertEqual(int(row['documented']),int(expect))
            self.assertEqual(int(row['unverified_correction']),int(expect and i in CORRECTED))
            if not expect:
                self.assertEqual(row['hypothetical_remaining'],'not evaluated')
            if row['period']==row['history_gap']:
                self.assertEqual((row['snapshot_check'],row['build_check']),('history absent','history absent'))

    def test_no_rewriting(self):
        prior=deepcopy((self.b,self.s,self.h,self.l))
        for mode,remaining in [('reason_only',('rule',)),('plus_rule',())]:
            for i in CORRECTED:
                self.assertEqual(replay_row(self.b[i],self.s[i],self.l[i],mode),remaining)
        self.assertEqual((self.b,self.s,self.h,self.l),prior)
        self.assertEqual(len(read(HERE/'results'/'decision_record.csv')),0)

    def test_invalid(self):
        for a,b in [(0,0),(5,6),(8,-1)]:
            self.assertRaises(ValueError,decision,{'scheduled':a,'late':b})
        self.assertRaises(ValueError,plan,self.b,self.s,self.c,'specialist','visible',-1,4)
        self.assertRaises(ValueError,audit,self.b,self.s,self.h,self.l,'M07','reason_only')
        other={**self.l['D01'],'period':'M06'}
        self.assertRaises(ValueError,replay_row,self.b['D01'],self.s['D01'],other,'reason_only')

    def test_teaching_files(self):
        with ZipFile(HERE/'results'/'practice.zip') as z:
            files={p.relative_to(BASE).as_posix():p.read_bytes() for p in BASE.glob('*/inputs/*.csv')}
            self.assertEqual(len(files),8)
            self.assertEqual({n:z.read(n) for n in z.namelist()},files)
        html=(HERE/'results'/'cases.html').read_text()
        self.assertEqual(html.count('<article '),12)
        self.assertEqual(html.count('<details>'),60)
        self.assertNotIn('<script',html)
        self.assertNotIn('https://',html)
        for i in self.b:
            self.assertIn('id="'+i+'"',html)

    def test_byte_rebuild(self):
        def collect(path):
            return {f.name:f.read_bytes() for f in path.iterdir() if f.is_file() and not f.name.startswith('.')}
        with tempfile.TemporaryDirectory(dir=HERE) as d,redirect_stdout(io.StringIO()):
            build(Path(d))
            self.assertEqual(collect(Path(d)),collect(HERE/'results'))
