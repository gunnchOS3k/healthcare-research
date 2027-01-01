"""Checks from the source proposal table and recorded comparison files, independently of the simulator."""
from collections import defaultdict
import csv
from functools import lru_cache
import importlib.util
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[2]/'projects/RA-02'
def read(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))
def result(name):
    return read(HERE/'results'/(name+'.csv'))
R = {r['id']:r for r in read(ORIGINAL/'proposals.csv')}
def val(z,f):
    return int(R[z][f])
def hours(z):
    return val(z,'hours')
def end(z):
    return val(z,'latest')
def seq(x):
    return '' if x=='none' else x
def fields(p):
    flags = sum(max((val(z,t) for z in p), default=0)
                for t in ['access','workforce','operations','methods','informatics'])
    return flags, sum(val(z,'award_usd') for z in p), sum(val(z,'internal_usd') for z in p)
ALL = {''.join(z for i,z in enumerate(sorted(R)) if n & (1<<i)) for n in range(256)}
SCORES = {s:fields(s) for s in ALL}
PLANS = sorted((s for s in ALL if SCORES[s][-1]<=160000),
               key=lambda s:(-SCORES[s][0],-SCORES[s][1],SCORES[s][2],s))
CONDITIONS = list(product([68,84,100],['none','B','C','BC'],[0,1]))
FUTURES = list(product([0,1],'XY'))
# Direct reading of the eight feature rows. With <=2 seats, matching reduces to
# checking each file and the size of their union of eligible seats.
def who(z,rec):
    return {k for k,x in [('X','ABDEG'),('Y','ACDEFH' if rec else 'ABCDEFH')] if z in x}
def assignable(group,rec):
    return len(group)<=2 and len(set().union(*(who(z,rec) for z in group)))>=len(group)

@lru_cache(None)
def first_residual(u,cap):
    # Enumerate every positive first-month allocation, including two spillovers.
    ranges = [range(1,hours(z)+1) if end(z)>1 else [hours(z)] for z in u]
    pairs = {(sum(hours(z)-d for z,d in zip(u,a)),sum(hours(z)>d for z,d in zip(u,a)))
             for a in product(*ranges) if sum(a)<=cap}
    if not pairs:
        return None
    best = min(pairs)
    # Only these two burdens reach month two. Verify simultaneous dominance.
    if any(k<best[1] for _,k in pairs):
        raise AssertionError((u,cap,pairs))
    return best

