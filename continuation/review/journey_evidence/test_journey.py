"""Alternative clock and enumeration. Run from this directory only."""
from collections import defaultdict
import csv
from decimal import Decimal as Dec
import itertools
import json
import unittest

import audit as a


def table(name):
    with (a.D/'results'/name).open() as f:
        return list(csv.DictReader(f))


def minute_replay(rows,staff,space,repeat):
    jobs={}
    for r in rows:
        day,i,err,f,s,x,u=map(int,r.values())
        arrival=15+err+(6*(i-1) if space else 60*((i-1)//10))
        jobs[i]=[arrival,arrival,'desk',f,s,x,u]
    free=[0]*staff
    desk=0
    result={}
    for t in range(2000):
        due=[(v[1],i) for i,v in jobs.items() if v[2]!='review' and v[1]<=t]
        if desk<=t and due:
            start,i=min(due)
            p=jobs[i]
            desk=t+(p[4] if p[2]=='desk' else p[5])
            p[1]=desk+(8 if p[2]=='desk' and p[3] else 0)
            p[2]='back' if p[2]=='desk' and p[3] and repeat else 'review'
        for slot,end in enumerate(free):
            if end>t: continue
            ready=sorted((v[1],i) for i,v in jobs.items() if v[2]=='review' and v[1]<=t)
            if not ready:break
            _,i=ready[0]
            start,_,_,f,s,x,u=jobs.pop(i)
            free[slot]=t+u
            result[i]=(t+u-start,t-start-s-8*f-f*x*repeat)
        if not jobs: return result
    raise ArithmeticError('did not drain')


class Check(unittest.TestCase):
    def test_versions_and_all_outputs(self):
        output=a.build()
        self.assertEqual(set(output),{x.name for x in (a.D/'results').iterdir()})
        for k,v in output.items():
            self.assertEqual(v,(a.D/'results'/k).read_bytes())

    def test_notice_and_status_failures(self):
        query=json.loads((a.D.parent/'citation_paths/corrected/G06.json').read_text())
        screen=a.read(a.D/'screen.csv')
        self.assertEqual([r['pmid'] for r in screen if r['decision']=='exclude retracted'],['36821535'])
        alternative=[dict(r) for r in screen]
        alternative[4]['decision']='primary methods'
        with self.assertRaises(ValueError):a.notices(query,alternative)
        query['records'][4]['links'].pop()
        with self.assertRaises(ValueError):a.notices(query,screen)

    def test_printed_totals(self):
        partition=table('partitions.csv')
        self.assertEqual([int(r['selected']) for r in partition],[53+249+159,406+53])
        self.assertEqual([int(r['other']) for r in partition],[39,500-459])
        self.assertEqual(table('park.csv')[0]['ratio'],str((Dec(14042)/2998).quantize(Dec('.000001'))))
        self.assertNotIn(53,a.near_frac('10',500))
        for p in ('33.2','55.4'):
            # A tie could count. Neither band contains an integer.
            lo,hi=[(Dec(p)+dx)*290/100 for dx in (Dec('-.05'),Dec('.05'))]
            self.assertTrue(int(hi)<lo)
            self.assertEqual(a.near_frac(p,290),[])

    def test_rounding_intervals(self):
        for row in table('pooling.csv'):
            self.assertEqual(row['mean_compatible'],'0')
        for n in (215,211):
            # Lowest possible weighted B mean vs highest printable pooled B mean
            self.assertGreater(n*9315+34*4565,(n+34)*8655)
        self.assertGreater(6805,6575)
        self.assertLess(9475,9535)
        self.assertEqual({r['category'] for r in table('pooling.csv') if int(r['min_compatible'])}, {'B'})
        self.assertEqual({r['category'] for r in table('pooling.csv') if int(r['max_compatible'])}, {'A','B'})

    def test_enumeration_and_invalid_clocks(self):
        for ra,rb in ((42,47),(18,19),(78,81),(78,72),(66,67)):
            for known in ((None,None,None,None),(None,None,None,10),(1,None,None,10),(0,3,None,10)):
                want=set()
                for f,d,s,r in itertools.product([0,1],range(3,8),range(3,7),range(9,18)):
                    if any(u!=v and v is not None for u,v in zip((f,d,s,r),known)):continue
                    q1,q2=ra-d-r-8*f,rb-d-r-(8+s)*f
                    if min(q1,q2)>=0:want.add((q1,q2))
                if want:self.assertEqual(want,a.candidates(ra,rb,*known))
                else:
                    with self.assertRaises(ValueError):a.candidates(ra,rb,*known)
        self.assertEqual(a.measures(60,61),(-1,0,-1))
        with self.assertRaises(ValueError):a.candidates(2,2,None,None,None,None)

    def test_fixed_example_and_independent_daily_replay(self):
        days=defaultdict(list)
        for row in a.read(a.Q): days[int(row['day'])].append(row)
        evidence=table('bounds.csv')
        for staff in (2,3):
            matched=defaultdict(list)
            for day,rows in days.items():
                remove=minute_replay(rows,staff,False,False)
                spread=minute_replay(rows,staff,True,True)
                if staff==2 and day==1:
                    self.assertEqual((remove[4],spread[4]),((42,21),(47,20)))
                for item in rows:
                    i=int(item['id'])
                    for group in ('all',item['repeat']):
                        matched[group].append((remove[i],spread[i]))
            for row in evidence:
                if int(row['reviewers'])!=staff:continue
                pairs=matched[row['form_group']]
                self.assertEqual(len(pairs),int(row['visits']))
                d=sum(x[1]-y[1] for x,y in pairs)/len(pairs)
                self.assertEqual(row['queue_exact'],f'{d:.6f}')
                self.assertEqual(int(row['longer_exact']),sum(x[1]>y[1] for x,y in pairs))
                self.assertEqual(int(row['long_net_exact']),sum((x[1]>60)-(y[1]>60) for x,y in pairs))
                self.assertEqual(int(row['long_net_if_elapsed']),sum((x[0]>60)-(y[0]>60) for x,y in pairs))

    def test_nested_intervals_contain_truth(self):
        rows=table('bounds.csv')
        self.assertEqual(len(rows),22)
        for staff,group in itertools.product('23',['all','0','1']):
            parts={r['visible']:r for r in rows if r['reviewers']==staff and r['form_group']==group}
            for name,low,high in [('queue','lower','upper'),('longer','min','max'),('long_net','min','max')]:
                last=(-1e7,1e7)
                for view in (a.VIEWS if group=='all' else a.VIEWS[2:]):
                    r=parts[view]
                    x,y,z=[float(r[name+'_'+u]) for u in (low,'exact',high)]
                    self.assertTrue(last[0]<=x<=y<=z<=last[1])
                    last=(x,z)
                self.assertEqual(last[0],last[1])
        group2=[r for r in rows if r['reviewers']=='2' and r['form_group']=='0']
        self.assertTrue(all(r['queue_exact']=='3.377165' and r['longer_exact']=='1035' for r in group2))
        self.assertEqual([(r['long_net_min'],r['long_net_max']) for r in group2],[('-52','72'),('16','16'),('16','16')])

if __name__=='__main__':unittest.main()
