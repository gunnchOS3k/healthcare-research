"""One generic item. Accrual against a purchase ceiling, no backorders."""
from pathlib import Path
import csv,io,json,hashlib,random,math,statistics,sys
from itertools import product
from collections import defaultdict,Counter
from fractions import Fraction as F
from functools import lru_cache
D=Path(__file__).resolve().parent
P=D.parents[2]/'projects/SC-01'
A=json.loads((P/'inputs.json').read_text())
BUDGETS=tuple(A['budgets_usd'])
GOALS=tuple(A['minimum_fill_pct'])
SOURCES=('single','split')
POINTS=tuple(A['points'])
LOTS=(20,40,60)
ENVS=tuple(product((0,50,100),(0,75)))
ARMS=tuple(product(POINTS,SOURCES))
SEEDS={'select':34100000,'score':39100000}
SIZE={'select':512,'score':1024}
NAMES=['demand','lost','shortage_days','holding_cents','committed_usd','blocked_days','end_stock','end_pipeline']
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(p):return list(csv.DictReader(p.read_text().splitlines()))
def encode(rs):
    h=io.StringIO();w=csv.DictWriter(h,fieldnames=list(rs[0]),lineterminator='\n')
    w.writeheader();w.writerows(rs)
    return h.getvalue().encode()
def checksum():
    for s in (D/'inputs.sha256').read_text().splitlines():
        digest,p=s.split('  ');assert sha(D/p)==digest,p
def draws(phase,i):
    assert 0<=i<SIZE[phase]
    rng=[random.Random(SEEDS[phase]+10*i+j) for j in range(5)]
    return tuple([r.random() if j else r.randrange(12,29) for _ in range(60)] for j,r in enumerate(rng))
def calendar(x,copy,persist):
    d,a,b,c,h=x;path=[]
    for j,n in enumerate(d):
        if j==0 or h[j]>=persist/100:
            u=a[j]<0.25;v=u if c[j]<copy/100 else b[j]<0.25
        path.append((n,u,v))
    return path
def baseline(i,copy):
    rng=random.Random(A['seed']+i)
    path=[]
    for j in range(A['days']):
        u=12+int(17*rng.random());a=rng.random()<.25;b=rng.random()<.25
        path.append((u,a,a if copy else b))
    return path
