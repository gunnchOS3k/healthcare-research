import copy
from contextlib import redirect_stdout
from pathlib import Path
from zipfile import ZipFile
import tempfile
import io
import unittest

from prior import load,PREV,FILES,HERE,replay,rows
from independent import output,tick_check,support_check,family_check,keyed
from families import assignments
from handoff import simulate
from files import study
from run import build


class Coordination(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t,cls.p,cls.w,cls.g,cls.f=load()

    def test_controls(self):
        log=replay(self.t,self.p,self.w,self.g,self.f)
        self.assertEqual([sum(r[k] for r in log) for k in ('summary','trace','lab')],[35,266,35])

    def test_timing(self):
        self.assertEqual(tick_check(self.t),48)
        for r in output('handoff'):
            details=[d for d in output('transition_map') if list(d.values())[:4]==list(r.values())[:4]]
            self.assertEqual(len(details),10)
            gaps=[x for x in details if x['state']!='on time']
            self.assertEqual(len(gaps),int(r['deadline_gaps']))
            self.assertEqual(len({x['case'] for x in gaps}),int(r['affected_cases']))
            self.assertEqual(int(r['requests']),int(r['starts'])+int(r['suppressed'])+1)
            self.assertEqual(int(r['desk_minutes']),sum(int(x['service_minutes']) for x in details))
            busy=set()
            for item in details:
                if item['started']:
                    slot={(item['desk'],item['worker'],t) for t in range(int(item['started']),int(item['reply']))}
                    self.assertTrue(busy.isdisjoint(slot))
                    busy |= slot
                self.assertNotIn('+',item['owner'])
            if int(r['workers_per_desk'])==4:
                self.assertEqual(int(r['deadline_gaps']),2)

    def test_embedded_controls(self):
        for delay in (30,60):
            old=[r for r in rows(PREV/'results/SP-03-trace.csv')
                 if r['setting']==f'backup {delay} extra 0']
            for gap in (0,15,30):
                for policy in ('fifo','feasible_due'):
                    trace=simulate(self.t,delay,gap,4,policy)[1]
                    for a,b in zip(old,trace):
                        self.assertEqual(a['owner'],b['owner'])
                        self.assertEqual(a['state'],b['state'])
                        self.assertEqual(int(a['dual_reply']),b['needs_reconciliation'])
                        for x,y in [('backup_min','requested'),('accepted_min','accepted')]:
                            self.assertEqual(a[x],str(b[y]-b['sent']) if b[y]!='' else '')

    def test_family_optimization(self):
        self.assertEqual(family_check(self.p,self.w),72)
        r=output('scheduling')
        self.assertEqual(sum(a['retained']!=b['retained'] for a,b in zip(r[::2],r[1::2])),1)

    def test_family_constraints(self):
        for key,seq in keyed(output('appointments'),5).items():
            self.assertEqual(len(seq),8)
            self.assertLessEqual(sum(x['status']=='moved' for x in seq),int(key[3]))
            for name in ('early','middle','late'):
                self.assertLessEqual(sum(x['final']==name for x in seq),3)
            for x in seq:
                if x['final']=='unplaced':
                    continue
                self.assertNotEqual(x['original'],'unplaced')
                self.assertLessEqual(int(x['return_at']),int(x['home_by']))
                self.assertIn(x['final'],x['feasible'].split())

    def test_gate_support(self):
        self.assertEqual(support_check(),(24,128))
        self.assertFalse(any(int(x['survives_all']) for x in output('evidence')))
        for row in output('appraisal'):
            if row['target']=='v2' and row['gate']=='G3':
                self.assertEqual(row['intact'],'none')

    def test_invalid(self):
        self.assertRaises(ValueError,simulate,self.t,30,0,0,'fifo')
        bad=copy.deepcopy(self.t)
        bad[2]['backup_owner']=''
        self.assertRaises(ValueError,simulate,bad,30,0,1,'fifo')
        self.assertRaises(ValueError,assignments,self.p,self.w,45,0)
        bad=copy.deepcopy(self.f)
        bad[-1]['gate']='unknown'
        self.assertRaises(ValueError,study,self.g,bad)

    def test_archive(self):
        with ZipFile(HERE/'results'/'practice.zip') as z:
            self.assertEqual({n:z.read(n) for n in z.namelist()},
                             {k+'/'+v+'.csv':(PREV/k/'inputs'/(v+'.csv')).read_bytes() for k,v,_ in FILES})

    def test_rebuild(self):
        def snapshot(folder):
            return {f.name:f.read_bytes() for f in folder.iterdir() if not f.name.startswith('.')}
        with tempfile.TemporaryDirectory(dir=HERE) as d,redirect_stdout(io.StringIO()):
            build(Path(d))
            self.assertEqual(snapshot(Path(d)),snapshot(HERE/'results'))
