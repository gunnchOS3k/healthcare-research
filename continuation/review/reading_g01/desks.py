"""Two fictional administrative request windows. Every policy uses the original receipts."""
import csv,io,random,hashlib,sys,math
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
from statistics import mean,stdev
from fractions import Fraction as F
D=Path(__file__).resolve().parent
REF=D.parent/'order_service/results/primary.csv'
def verify():
    for s in (D/'inputs.sha256').read_text().splitlines():
        key,file=s.split()
        if hashlib.sha256((D/file).read_bytes()).hexdigest()!=key:raise ValueError(file)
    for s in (D/'frozen.txt').read_text().splitlines():
        if s.endswith(('.sha256','.md')):
            key,file=s.split()
            if hashlib.sha256((D/file).read_bytes()).hexdigest()!=key:raise ValueError(file)
def render(data):
    f=io.StringIO()
    csv.writer(f,lineterminator='\n').writerows(data)
    return f.getvalue()
@lru_cache(None)
def streams(season):
    rng=[random.Random(39100000+10*(season-1)+j) for j in range(5)]
    return [tuple([rng[0].randint(12,28)]+[r.random() for r in rng[1:]]) for day in range(60)]
def receipts(row):
    name,level=row['policy'].split('-')
    level=int(level)
    cost=420 if name=='split' else 400
    threshold,stay=int(row['copy_pct'])/100,int(row['persist_pct'])/100
    orders=[];events=[];buy=0;stock=100;misses=days=total=blocked=charge=0
    for j,(d,a,b,c,h) in enumerate(streams(int(row['season']))):
        if not j or h>=stay:
            lead=6 if a<.25 else 2
            second=lead if c<threshold else (6 if b<.25 else 2)
        arrived=sum(n for t,n in orders if t==j)
        orders=[(t,n) for t,n in orders if t>j]
        events.append((d,arrived))
        stock+=arrived
        misses+=max(0,d-stock);days+=stock<d;total+=d
        stock=max(stock-d,0);charge+=4*stock
        if j<58 and stock+sum(n for t,n in orders)<=level:
            if buy+cost>12000:blocked+=1
            else:
                buy+=cost
                if name=='split':orders.extend([(j+lead,20),(j+second,20)])
                elif name=='single':orders.append((j+lead,40))
                else:raise ValueError('policy')
    pending=sum(n for t,n in orders)
    actual=[total,misses,days,charge,buy,blocked,stock,pending,int(50*misses<=total)]
    expect=[int(row[k]) for k in 'demand lost shortage_days holding_cents purchases blocked close open_units attained'.split()]
    if actual!=expect:raise ValueError(('source mismatch',actual,expect))
    if sum(v for _,v in events)+pending!=40*(buy//cost):raise ValueError('purchases')
    return events
def split_day(stock,am,pm,floor,flex=False):
    if min(stock,am,pm,floor)<0 or (flex and pm>floor):raise ValueError('invalid input')
    now=min(am,max(0,stock-floor))
    pending=min(am,stock)-now if flex else 0
    later=min(pm,stock-now)
    recovered=min(pending,stock-now-later)
    return (am-now-recovered,pm-later,stock-now-later-recovered,pending,recovered)
def replay(seq,share,policy):
    stock=100;aa=bb=x=y=hold=queued=back=0
    flex=policy=='close';limit=28*share//8 if flex else policy
    for n,arrival in seq:
        b=n*share//8;a=n-b
        i,j,stock,q,r=split_day(stock+arrival,a,b,limit,flex)
        aa+=a;bb+=b;x+=i;y+=j;hold+=4*stock;queued+=q;back+=r
    if aa+bb-x-y+stock!=100+sum(v for n,v in seq):raise ValueError('balance')
    return (aa,bb,x,y,x+y,stock,hold,queued,back,int(x*50<=aa),int(y*50<=bb),int((x+y)*50<=aa+bb))
def fmt(z):return round(z,6)
def interval(samples):
    est=mean(samples)
    radius=1.96*stdev(samples)/math.sqrt(len(samples))
    return list(map(fmt,(est,est-radius,est+radius)))
def build():
    verify()
    groups=defaultdict(list)
    with REF.open() as f:
        for row in csv.DictReader(f):groups[tuple(row[x] for x in ['copy_pct','persist_pct','rule','policy'])].append(row)
    if len(groups)!=9:raise ValueError('combinations')
    head=['copy_pct','persist_pct','rule','policy','afternoon_eighths','floor']
    metrics='AM_units PM_units AM_miss PM_miss total_miss ending_stock holding_cents deferred recovered AM98 PM98 overall98'.split()
    fields='AM_miss PM_miss total_miss ending_stock holding_cents'.split()
    out=[head+['seasons','purchased_usd']+metrics]
    diff=[head+[x+s for x in fields for s in ('_mean','_lo','_hi')]+['extra_AM','saved_PM','lost_net','relative_weight','worse_total','better_total']]
    runs=[['season','purchases']+[x+'_'+p for p in ['zero','four','eight','close'] for x in metrics]]
    for group,rows in groups.items():
        if [int(r['season']) for r in rows]!=list(range(1,1025)):raise ValueError('season')
        source=[receipts(r) for r in rows]
        for share in (1,2,3):
            cases={}
            for k in (0,4,8,'close'):
                results=cases[k]=[replay(v,share,k) for v in source]
                totals=[sum(v) for v in zip(*results)]
                key=list(group)+[share,k]
                out.append(key+[len(rows),sum(int(r['purchases']) for r in rows)]+totals)
                if not k:continue
                pairs=[[a[i]-b[i] for a,b in zip(results,cases[0])] for i in range(2,7)]
                if any(pairs[2][i]!=pairs[3][i] for i in range(len(rows))):raise ValueError('net loss')
                if k=='close' and any(pairs[2]+pairs[3]+pairs[4]):raise ValueError('same-day balance')
                extra=sum(pairs[0]);saved=-sum(pairs[1])
                diff.append(key+sum([interval(col) for col in pairs],[])+[extra,saved,extra-saved,str(F(extra,saved)) if saved>0 else '',sum(v>0 for v in pairs[2]),sum(v<0 for v in pairs[2])])
            if group==('0','0','pooled','split-90') and share==2:
                for i,r in enumerate(rows):
                    runs.append([i+1,r['purchases']]+[x for p in cases for x in cases[p][i]])
    return {k+'.csv':render(v) for k,v in [('totals',out),('contrasts',diff),('primary',runs)]}
if __name__=='__main__':
    for k,v in build().items():
        if sys.argv[1:]==['--write']:
            with (D/k).open('x') as f:f.write(v)
        elif (D/k).read_text()!=v:raise ValueError(k)
        print(k,len(v.splitlines())-1)