def tail(q,cap,late,rec,missing,first):
    bal,count=first
    best=-1
    for v in ['',*q]:  # sole new month-two file or none
        if v and (val(v,'ready')+int(v in late)>2 or not who(v,rec)-{missing}):
            continue
        w=set(q)-set(v)
        if any(end(z)<3 for z in w) or not assignable(w,rec):
            continue
        free3=cap-sum(hours(z) for z in w)
        if free3<0:
            continue
        demand=hours(v) if v else 0
        # Enumerate every legal final balance, charge one handoff per positive carry.
        for t in range(min(demand-1,free3)+1 if v and end(v)==3 else 1):
            free2=cap-bal-demand+t
            if free2>=0:
                best=max(best,min(free2//count if count else 100, free3-t if t else 100))
    return best

def threshold(p,cap,bc,rec):
    early=[z for z in p if val(z,'ready')+int(z in bc)==1]
    grid=[]
    for n in range(3):
        for u in combinations(early,n):
            q=sorted(set(p)-set(u))
            if not assignable(u,rec) or any(end(z)==1 for z in q):
                continue
            first=first_residual(u,cap)
            if first is not None:
                grid.append([tail(q,cap,bc+'E'*e,rec,missing,first) for e,missing in FUTURES])
    if not grid:
        return -1,-1
    return min(map(max,zip(*grid))),max(map(min,grid))

def context(row):
    return int(row['cap']),row['late_bc'],int(row['recusal'])

class G13Checks(unittest.TestCase):
    def test_frozen_and_byte_rebuild(self):
        spec=importlib.util.spec_from_file_location('g13_private',HERE/'inspect_g13.py')
        m=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        with TemporaryDirectory(dir=HERE) as td:
            output=Path(td)
            m.save(output)
            files=lambda p:{q.name:q.read_bytes() for q in p.glob('*.csv')}
            self.assertEqual(files(output),files(HERE/'results'))
        self.assertEqual([(int(r['checked']),int(r['differences'])) for r in result('controls')],
                         [(2246,0),(24,0),(576,0),(3,0),(18,0)])

    def test_independent_thresholds_and_choices(self):
        self.assertEqual(len(PLANS),196)
        # Unique threshold for every affordable portfolio in every information state.
        expected={(c,p):threshold(p,*c) for c in CONDITIONS for p in PLANS}
        seen=set()
        for r in result('limits'):
            k=context(r),seq(r['plan'])
            self.assertNotIn(k,seen)
            seen.add(k)
            self.assertEqual(expected[k],(int(r['advance_max']),int(r['common_max'])),k)
            self.assertEqual(SCORES[k[1]],tuple(int(r[t]) for t in ('priorities','nominal','cost')))
        self.assertEqual(seen,set(expected))
        windows=defaultdict(list)
        for r in result('intervals'):
            windows[int(r['budget']),context(r)].append(r)
        pairs=[]
        for b,c in product([75000,100000,130000,160000],CONDITIONS):
            cursor=0
            plans=[p for p in PLANS if SCORES[p][2]<=b]
            for r in windows.pop((b,c)):
                self.assertEqual(int(r['charge']),cursor)
                if cursor in [0,100]:
                    pairs.append({k:v for k,v in r.items() if k!='through'})
                cursor=int(r['through'])+1
                self.assertGreater(cursor,int(r['charge']))
                for h in range(int(r['charge']),cursor):
                    top,real=([p for p in plans if expected[c,p][i]>=h] for i in [0,1])
                    a,d=top[0],real[0]
                    self.assertTrue(set(real)<=set(top))
                    self.assertEqual((seq(r['advance']),seq(r['common'])),(a,d))
                    self.assertEqual(tuple(int(r[t]) for t in ['advance_count','common_count','lost',
                        'advance_priorities','common_priorities','advance_nominal','common_nominal',
                        'common_cost','change']), (len(top),len(real),len(top)-len(real),
                        SCORES[a][0],SCORES[d][0],SCORES[a][1],SCORES[d][1],SCORES[d][2],int(a!=d)))
            self.assertEqual(cursor,101)
        self.assertFalse(windows)
        self.assertCountEqual(pairs,result('comparison'))

    def test_summary_and_counterexample(self):
        rows=result('comparison')
        self.assertEqual(len(rows),192)
        for h,lost,changes,counts in [(0,60,7,(119,114)),(100,55,10,(108,107))]:
            group=[r for r in rows if int(r['charge'])==h]
            self.assertEqual(sum(int(r['lost'])>0 for r in group),lost)
            self.assertEqual(sum(r['advance']!=r['common'] for r in group),changes)
            central=[r for r in group if r['budget']=='130000' and context(r)==(84,'none',0)]
            self.assertEqual([(int(r['advance_count']),int(r['common_count'])) for r in central],[counts])
            self.assertEqual(central[0]['common'], 'BCEG')
        winners=defaultdict(set)
        for r in rows:
            winners[r['budget'],context(r)].add(r['common'])
        self.assertEqual(sum(len(x)>1 for x in winners.values()),34)
        cert=[]
        for h,u,(late,absent) in product([0,32,33,100],['A','AC','AG'],FUTURES):
            edge={('AC','Y'):84-26-(54+56-84),('AG','X'):100}.get((u,absent),-1)
            cert.append(tuple(map(str,[h,u,late,absent,int(h<=edge),edge])))
        self.assertCountEqual(cert,[tuple(r.values()) for r in result('acg')])

    def test_four_forecasts_per_saved_policy(self):
        groups=defaultdict(list)
        for r in result('witness'):
            groups[r['plan'],int(r['charge']),r['mode'],int(r['late_e']),r['absent']].append(r)
        self.assertEqual(len(groups),24)
        common=defaultdict(set)
        for (p,h,mode,e,missing),rows in groups.items():
            self.assertEqual([int(r['month']) for r in rows],[1,2,3])
            seen=set()
            prior='-'
            balance=0
            if mode=='common':
                common[p,h].add(tuple(list(rows[0].values())[5:]))
            for j,r in enumerate(rows,1):
                names=r['starts'].strip('-')
                staff=r['reviewers'].strip('-')
                work={a[0]:int(a[1:]) for a in r['work'].strip('-').split()}
                self.assertEqual((r['prior'],int(r['prior_hours'])),(prior,balance))
                self.assertEqual(int(r['handoff']),h if balance else 0)
                self.assertTrue(len(names)==len(staff)==len(set(staff))==len(work))
                self.assertFalse(set(names)&seen)
                seen.update(names)
                self.assertTrue(j!=2 or missing not in staff)
                for z,x in zip(names,staff):
                    self.assertTrue(val(z,'ready')+int(z=='E')*e<=j<=end(z))
                    self.assertIn(x,who(z,False))
                    self.assertTrue(0<work[z]<=hours(z))
                charge=sum(work.values())+balance+(h if balance else 0)
                self.assertEqual(int(r['total']),charge)
                self.assertLessEqual(charge,84)
                rest=[(z,hours(z)-work[z]) for z in names if hours(z)>work[z]]
                self.assertLessEqual(len(rest),1)
                prior,balance=rest[0] if rest else ('-',0)
                self.assertEqual((r['carry'],int(r['carry_hours'])),(prior,balance))
                self.assertTrue(not balance or end(prior)>j)
            self.assertEqual(seen,set(p))
            self.assertEqual(balance,0)
        self.assertEqual([len(s) for s in common.values()],[1,1])

if __name__=='__main__':
    unittest.main()
