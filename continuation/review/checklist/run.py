"""Exact finite-list detection under fixed workloads. Only synthetic aggregates."""
from fractions import Fraction as F
from math import ceil,comb
from pathlib import Path
import csv,sys
D=Path(__file__).resolve().parent
P=D.parents[2]/'projects/HQ-05'
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def write(out,file,head,rows):
    with (out/(file+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split());w.writerows(rows)
def inputs(weeks,after):
    if len(weeks)!=12 or len(after)!=4:raise ValueError('missing period')
    for t,r in enumerate(weeks+after):
        n,c,h=(int(r[k]) for k in ['eligible','complete','total_minutes'])
        if int(r['week'])!=t+1 or r['phase']!=['baseline','prompt','revised','followup'][t//4]:raise ValueError('order')
        if not(0<=c<=n and n>0 and h>=0):raise ValueError('counts')
        if t>=12 and not 0<=int(r['invalid_complete'])<=c:raise ValueError('invalid content counts')
    total=lambda a,k:sum(int(r[k]) for r in a)
    frame=tuple(int(r['complete']) for r in after)
    observed=tuple(int(r['invalid_complete']) for r in after)
    n=total(after,'eligible')
    max_time=n*(1+F(total(weeks[:4],'total_minutes'),total(weeks[:4],'eligible')))
    available=max_time-total(after,'total_minutes')
    failure=sum(frame)-ceil(F(95*n,100))+1
    if failure<=0 or sum(observed)!=failure:raise ValueError('design requires observed errors at first failure')
    return frame,observed,n,available,failure
def tail(N,d,n,r):
    if not 0<=d<=N or not 0<=n<=N or r<1:raise ValueError('invalid audit parameters')
    return F(sum(comb(d,x)*comb(N-d,n-x) for x in range(r,min(n,d)+1)),comb(N,n))
def splits(t,caps):
    if len(caps)==1:
        if t<=caps[0]:yield (t,)
    else:
        for i in range(min(t,caps[0])+1):
            for rest in splits(t-i,caps[1:]):yield (i,*rest)
def cycle(n,frame):
    if not 0<=n<=sum(frame):raise ValueError('invalid sample')
    a=[0]*len(frame)
    while n:
        for j,k in enumerate(frame):
            if n and a[j]<k:a[j]+=1;n-=1
    return tuple(a)
def alarm(frame,sizes,d):
    if not len(frame)==len(sizes)==len(d):raise ValueError('unaligned')
    p=F(1)
    for N,k,x in zip(frame,sizes,d):
        p*=1-tail(N,x,k,1)
    return 1-p
def allowance(N,available,overhead,minutes):
    if minutes<=0 or overhead<0:raise ValueError('invalid time')
    if overhead>available:return None
    return min(N,(available-overhead)//minutes)
fmt=lambda p:f'{float(100*p):.6f}'
pack=lambda a:'-'.join(map(str,a))
def build(out):
    out.mkdir(exist_ok=True)
    frame,observed,denom,available,failure=inputs(read(P/'weeks.csv'),read(P/'audit.csv'))
    N=sum(frame);patterns=list(splits(failure,frame))
    stats=[];curve=[];detail=[];thresholds=[]
    for n in range(N+1):
        sizes=cycle(n,frame)
        simple=tail(N,failure,n,1)
        direct=tail(N,failure,n,failure)
        by={d:alarm(frame,sizes,d) for d in patterns}
        low=min(by.values());high=max(by.values())
        worst=min(d for d in patterns if by[d]==low)
        for d in patterns:detail.append([n,pack(sizes),pack(d),int(d==observed),fmt(by[d]),by[d].numerator,by[d].denominator])
        stats.append((simple,direct,low,high,by[observed]))
        curve.append([n,pack(sizes),fmt(simple),fmt(direct),fmt(low),fmt(high),fmt(by[observed]),pack(worst),fmt(tail(N,1,n,1)),fmt(tail(N,2,n,1))])
    for i,label in enumerate(['one_alarm','direct_failure','weekly_robust_alarm']):
        n=next(j for j,r in enumerate(stats) if r[i]>=F(95,100))
        thresholds.append([label,n,fmt(stats[n-1][i]),fmt(stats[n][i]),n*2,n*6,n*12])
    decisions=[]
    for overhead in (0,15):
        for price in (2,6,12):
            n=allowance(N,available,overhead,price)
            if n is None:raise ValueError('setup infeasible')
            decisions.append([f'{overhead} setup {price} per form',denom,N,failure,int(available),n,overhead+n*price,int(available-overhead-n*price),*curve[n][2:8]])
    write(out,'curve','inspections weekly_sample alarm_pct direct_fail_pct weekly_low_pct weekly_high_pct weekly_observed_pct worst_error_split alarm_if_one_pct alarm_if_two_pct',curve)
    write(out,'weekly','inspections weekly_sample invalid_counts observed alarm_pct probability_numerator probability_denominator',detail)
    write(out,'thresholds','criterion first_n prior_pct attained_pct min_at_two min_at_six min_at_twelve',thresholds)
    write(out,'budgets','setting eligible complete first_failure spare_min inspections used_min residual_min alarm_pct direct_fail_pct weekly_low_pct weekly_high_pct weekly_observed_pct worst_error_split',decisions)
if __name__=='__main__':build(Path(sys.argv[1]))
