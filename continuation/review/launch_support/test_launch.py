from zipfile import ZipFile
import io
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest

from controls import HERE,TEAMS,inputs,replay
from independent import output,score_check,staffing_check,phase_check,deadline_bound
from remediation import requirements,allocate
from staffing import day
from phased import simulate
from run import build


def subset(key,row,n):
    return [r for r in output(key) if list(r.values())[:n]==list(row.values())[:n]]


class Launch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h,cls.w,cls.d=inputs()

    def test_controls(self):
        rows=replay(self.h,self.w,self.d)
        self.assertEqual((sum(r['rows'] for r in rows),sum(r['lab_rows'] for r in rows)),(800,174))

    def test_hs_bounds(self):
        self.assertEqual(score_check(self.h),3960)
        for a in (0,5,6):
            for b in (0,1,2,3):
                for c in (0,2):
                    for n in (1,2):
                        work=(a,b,c)
                        self.assertEqual(allocate(work,n,None)[:2],deadline_bound(work,n))

    def test_hs_trace(self):
        for path in output('remediation'):
            cards=subset('scorecard',path,6)
            trace=subset('timeline',path,6)
            self.assertEqual(len(cards),3)
            self.assertEqual(len(trace),len({(r['week'],r['crew']) for r in trace}))
            self.assertEqual(len(trace),len({(r['week'],r['team']) for r in trace}))
            self.assertEqual(int(path['team_weeks']),sum(int(c['week_ready']) for c in cards))
            self.assertEqual(int(path['weeks_to_all']),max(int(c['week_ready']) for c in cards))
            for card in cards:
                t=card['team']
                tasks=[r for r in trace if r['team']==t]
                self.assertEqual(int(card['packets']),len(tasks))
                self.assertEqual(path[t+'_week'],tasks[-1]['week'] if tasks else '0')
                a,b=int(card['training_needed']),int(card['quality_needed'])
                for job in tasks:
                    self.assertIn(int(job['crew']),range(1,int(path['crews'])+1))
                    if a:
                        self.assertEqual(job['focus'],'training')
                        a-=int(job['items'])
                    else:
                        self.assertEqual(job['focus'],'quality')
                        b-=int(job['items'])
                    self.assertEqual((a,b,int(a+b==0)),tuple(int(job[k]) for k in ('training_left','quality_left','clears')))
                self.assertEqual((a,b),(0,0))

    def test_hw_sets(self):
        self.assertEqual(staffing_check(self.w),28)
        chosen=[r for r in output('coverage') if r['night_relief']=='1' and r['course_seats']=='1']
        self.assertEqual([r['guaranteed'] for r in chosen],['1','3'])

    def test_hw_trace(self):
        for path in output('coverage'):
            roster=subset('roster',path,3)
            checks=subset('checkpoints',path,3)
            self.assertEqual((len(roster),len(checks)),(9,11))
            self.assertEqual(sum(int(r['course']) for r in roster),int(path['seats_used']))
            self.assertLessEqual(int(path['seats_used']),int(path['course_seats']))
            fixed=path['dispatch']=='fixed'
            posts={' '.join((r['team'],r['shift'])):int(r['planned']) for r in roster}
            committed=path['sites'] if path['sites']!='none' else ''
            for r in checks:
                post=r['reserve_at']
                if not int(path['night_relief']):
                    self.assertFalse(post.endswith('night'))
                if r['loss']=='reserve':
                    self.assertEqual(post,'unavailable')
                elif fixed:
                    self.assertEqual(post,path['reserve_post'])
                holes={k for k,n in posts.items() if max(0,n-(k==r['loss']))+(k==post)==0}
                self.assertEqual(holes,set() if r['remaining']=='none' else set(r['remaining'].split(' | ')))
                self.assertTrue(all(k[0] not in committed for k in holes))
                self.assertEqual(int(r['uncovered']),len(holes))
                self.assertEqual(r['all_committed_covered'],'1')

    def test_dh_capacity(self):
        self.assertEqual(phase_check(self.d),48)
        self.assertEqual([simulate(self.d,'A',2,70,rule)[0]['manual_tasks']
                          for rule in ('volume','new_first')],[180,230])

    def test_dh_trace(self):
        for path in output('rollout'):
            phases=subset('phases',path,4)
            barriers=subset('barriers',path,4)
            self.assertEqual((len(phases),len(barriers)),(5,15))
            q=[]
            for wave in phases:
                week=wave['wave']
                sites=[s for s in barriers if s['wave']==week]
                self.assertEqual(int(wave['opening']),len(q))
                self.assertEqual(sum(int(s['offline_arrivals']) for s in sites),int(wave['arrivals']))
                for s in sites:
                    self.assertEqual(s['barrier']=='clear',s['active']=='1')
                    self.assertEqual('support' in s['barrier'],int(s['support'])<2)
                    self.assertEqual('connectivity' in s['barrier'],int(s['success'])<95)
                q.extend([week]*int(wave['arrivals']))
                used=min(int(path['manual_capacity']),len(q))
                q=q[used:]
                self.assertEqual(int(wave['processed']),used)
                self.assertEqual(int(wave['backlog']),len(q))
                self.assertEqual(wave['oldest_open_wave'],q[0] if q else '0')
            self.assertEqual(int(path['terminal']),len(q))

    def test_invalid(self):
        self.assertRaises(ValueError,requirements,self.h,(6,0,0),95,95,25)
        self.assertRaises(ValueError,allocate,(0,1,2),0,None)
        self.assertRaises(ValueError,day,(1,)*9,'ABC',12,'on_call',tuple(range(9)))
        self.assertRaises(ValueError,simulate,self.d,'B',5,50,'volume')
        d={**self.d,'A':{**self.d['A'],'total':0}}
        self.assertRaises(ValueError,simulate,d,'A',2,50,'volume')

    def test_packet(self):
        with ZipFile(HERE/'results'/'practice.zip') as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()),15)
            self.assertEqual({n for n in z.namelist() if not n.startswith('blank/')},
                             {'teams.csv','roster.csv','network.csv','design.md','lesson.md'})
            for name in z.namelist():
                if name.startswith('blank/'):
                    self.assertEqual(len(z.read(name).splitlines()),1)

    def test_rebuild(self):
        def snapshot(folder):
            return {f.name:f.read_bytes() for f in folder.iterdir() if f.is_file() and not f.name.startswith('.')}
        with tempfile.TemporaryDirectory(dir=HERE) as temp,redirect_stdout(io.StringIO()):
            build(Path(temp))
            self.assertEqual(snapshot(Path(temp)),snapshot(HERE/'results'))
