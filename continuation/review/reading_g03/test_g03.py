"""Independent calendar replay and evidence checks. Python standard library only."""
import csv
import importlib.util
from decimal import Decimal as D
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('g03_local',HERE/'shift.py')
run=importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def table(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def calendar(template, role):
    rn,p,q,a,b=map(int,template.split('-'))
    stop=60*((a if role=='RN' else b)-1)
    return [[(0,stop),(stop+30,720)]]+[
        [(60*(start-1),60*(start-1)+240)] for start in ([rn] if role=='RN' else [p,q])]


def reserve(jobs,windows,skip):
    """Record starts and finishes in minutes. Jobs are immutable (arrival,duration) pairs."""
    free=[0]*len(windows)
    pending=list(range(len(jobs)))
    ends={}
    blocked=passes=0
    for time in range(720):
        if not pending or jobs[pending[0]][0]>time:
            continue
        places=sorted((end,w) for w,bands in enumerate(windows) if free[w]<=time
                      for begin,end in bands if begin<=time<end)
        while places and pending and jobs[pending[0]][0]<=time:
            pick=None
            for i in pending if skip else pending[:1]:
                if jobs[i][0]>time:
                    break
                finish=time+jobs[i][1]
                slot=next(((end,w) for end,w in places if end>=finish),None)
                if slot:
                    pick=i
                    break
            if pick is None:
                blocked+=len(places)
                break
            passes+=int(pick!=pending[0])
            places.remove(slot)
            free[slot[1]]=finish
            ends[pick]=finish
            pending.remove(pick)
    hour_counts=sum(1 for h in range(60,721,60) for i,(start,_) in enumerate(jobs)
                    if start<h and ends.get(i,721)>h)
    remaining=[jobs[i][1] for i in pending]
    return remaining,dict(deferred=hour_counts,closing=len(remaining),closing_min=sum(remaining),
        completed=len(ends),worked_min=sum(jobs[i][1] for i in ends),
        waiting_idle_min=blocked,bypasses=passes)


class G03(unittest.TestCase):
    def test_minute_calendar(self):
        arrivals=table(HERE.parents[2]/'projects'/'HW-02'/'arrivals.csv')
        counts={(r['department'],role,int(r['day']),int(r['hour'])):int(r[role])
                for role in ('RN','PCT') for r in arrivals}
        rows=table(HERE/'results/daily.csv')
        checked=0
        for _,block in groupby(rows,key=lambda r:tuple(r[k] for k in
                       ('period','wave','service','method','template','department','role'))):
            leftover=[]
            for r in block:
                if r['method']=='split':
                    continue
                role=r['role']
                windows=calendar(r['template'],role)
                total=sum(b-a for periods in windows for a,b in periods)
                observed=dict(entering=len(leftover),carry_min=sum(leftover),paid_min=total+30,break_min=30,
                              pay_usd=(total+30)*(40 if role=='RN' else 20)//60)
                fresh=[]
                for h in range(1,13):
                    n=counts[r['department'],role,int(r['day']),h]+(2 if r['wave']=='late' and h>10 else 0)
                    for _ in range(n):
                        fresh.append(((h-1)*60,(10,15,20)[len(fresh)%3] if r['service']=='cycle' else 15))
                observed.update(arrivals=len(fresh),new_min=sum(d for _,d in fresh))
                leftover,out=reserve([(0,n) for n in leftover]+fresh,windows,r['method']=='fit')
                observed.update(out,idle_min=total-out['worked_min'])
                self.assertEqual(observed,{key:int(r[key]) for key in observed})
                checked+=1
        self.assertEqual(checked,1344)

    def test_finish_boundary_and_bypass(self):
        # A 15 minute interval. The 20 minute head task cannot start, the 15 minute one can.
        jobs=[(705,20),(705,15)]
        self.assertEqual(reserve(jobs,[[(705,720)]],False),([20,15],dict(deferred=2,closing=2,
            closing_min=35,completed=0,worked_min=0,waiting_idle_min=15,bypasses=0)))
        self.assertEqual(reserve(jobs,[[(705,720)]],True),([20],dict(deferred=1,closing=1,
            closing_min=20,completed=1,worked_min=15,waiting_idle_min=0,bypasses=1)))
        for method in ['whole','fit']:
            q=[4,3]
            r=run.day(q,[[0]]*141+[[3],[2],[1]],[0]*12,'RN','fixed',method)
            self.assertEqual((q,r['waiting_idle_min'],r['bypasses']),
                             ([4,3],15,0) if method=='whole' else ([4],0,1))

    def test_same_length_and_controls(self):
        for name,n in [('daily',672),('groups',96),('totals',24)]:
            previous=table(HERE.parent/'relief_roster'/'results'/(name+'.csv'))
            data=table(HERE/'results'/(name+'.csv'))
            fields=tuple(previous[0])
            old={tuple(r[k] for k in fields) for r in previous}
            self.assertEqual(len(old),n)
            self.assertEqual(old,{tuple(r[k] for k in fields) for r in data if r['method']=='split'})
            fixed=[r for r in data if r['service']=='fixed']
            self.assertEqual(len(fixed),n*3//2)
            self.assertEqual(len({tuple(r[k] for k in r if k!='method') for r in fixed}),n//2)

    def test_rollups(self):
        totals=table(HERE/'results/totals.csv')
        days=table(HERE/'results/daily.csv')
        groups=table(HERE/'results/groups.csv')
        def match(r,t):
            return all(r[k]==t[k] for k in ('method','service','period','wave','template'))
        for t in totals:
            sub=[g for g in groups if match(g,t)]
            self.assertEqual(len(sub),4)
            for g in sub:
                entries=[d for d in days if match(d,g) and d['role']==g['role'] and d['department']==g['department']]
                self.assertEqual(len(entries),7)
                for k in run.TOTALS:
                    sample=entries[-1:] if k.startswith('closing') else entries
                    self.assertEqual(sum(int(d[k]) for d in sample),int(g[k]))
            for k in run.TOTALS:
                self.assertEqual(sum(int(g[k]) for g in sub),int(t[k]))
            for ins,out,left in [('arrivals','completed','closing'),('new_min','worked_min','closing_min')]:
                self.assertEqual(int(t[ins]),int(t[out])+int(t[left]))
            self.assertEqual(int(t['paid_min']),sum(int(t[k]) for k in ('break_min','worked_min','idle_min')))

    def test_contrasts(self):
        data=table(HERE/'results/comparison.csv')
        self.assertEqual(len(data),24)
        expected=dict(split=(-48,-1,20,-118,70),whole=(-169,3,-40,-268,99),fit=(-92,0,0,-187,95))
        for r in data:
            for k in ('deferred','completed','closing_min','waiting_idle_min','bypasses'):
                self.assertEqual(int(r[k+'_change']),int(r[k+'_5'])-int(r[k+'_6']))
            self.assertEqual(int(r['deferred_change']),int(r['west_rn_change'])+int(r['east_rn_change']))
            if (r['period'],r['wave'],r['service'])==('second','late','cycle'):
                self.assertEqual(tuple(int(r[k+'_change']) for k in
                                ('deferred','completed','closing_min','west_rn','east_rn')),expected.pop(r['method']))
        self.assertFalse(expected)

    def test_denominators(self):
        data=table(HERE/'results/external.csv')
        self.assertEqual(len(data),6)
        for row in data:
            a,b,target=('7.02','8.82','20.4') if row['measure']=='queue_2' else ('67.21','32.56','51.55')
            ratios=[]
            for left in range(-5,6):
                for right in range(-5,6):
                    x,y=D(a)+D(left)/1000,D(b)+D(right)/1000
                    scale=dict(measured=x,predicted=y,larger=max(x,y))[row['reference']]
                    z=100*abs(x-y)/scale
                    ratios.append(z)
                    if left==right==0:
                        self.assertEqual(f'{z:.5f}',row['calculated_pct'])
                        self.assertEqual(z.quantize(D(target))==D(target),bool(int(row['compatible'])))
            self.assertEqual((f'{min(ratios):.5f}',f'{max(ratios):.5f}'),(row['min_pct'],row['max_pct']))

    def test_replay(self):
        with TemporaryDirectory(dir=HERE) as path:
            rebuilt=Path(path)
            run.build(rebuilt)
            files=lambda d:{p.name:p.read_bytes() for p in d.glob('*.csv')}
            self.assertEqual(files(rebuilt),files(HERE/'results'))


if __name__=='__main__':
    unittest.main()
