"""Reweight paired day means and independently compare two standard error estimators."""
import math,statistics as st,csv,sys
from pathlib import Path
from collections import defaultdict,Counter
D=Path(__file__).resolve().parent
def ratio(weights,totals):
    n=len(weights);w=sum(weights);s=math.fsum(totals)
    if n!=len(totals) or n<2 or any(t<0 or t>=w for t in weights):raise ValueError('unusable day weight')
    theta=s/w
    residuals=[y-theta*x for x,y in zip(weights,totals)]
    se=st.stdev(residuals)*math.sqrt(n)/w
    delete=[(s-y)/(w-x) for x,y in zip(weights,totals)]
    jack=st.stdev(delete)*(n-1)/math.sqrt(n)
    return theta,se,jack
def flag(lo,hi):
    return 'bay' if hi< -3 else 'desk' if lo>3 else 'inside' if lo>=-3 and hi<=3 else 'uncertain'
def tally(r,arm):
    n=int(r['visits'])
    if n!=int(r[arm+'_active'])+int(r[arm+'_done']):raise ValueError('unbalanced')
    raw=n*float(r[arm+'_long_pct'])/100
    if not 0<=raw<=n or abs(raw-round(raw))>n*5.01e-9:raise ValueError('invalid rounded count')
    return round(raw)
def analyze():
    by=defaultdict(list);critical=st.NormalDist().inv_cdf(1-.05/48)
    with (D/'../../operations/HA-01/daily.csv').open() as f:
        for r in csv.DictReader(f):
            by[r['rate'],r['shape'],r['scale']].append(r)
    assert len(by)==12
    for k,rows in by.items():
        assert sorted(int(r['day']) for r in rows)==list(range(1,901))
        weights=[int(r['visits']) for r in rows]
        v=[float(r['bay_mean_min'])-float(r['desk_mean_min']) for r in rows]
        daily=st.mean(v);half=1.96*st.stdev(v)/30
        minutes=[w*x for w,x in zip(weights,v)]
        tails=[100*(tally(r,'bay')-tally(r,'desk')) for r in rows]
        mean,se,jack=ratio(weights,minutes)
        tail,tse,tjack=ratio(weights,tails)
        e=critical*max(se,jack);t=critical*max(tse,tjack)
        cls=flag(mean-e,mean+e)
        conflict=(cls=='bay' and tail-t>2) or (cls=='desk' and tail+t< -2)
        over=st.mean(float(r['bay_overrun_min'])-float(r['desk_overrun_min']) for r in rows)
        yield [*k,sum(weights),daily,flag(daily-half,daily+half),mean,se,jack,mean-e,mean+e,cls,tail,tail-t,tail+t,conflict,over]
def run(file):
    cols='rate shape scale visits day_min day_class visit_min linear_se jack_se lo hi visit_class long_pp lo_pp hi_pp conflict overrun_min'.split()
    a=list(analyze())
    with Path(file).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n');out.writerow(cols)
        out.writerows([[round(x,7) if isinstance(x,float) else x for x in r] for r in a])
    print(Counter((r[5],r[11]) for r in a))
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else D/'weighted.csv')
