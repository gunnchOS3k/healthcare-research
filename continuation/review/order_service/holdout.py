"""Score fixed discovery choices on a disjoint set. Never rerank the held-out runs."""
from functools import lru_cache
from pathlib import Path
import math,statistics,sys
from model import D,SIZE,arm,checksum,encode,rows,sha,summary,passes,trialsets,write,discover,mkey
def tail(n,k,p):
    if k==0 or p==1:return 1.0
    if p==0:return 0.0
    # Log probability at k, followed by a recurrence through the upper tail.
    prob=math.exp(math.log(math.comb(n,k))+k*math.log(p)+(n-k)*math.log1p(-p))
    total=prob
    for j in range(k,n):
        prob*=(n-j)/(j+1)*p/(1-p)
        total+=prob
        if j>n*p and prob<total*1e-16:break
    return total
@lru_cache(None)
def lower(n,k,divisor):
    assert 0<=k<=n and n>0 and divisor>0
    if k==0:return 0.
    left=0.;right=k/n
    for _ in range(48):
        mid=(left+right)/2
        if tail(n,k,mid)<.05/divisor:left=mid
        else:right=mid
    return left
def lock():
    checksum()
    for line in (D/'choices.sha256').read_text().splitlines():
        h,name=line.split('  ')
        assert sha(D/name)==h,name
    return rows(D/'results/selection.csv')
def identify(r):return tuple(int(r[k]) for k in ['cap','copy_pct','persist_pct','lot'])
def compare(a,b,t):
    def stats(v):
        return (sum(v)/len(v),statistics.stdev(v)/math.sqrt(len(v)))
    assert len(a)==len(b)>1 and all(x[0]==y[0] for x,y in zip(a,b))
    out={}
    for key,values in [('pass_pp',[100*(passes(y,t)-passes(x,t)) for x,y in zip(a,b)]),
            ('holding_usd',[(y[3]-x[3])/100 for x,y in zip(a,b)]),
            ('spend_usd',[y[4]-x[4] for x,y in zip(a,b)])]:
        mean,se=stats(values);out[key]=round(mean,9);out['se_'+key]=round(se,9)
    out['gain']=sum(passes(y,t) and not passes(x,t) for x,y in zip(a,b))
    out['loss']=sum(passes(x,t) and not passes(y,t) for x,y in zip(a,b))
    return out
def evaluate():
    selected=lock()
    keys=list(dict.fromkeys((*identify(r),arm(r[z])) for r in selected for z in ('pooled','both') if r[z]!='none'))
    paths=dict(trialsets('score',keys));scores=[];contrasts=[];details=[]
    for s in selected:
        b,c,h,l=identify(s);t=int(s['target']);primary=(b,l,t)==(12000,40,98)
        data={}
        for rule in ('pooled','both'):
            name=s[rule]
            if name=='none':continue
            z=data[rule]=paths[b,c,h,l,arm(name)]
            m=summary(z);k=m['pass'+str(t)];n=m['n']
            lo=lower(n,k,12 if primary else 1)
            scores.append(dict(**mkey(b,c,h,l),target=t,rule=rule,policy=name,**m,
                     pass_pct=k*100/n,lower_pct=round(lo*100,9),family=12 if primary else 1,
                     pooled_ok=int(m['unfilled']*100<=m['units']*(100-t)),pass_ok=int(10*k>=9*n),bound_ok=int(lo>=.9)))
            if primary:
                for j,v in enumerate(z):
                    details.append(dict(copy_pct=c,persist_pct=h,rule=rule,policy=name,season=j+1,demand=v[0],lost=v[1],
                        shortage_days=v[2],holding_cents=v[3],purchases=v[4],blocked=v[5],close=v[6],open_units=v[7],attained=int(passes(v,t))))
        if 'both' in data:contrasts.append(dict(**s,**compare(data['pooled'],data['both'],t)))
    return dict(scores=scores,contrasts=contrasts,primary=details)
def verify():
    for func in (discover,evaluate):
        for name,table in func().items():assert encode(table)==(D/'results'/(name+'.csv')).read_bytes(),name
if __name__=='__main__':
    if len(sys.argv)>1:write(Path(sys.argv[1]),evaluate())
    else:verify()