def season(path,cap,lot,point,source,trace=None):
    q=lot//2 if source=='split' else 0;cost=10*lot+q
    due=[0]*(len(path)+6)
    demand=lost=days=holding=spend=blocked=opened=0
    stock=100
    for j,(n,a,b) in enumerate(path):
        stock+=due[j];opened-=due[j]
        demand+=n;stock-=n
        miss=0
        if stock<0:
            miss=-stock;lost+=miss;days+=1;stock=0
        holding+=stock*4
        pos=stock+opened;order=0
        if pos<=point and j+2<len(path):
            if spend+cost<=cap:
                order=lot;spend+=cost;opened+=lot
                due[j+(6 if a else 2)]+=lot-q
                if q:due[j+(6 if b else 2)]+=q
            else:blocked+=1
        if trace is not None:
            trace.append((j+1,n,int(a),int(b),due[j],n-miss,miss,stock,pos,order,opened,spend))
    assert spend<=cap and spend%cost==0 and stock+opened+demand-lost==100+lot*(spend//cost)
    assert sum(due[len(path):])==opened
    return (demand,lost,days,holding,spend,blocked,stock,opened)
def independent(path,cap,lot,point,source):
    """Independent prefix deficits. No stock state, lost-sales update or delivery array."""
    price=lot*(21 if source=='split' else 20)//2
    bought=total=peak=gaps=area=ceiling=0
    orders=[]
    for t,(d,a,b) in enumerate(path,1):
        total+=d
        received=sum(q for day,q in orders if day<=t)
        deficit=total-100-received
        if deficit>peak:gaps+=1;peak=deficit
        area+=peak-deficit
        if total-peak>=100+lot*bought-point and t<=len(path)-2:
            if bought<cap//price:
                bought+=1
                for late in [a,b if source=='split' else a]:orders.append((t+(2,6)[late],lot//2))
            else:ceiling+=1
    return (total,peak,gaps,area*4,bought*price,ceiling,peak-deficit,lot*bought-received)
def mkey(cap,c,h,lot):return dict(cap=cap,copy_pct=c,persist_pct=h,lot=lot)
def label(k):return k[1]+'-'+str(k[0])
def arm(s):
    a,p=s.split('-');return int(p),a
def passes(v,target):return 100*(v[0]-v[1])>=target*v[0]
def summary(z):
    n=len(z);d,l,short,hold,commit,blocked,stock,pipe=map(sum,zip(*z))
    fifth=sorted((v[0]-v[1])/v[0] for v in z)[math.ceil(.05*n)-1]
    return dict(n=n,units=d,unfilled=l,fill=100*(d-l)/d,p05=100*fifth,days=short/n,lost=l/n,holding=hold/(100*n),
                spend=commit/n,blocked=blocked/n,stock=stock/n,open_units=pipe/n,
                **{'pass'+str(t):sum(passes(v,t) for v in z) for t in GOALS})
def choose(pool,t,rule='pooled',goal='holding'):
    assert rule in ('pooled','both') and goal in ('holding','days')
    eligible=[]
    for k,z in pool.items():
        if 100*z['unfilled']>(100-t)*z['units']:continue
        if rule=='both' and 10*z['pass'+str(t)]<9*z['n']:continue
        eligible.append(k)
    def rank(k):
        v=pool[k]
        return (v[goal],v['days' if goal=='holding' else 'holding'],v['spend'],k[0],k[1])
    return label(min(eligible,key=rank)) if eligible else 'none'
def controls():
    checksum()
    cache={};book=[]
    for cap,c,pt,s in product(BUDGETS,(0,100),POINTS,SOURCES):
        trials=[]
        for i in range(100):
            trace=[] if cap==12000 and pt==70 and i==0 else None
            z=season(baseline(i,c),cap,40,pt,s,trace)
            cache[cap,c,pt,s,i+1]=z
            if trace is not None:book.extend((cap,c,pt,s,*v) for v in trace)
    def idx(r):return int(r['budget_usd']),{'independent':0,'shared':100}[r['shock']]
    def key(r):return (*idx(r),int(r["point"]),r["source"])
    old=rows(P/'results/trials.csv')
    assert len(old)==len(cache)==6000 and {(*key(r),int(r['run'])) for r in old}==set(cache)
    for r in old:
        z=tuple(int(F(r['holding_usd'])*100) if k=='holding_cents' else int(r[k]) for k in NAMES)
        assert cache[(*key(r),int(r["run"]))]==z
    original=rows(P/'results/ledger.csv')
    assert len(original)==len(book)==240
    assert set(book)=={(*key(r),*map(int,list(r.values())[4:])) for r in original}
    payouts=defaultdict(dict)
    for r in rows(P/'results/policies.csv'):
        cap,c,pt,s=key(r)
        z=summary([cache[cap,c,pt,s,j] for j in range(1,101)])
        payouts[cap,c][pt,s]=z
        for v,y in zip(['fill','days','lost','holding','spend','blocked','stock','open_units'],list(r.values())[4:]):
            assert abs(z[v]-float(y))<=.0000000051
    hist=[];decisions=rows(P/'results/decisions.csv');assert len(decisions)==18
    for r in decisions:
        pool=payouts[idx(r)];t=int(r['minimum_fill_pct'])
        assert choose(pool,t)==r['lowest_holding'] and choose(pool,t,goal='days')==r['fewest_shortages']
    for (cap,c),q in payouts.items():
        for k,v in q.items():hist.append(dict(**mkey(cap,c,0,40),policy=label(k),**v))
    assert len(hist)==60
    return hist
def trialsets(phase,keys):
    # Cache calendar paths, not results. Every draw is made before any policy sees a path.
    inputs=[draws(phase,i) for i in range(SIZE[phase])]
    grouped=defaultdict(list)
    for cap,c,h,lot,k in keys:grouped[c,h].append((cap,lot,k))
    for (c,h),options in grouped.items():
        paths=[calendar(r,c,h) for r in inputs]
        for cap,lot,k in options:
            z=[season(y,cap,lot,*k) for y in paths]
            for j in (0,len(z)-1):assert independent(paths[j],cap,lot,*k)==z[j]
            yield (cap,c,h,lot,k),z
def discover():
    hst=controls()
    grid=defaultdict(dict)
    hypotheses=[(b,c,h,l,k) for b,(c,h),l,k in product(BUDGETS,ENVS,LOTS,ARMS)]
    for (b,c,h,l,k),z in trialsets('select',hypotheses):grid[b,c,h,l][k]=summary(z)
    data=[];selection=[]
    for (b,c,h,l),q in grid.items():
        for k,z in q.items():data.append(dict(**mkey(b,c,h,l),policy=label(k),**z))
        for target in GOALS:
            selection.append(dict(**mkey(b,c,h,l),target=target,pooled=choose(q,target),both=choose(q,target,'both')))
    assert len(data)==540 and len(selection)==162
    return dict(historical=hst,grid=data,selection=selection)
def write(d,files):
    d.mkdir(exist_ok=True)
    for name,value in files.items():
        p=d/(name+'.csv');assert not p.exists(),p
        p.write_bytes(encode(value))
if __name__=='__main__':
    assert sys.argv[1]=='select'
    write(Path(sys.argv[2]),discover())
