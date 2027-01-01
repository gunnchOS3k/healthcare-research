"""Independent capacity checks. No imports from either scheduling model."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import csv
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parent


def rows(name):
    with (ROOT/'results'/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def witness(name,**kwargs):
    return next(r for r in rows(name) if all(r[k]==str(v) for k,v in kwargs.items()))


def capacity(starts,local,horizon,span):
    # Materialize every active role interval, including permanent assignments.
    use=[0]*(horizon+span+1)
    for i,date in starts.items():
        for t in range(date,date+span):
            use[t]+=1
        if i not in local:
            for t in range(date,len(use)):
                use[t]+=1
    return use


def brute(release,order,slots,span,local,upper):
    # An admissible witness determines an upper bound. Search all dates through it.
    allowed=[i for i in order if slots>=2 or i in local]
    possible=[]
    for dates in product(*(range(release[i],upper+1) for i in allowed)):
        starts=dict(zip(allowed,dates))
        if max(capacity(starts,local,upper,span))<=slots:
            possible.append((max(dates),sum(dates),dates))
    return dict(zip(allowed,min(possible)[2]))


class Night(unittest.TestCase):
    def test_reports_and_anchors(self):
        self.assertEqual(sum(int(r['matched_rows']) for r in rows('controls')),800+174+492)
        ratios=rows('external')
        self.assertEqual(sum(int(r['count']) for r in ratios[:3]),111)
        self.assertAlmostEqual(float(ratios[3]['pct']),100/7,places=4)
        self.assertEqual(float(ratios[4]['pct']),18.75)
        self.assertEqual((ratios[-1]['count'],ratios[-1]['denominator']),('43','52'))
        p=rows('mapping')
        self.assertEqual({tuple(int(x[k+'_confirmed']) for k in 'ABC') for x in p},
                         set(product(range(6),range(11),range(5))))
        self.assertEqual(len(p),330)
        self.assertTrue(all(int(x['eligibility_gain']) in (1,2) for x in p))
        for r in p:
            # A and C each have fixed quality deficits. B needs training only.
            a,b,c=(int(r[i+'_confirmed']) for i in 'ABC')
            work=(5+int(a!=5),3-b//5,2)
            self.assertEqual(r['rank'],'BCA')
            self.assertEqual([int(r['score_'+k]) for k in 'ABC'],
                             [work[0]+min(work[1],work[2]),work[1],work[2]])
            # Necessary/sufficient preemptive two-crew capacity by sorted deadlines.
            # For 3 jobs, enumerate which weeks each can use, via maximal use of
            # any subset: capacity per week=min(two, eligible jobs in that subset).
            def feasible(finish):
                for mask in (3,5,6,7):
                    subset=[i for i in range(3) if mask&(1<<i)]
                    goal=sum(work[i] for i in subset)
                    cap=sum(min(2,sum(finish[i]>=t for i in subset)) for t in range(1,max(finish)+1))
                    if cap<goal:
                        return False
                return True
            end=tuple(int(r['minimum_'+k]) for k in 'ABC')
            self.assertTrue(all(t>=n for t,n in zip(end,work)))
            self.assertTrue(feasible(end))
            marker=(sum(end),max(end))
            for z in product(*(range(n,sum(end)-sum(work)+n+1) for n in work)):
                if (sum(z),max(z))<marker:
                    self.assertFalse(feasible(z))

    def test_every_schedule_and_exact_optima(self):
        keys={x['group']:x for x in rows('mapping')}
        self.assertEqual(len(keys),6)
        tests=rows('comparisons')
        self.assertEqual(len(tests),576)
        for r in tests:
            release=keys[r['group']]
            slots=int(r['pool'])
            span=int(r['startup_weeks'])
            local=r['local_nights']
            for p in ('score','minimum'):
                dates={k:int(r[p+'_'+k]) for k in 'ABC' if r[p+'_'+k]!=''}
                ready={k:int(release[p+'_'+k]) for k in 'ABC'}
                self.assertEqual(set(dates),set(local if slots==1 else 'ABC'))
                self.assertTrue(all(t>=ready[k] for k,t in dates.items()))
                limit=max(dates.values())
                self.assertLessEqual(max(capacity(dates,local,limit,span)),slots)
                if slots==1:
                    self.assertEqual(r[p+'_last'],'')
                    self.assertEqual(r['last_gain'],'')
                else:
                    self.assertEqual(limit,int(r[p+'_last']))
                    self.assertEqual(sum(dates.values()),int(r[p+'_wait']))
                if r['dispatch']=='earliest':
                    self.assertEqual(dates,brute(ready,r['rank'],slots,span,local,limit))
                else:
                    active={}
                    for week in range(limit+1):
                        for i in r['rank']:
                            if ready[i]<=week and i not in active:
                                proposed={**active,i:week}
                                if max(capacity(proposed,local,limit,span))<=slots:
                                    active=proposed
                    self.assertEqual(active,dates)

    def test_inventory_reversal_and_steady_cover(self):
        def main(**kv):
            return witness('summary',startup_weeks=3,dispatch='rank',**kv)
        self.assertEqual(main(local_nights='AB',pool=2)['same_last'],'330')
        self.assertEqual(main(local_nights='AB',pool=3)['minimum_faster'],'330')
        rev=main(local_nights='BC',pool=2)
        self.assertEqual((rev['minimum_faster'],rev['same_last'],rev['minimum_slower']),('150','155','25'))
        x=witness('comparisons',group=4,local_nights='BC',pool=2,startup_weeks=3,dispatch='rank')
        self.assertEqual([x['score_'+i] for i in 'ABC'],['7','3','2'])
        self.assertEqual([x['minimum_'+i] for i in 'ABC'],['8','5','2'])
        by_setting=defaultdict(list)
        for row in rows('trace'):
            by_setting[tuple(row[k] for k in ('pool','startup_weeks','dispatch','day_priority'))].append(row)
            self.assertEqual(len(row['ongoing_substitute'])+len(row['temporary']),int(row['used']))
            self.assertEqual(int(row['pool']),int(row['used'])+int(row['free']))
        for key,trace in by_setting.items():
            self.assertEqual(trace[-1]['temporary'],'')
            self.assertEqual(trace[-1]['ongoing_substitute'],'' if key[0]=='1' else 'C')
        self.assertEqual(len(by_setting),64)

    def test_count_summaries(self):
        counts=Counter(r['group'] for r in rows('mapping'))
        sets=defaultdict(Counter)
        def key(x):
            return tuple(x[k] for k in ('local_nights','pool','startup_weeks','dispatch'))
        for line in rows('comparisons'):
            n=counts[line['group']]
            self.assertEqual(n,int(line['profiles']))
            if line['held']=='none':
                d=int(line['score_last'])-int(line['minimum_last'])
                col='minimum_faster' if d>0 else 'minimum_slower' if d<0 else 'same_last'
            else:
                col='held'
            sets[key(line)][col]+=n
        self.assertEqual(len(sets),96)
        for r in rows('summary'):
            self.assertEqual(sum(sets[key(r)].values()),330)
            for col in ('held','minimum_faster','minimum_slower','same_last'):
                self.assertEqual(sets[key(r)][col],int(r[col]))

    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as td:
            test=Path(td)/'fresh'
            subprocess.run([sys.executable,'-B',str(ROOT/'replay.py'),str(test)],check=True,capture_output=True)
            def contents(folder):
                return {f.name:f.read_bytes() for f in folder.glob('*.csv')}
            self.assertEqual(contents(ROOT/'results'),contents(test))


if __name__=='__main__':
    unittest.main()
