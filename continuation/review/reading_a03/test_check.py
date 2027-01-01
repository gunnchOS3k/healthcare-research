"""Independent feasibility, calendar and objective checks. No older modules imported."""
import csv
import tempfile
import unittest
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path

import check

BASE=Path(__file__).resolve().parent


def rows(file):
    with (BASE/file).open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))


weeks=[tuple(map(int,r.values())) for r in rows('../../researchoffice/RA-03/inputs/quarter.csv')]
all_sets=tuple(combinations(range(1,14),3))
events={'none':[()], 'fixed':[(4,8,12)], 'any3':all_sets}


def run(work,relief,dates):
    """Pay original obligations, then drain a literal FIFO of released four-hour items."""
    q=[]
    for (w,paid,base,new),extra in zip(weeks,relief):
        h=paid+extra-base-work-8*(w in dates)
        if h<0:
            return 'weekly_hours',w,''
        q.extend([w]*new)
        del q[:h//4]
    return ('research',13,len(q)) if q else ('ok','',0)


def independent(work,risk,style):
    # A distinct existence oracle: latest concentration maximizes EVERY suffix,
    # with no reference to cumulative requests when constructing the vector.
    if style=='flat':
        vector=[20]*13
    else:
        vector=[]
        for w,paid,base,_ in weeks:
            loss=8*(risk=='any3' or risk=='fixed' and w in (4,8,12))
            h=next((x for x in range(0,29,4) if paid+x-loss>=base+work),None)
            if h is None:
                return False
            vector.append(h)
        left=260-sum(vector)
        if left<0:
            return False
        for i in range(12,-1,-1):
            more=min(28-vector[i],left)
            vector[i]+=more
            left-=more
        if left:
            return False
    return all(run(work,vector,d)[0]=='ok' for d in events[risk])


def by_key(file):
    return {(int(r['teach']),r['risk'],r['style'],Q(r['floor'])):r for r in rows(file)}


class Verify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.picks=by_key('results/decisions.csv')
        cls.options=rows('../../planning/results/allocations.csv')

    def test_prior(self):
        self.assertEqual([int(r['rows']) for r in rows('results/controls.csv')],
                         [378,48,66,1152,3744,1])
        anchor=[r for r in rows('../protected_service/results/weeks.csv')
                if tuple(map(int,list(r.values())[:6]))==(1400,8,1,20,8,64)]
        self.assertEqual((sum(int(r['visits']) for r in anchor),
                          min(int(r['visits']) for r in anchor)),(126,5))

    def test_existence_all_hours(self):
        grid=rows('results/limits.csv')
        self.assertEqual(len(grid),408)
        for r in grid:
            work=int(r['teach'])+int(r['service_h'])
            self.assertEqual(independent(work,r['risk'],r['style']),r['status']=='ok',r)
            if r['status']=='ok':
                h=list(map(int,r['relief'].split()))
                self.assertEqual((len(h),sum(h)),(13,260))
                self.assertTrue(all(k in range(0,29,4) for k in h))
                self.assertTrue(all(run(work,h,d)[0]=='ok' for d in events[r['risk']]))

    def test_choices_and_linear_support(self):
        states={(int(r['teach']),r['risk'],r['style'],int(r['service_h']))
                for r in rows('results/limits.csv') if r['status']=='ok'}
        self.assertEqual(len(self.picks),408)
        for (t,s,z,q),r in self.picks.items():
            choices=[]
            for p in self.options:
                a,b,c,n,_,cost,used=map(int,p.values())
                if cost<=1400 and (t,s,z,used) in states:
                    rate=min(Q(a,8),Q(b,6),Q(c,5))
                    choices.append((n,rate,-cost,-used,a,b,c))
            eligible=[x for x in choices if x[1]>=q]
            self.assertEqual(r['status']=='ok',bool(eligible))
            if not eligible:
                continue
            x=max(eligible)
            self.assertEqual(x,(int(r['weekly_slots']),Q(r['share']),-int(r['weekly_usd']),
                                -int(r['service_h']),int(r['A']),int(r['B']),int(r['C'])))
            # Directly test each possible score-level crossing, rather than derive an interval.
            points=set((i,j) for i,j,*_ in choices)
            cand={Q(0)}|{(x[0]-i)/(j-x[1]) for i,j in points if j!=x[1]}
            good=sorted(l for l in cand if l>=0 and all(
                x[0]+l*x[1]>=i+l*j for i,j in points))
            self.assertEqual(int(r['supported']),int(bool(good)))
            if good:
                self.assertEqual(Q(r['lambda_low']),good[0])
                if r['lambda_high']=='open':
                    self.assertEqual(x[1],max(j for i,j in points))
                else:
                    self.assertEqual(Q(r['lambda_high']),good[-1])

    def test_tail_exhaustion(self):
        # Isolate last three weeks at the fixed 8-hour teaching and 8-hour menu.
        # Allocate 60 h across those weeks. Verify the maximum allocatable blocks
        # conditional on remaining requests in hand with no older backlog.
        tail=weeks[-3:]
        candidates=[v for v in product(range(0,29,4),repeat=3) if sum(v)==60]
        counts=[]
        for relief in candidates:
            rem=0
            for (_,paid,due,added),extra in zip(tail,relief):
                free=paid-due-16-8+extra
                if free<0:
                    break
                rem=max(0,rem+added-free//4)
            else:
                counts.append((rem,relief))
        self.assertIn((2,(20,20,20)),counts)
        self.assertEqual(min(counts)[0],2)
        # The exact one-block change at the feasibility boundary in the final week.
        self.assertEqual(run(16,[20]*13,(11,12,13)),('research',13,2))
        self.assertEqual(run(14,[20]*13,(11,12,13)),('ok','',0))

    def test_timings_and_published_examples(self):
        actual=rows('results/timings.csv')
        self.assertEqual(len(actual),2574)
        grouped={}
        for a in actual:
            k=8,'fixed',a['style'],Q(a['floor'])
            p=self.picks[k]
            dates=tuple(int(a[f'loss{j}']) for j in (1,2,3))
            h=list(map(int,p['relief'].split()))
            observed=run(8+int(p['service_h']),h,dates)
            self.assertEqual(tuple(map(str,observed)),(a['status'],a['failed_week'],a['end_queue']))
            grouped[k]=grouped.get(k,0)+(observed[0]=='ok')
        self.assertEqual(grouped[8,'fixed','pooled',Q(1,5)],220)
        self.assertEqual(grouped[8,'fixed','flat',Q(1,8)],285)
        for k,n in grouped.items():
            self.assertEqual(n,int(self.picks[k]['placements_ok']))
        self.assertEqual([int(r['actual_h']) for r in rows('results/hours.csv')],
                         [20-9+17-11+16-9+12-7+20-9,20-17+19-14+9-7+10-7+18-10])
        self.assertEqual([int(r['objective']) for r in rows('results/hours.csv')],[280,147])

    def test_counterexample(self):
        r=self.picks[8,'any3','pooled',Q(1,5)]
        self.assertEqual((r['A'],r['B'],r['C'],r['weekly_usd']),('5','2','1','1050'))
        self.assertEqual((r['lambda_low'],r['lambda_high'],r['supported']),('30','15/2','0'))
        witness=[p for p in rows('results/weeks.csv') if p['risk']=='any3'
                 and p['style']=='pooled' and p['floor']=='1/5']
        self.assertEqual([sum(int(p[k]) for p in witness) for k in
                          ('base_h','relief_h','lost_h','coverage_h','service_h',
                           'teaching_h','assigned','unused_h')],[1520,260,24,1206,156,104,64,34])

    def test_regenerate(self):
        with tempfile.TemporaryDirectory(dir=BASE) as td:
            name=Path(td)/'calc'
            check.generate(name)
            self.assertEqual({p.name:p.read_bytes() for p in name.glob('*.csv')},
                             {p.name:p.read_bytes() for p in (BASE/'results').glob('*.csv')})


if __name__=='__main__':
    unittest.main()
