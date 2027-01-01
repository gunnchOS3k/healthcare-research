"""Private synthetic admission, turnover, posting and audit experiment."""
import csv,hashlib,heapq,random,sys
from collections import Counter,defaultdict,deque
from dataclasses import dataclass
from pathlib import Path
from itertools import product
from statistics import mean,stdev
D=Path(__file__).resolve().parent
M=D.parent/'desk_window/results'
HIST=D.parent/'closeout/results'
DAY=1440
CUT=2880
POLICY={'short':(720,128,45),'base':(960,256,45),'relief':(1080,352,45),'cart':(960,256,30)}
LEGACY={'regular':'base','extended':'relief','short':'short'}
GRID=(6,10,14)
WAVES=(9,16)
SEEDS=range(256)
def read(file):
    with file.open() as f:return list(csv.DictReader(f))
def save(p,rows):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def validate():
    for r in (D/'frozen.sha256').read_text().splitlines():
        sha,name=r.split('  ',1)
        if hashlib.sha256((D/name).read_bytes()).hexdigest()!=sha:raise ValueError(name)
def case(early):return f'{early}-16-60-0-60-60'
@dataclass
class Record:
    visit:str
    arrival:int
    stay:int=0
    forms:int=0
    transport:int=0
    placed:int=None
    room:int=None
    clear:int=None
    depart:int=None
    start:int=None
    clean:int=None
    post:int=None
    audit:int=None
def load():
    validate()
    req={r['visit']:r for r in read(D/'../../operations/HA-03/requests.csv')}
    hist=defaultdict(dict);finance=defaultdict(list);pre=defaultdict(Counter)
    for r in read(M/'episodes.csv'):
        k=r['case'];i=r['visit']
        v=Record(i,**{j:int(r[j]) if r[j] else None for j in 'arrival placed room clear depart start clean post'.split()})
        assert v.post==(int(r['release']) if r['release'] else None)
        if v.placed is None:
            v.stay,v.forms,v.transport=[int(req[i][x]) for x in ['stay','forms','transport']]
        assert i not in hist[k]
        hist[k][i]=v
    for r in read(M/'office.csv'):
        k=r['case']
        if r['job']=='audit':
            v=hist[k][r['visit']]
            assert v.audit is None and v.post<=int(r['start'])<int(r['end'])<=CUT
            v.audit=int(r['end'])
        if r['job']=='post':assert int(r['end'])==hist[k][r['visit']].post
        pre[k][r['job']]+=int(r['end'])-int(r['start'])
    for r in read(M/'daily.csv'):
        k=r['case']
        assert int(r['day'])==len(finance[k])
        finance[k].append((int(r['spend_usd']),int(r['post_min'])//15))
    for r in read(M/'pairs.csv'):
        k=r['case'];g=hist[k].values()
        assert sum(min(CUT,v.placed if v.placed is not None else CUT)-v.arrival for v in g if v.visit[0]!='I')==int(r['wait_min'])
        assert sum(p[0] for p in finance[k])==int(r['spend48_usd']) and len(finance[k])==2
        assert sum(p[1] for p in finance[k])==sum(v.post is not None for v in g)==pre[k]['post']//15
        assert sum(v.audit is not None for v in g)==pre[k]['audit']//30
    assert len(hist)==len(finance)==592
    return {k:(list(v.values()),finance[k]) for k,v in hist.items()}
def intake(seed):
    rng=random.Random(270101000+seed)
    result=[]
    for d in range(3):
        for j in range(1,15):
            result.append(Record(f'N{d+1}{j:02}',(2+d)*DAY+480+rng.randint(0,40)*15,
                                 rng.choice([180,240,300]),rng.choice([15,30,45]),rng.choice([20,40,60,80])))
    return result
def select(wave,n):
    return [r for r in wave if int(r.visit[-2:])<=n]
def debit(ledger,lag):
    events=defaultdict(lambda:[0,0])
    for d,(spent,posted) in enumerate(ledger):
        events[d][0]=spent;events[d+lag][1]+=100*posted
    balance=low=1800
    for day in sorted(events):
        cost,receipts=events[day]
        balance-=cost;low=min(low,balance);balance+=receipts
    return max(0,-low),balance
def clean_time(earliest,width):
    d=earliest//DAY
    for day in (d,d+1):
        for a,b in [(420,900),(900,1380)]:
            start=max(day*DAY+a,earliest)
            if start+width<=day*DAY+b:return start
    raise ValueError('clean outside shifts')
def run(opening,arrivals,gate,plan,*,cart_time=30):
    if gate not in ['separate','linked'] or plan not in POLICY:raise ValueError('policy')
    stop,wage,duration=POLICY[plan];linked=gate=='linked'
    if cart_time not in (30,35,40,45):raise ValueError("unsupported cleaning duration")
    if plan=="cart":duration=cart_time
    vals=[Record(**vars(v)) for v in opening[0]+arrivals]
    rec={r.visit:r for r in vals}
    if len(rec)!=len(vals):raise ValueError('duplicate visit')
    if any(v.arrival<CUT or v.arrival>=5*DAY or v.placed is not None for v in arrivals):raise ValueError('arrival')
    ledger=list(opening[1])
    slots=tuple(t for t in range(480,stop,15) if t not in (720,735))
    wset=set(slots)
    waits=deque(sorted((v.arrival,i) for i,v in rec.items() if v.placed is None))
    rooms={n:0 for n in range(1,9)}
    pending=[];posts=[];audits=[]
    for i,v in rec.items():
        if v.placed is None:continue
        if v.post is None:
            if linked or v.clean is None:
                if rooms[v.room] is None:raise ValueError('double occupied')
                rooms[v.room]=None
            if v.clean is None:heapq.heappush(pending,(v.depart,i))
            else:heapq.heappush(posts,(v.clean,i))
        elif v.audit is None:heapq.heappush(audits,(v.post,i))
    days=[];crew=CUT;free=CUT
    for day in range(2,26):
        if not (waits or pending or posts or audits):break
        cleaning=int(bool(waits or pending))
        begin=day*DAY;cleaned=posted=checked=0
        for minute in range(0,DAY,15):
            t=begin+minute
            if pending and pending[0][0]<=t:
                when=clean_time(max(crew,pending[0][0]),duration)
                if when<=t:
                    _,key=heapq.heappop(pending);v=rec[key]
                    assert cleaning and begin<=when
                    crew=when+duration
                    v.start=when;v.clean=crew;cleaned+=1
                    heapq.heappush(posts,(crew,key))
                    if not linked:rooms[v.room]=crew
            while waits and waits[0][0]<=t:
                room=next((r for r,h in rooms.items() if h is not None and h<=t),None)
                if room is None:break
                _,key=waits.popleft();v=rec[key];rooms[room]=None
                v.room=room;v.placed=t;v.clear=t+v.stay;v.depart=v.clear+max(v.transport,v.forms)
                heapq.heappush(pending,(v.depart,key))
            if minute not in wset or t<free:continue
            if posts and posts[0][0]<=t:
                _,key=heapq.heappop(posts);v=rec[key]
                v.post=free=t+15;posted+=1;heapq.heappush(audits,(v.post,key))
                if linked:rooms[v.room]=free
            elif audits and audits[0][0]<=t and minute+15 in wset:
                _,key=heapq.heappop(audits)
                rec[key].audit=free=t+30;checked+=1
        cart_usd=int(plan=='cart')*cleaning*96
        direct=5*cleaned+8*checked
        costs=wage+25+cleaning*520+cart_usd+direct
        idle=15*(len(slots)-posted-checked*2)
        assert idle>=0 and cleaned*duration<=960*cleaning
        days.append(dict(day=day+1,paid_office_min=stop-480,paid_break_min=30*int(stop>720),idle_min=idle,
             post=posted,audit=checked,paid_clean_min=cleaning*960,used_clean_min=cleaned*duration,kits=cleaned,
             office_usd=wage,terminal_usd=25,crew_usd=480*cleaning,carts_usd=40*cleaning,
             upgrade_usd=cart_usd,direct_usd=direct,total_usd=costs))
        ledger.append((costs,posted))
    if waits or pending or posts or audits:raise RuntimeError('extension failed to close')
    if any(r.audit is None for r in vals):raise RuntimeError('unfinished')
    earlier=Counter();new=[]
    for r in vals:
        assert r.arrival<=r.placed<=r.clear<=r.depart<=r.start<r.clean<=r.post-15 and r.post<=r.audit-30
        if r.visit.startswith('N'):new.append(r.placed-r.arrival)
        else:earlier[r.visit[0]]+=r.placed-r.arrival
    paid=sum(d['total_usd'] for d in days)
    advance,cash=debit(ledger,0);advance30,settled=debit(ledger,30)
    spend=sum(h[0] for h in ledger)
    assert cash==settled==1800+100*len(vals)-spend
    assert sum(k for _,k in ledger)==len(vals)
    assert sum(v.audit is not None for v in opening[0])+sum(d['audit'] for d in days)==len(vals)
    last=max(v.audit for v in vals)
    return dict(new_n=len(new),new_total=sum(new),new_over60=sum(t>60 for t in new),new_max=max(new,default=0),
                old_wait=sum(earlier.values()),early_wait=earlier['E'],late_wait=earlier['L'],
                extra_days=len(days),clean_days=sum(d['paid_clean_min']//960 for d in days),last_min=last,by168=int(last<=7*DAY),
                extra_cost=paid,total_cost=spend,advance0=advance,advance30=advance30,settled=settled,
                office_min=sum(d['paid_office_min'] for d in days),clean_min=sum(d['paid_clean_min'] for d in days),
                direct=sum(d['direct_usd'] for d in days),audited=len(vals)),days,vals
def legacy(inputs):
    result=[]
    for o in read(HIST/'options.csv'):
        k=o['case'];policy=LEGACY[o['policy']]
        v,_,_=run(inputs[k],[],'linked',policy)
        fields='early_wait late_wait extra_days last_min extra_cost total_cost advance0 advance30 settled'.split()
        pairs=[(v[n],int(o[n])) for n in fields]+[(v[n],int(o[m])) for n,m in
            [('old_wait','wait_final'),('office_min','extra_office_min'),('clean_min','extra_clean_min'),('audited','audits_final')]]
        assert all(a==b for a,b in pairs),(k,policy,pairs)
        result.append(dict(case=k,policy=policy,matched=len(pairs)))
    assert len(result)==1776
    return result
def dec(x):return f'{x:.8f}'
def stats(vals):
    m=mean(vals);se=stdev(vals)/(len(vals)**.5)
    a,b=m-1.96*se,m+1.96*se
    return dict(mean_min=dec(m),mc_se=dec(se),low=dec(a),high=dec(b),screen='cart' if b< -15 else 'relief' if a>15 else 'unresolved',
                half1=dec(mean(vals[:128])),half2=dec(mean(vals[128:])))
def summarize(rows):
    lookup={(r['early'],r['n'],r['gate'],r['plan'],r['seed']):r for r in rows}
    assert len(lookup)==len(rows)==9216
    results=[];contrasts=[];interactions=[];matched=[]
    for e,n in product(WAVES,GRID):
        effects={}
        for g in ('separate','linked'):
            sets={p:[lookup[e,n,g,p,s] for s in SEEDS] for p in ('base','cart','relief')}
            for plan,data in sets.items():
                assert all(r['new_n']==3*n and r['audited']==3*n+12+e for r in data)
                def avg(field):return mean(r[field] for r in data)
                results.append(dict(early=e,n=n,gate=g,plan=plan,streams=len(data),arrivals=3*n,
                    mean_wait=dec(avg('new_total')/(3*n)),over60_pct=dec(100*avg('new_over60')/(3*n)),
                    old_total_wait=dec(avg('old_wait')),full_cost=dec(avg('total_cost')),office_days=dec(avg('extra_days')),
                    cleaning_days=dec(avg('clean_days')),advance_lag=dec(avg('advance30')),advance_now=dec(avg('advance0')),
                    settled=dec(avg('settled')),deadline_misses=sum(1-r['by168'] for r in data)))
            pairs=list(zip(sets['cart'],sets['relief']))
            def diff(field):return mean(x[field]-y[field] for x,y in pairs)
            d=[(p['new_total']-q['new_total'])/(3*n) for p,q in pairs];effects[g]=d
            ncart=mean(p['clean_days'] for p,q in pairs)
            cartfees=ncart*96
            reliefpay=96*mean(q['extra_days'] for p,q in pairs)
            change=diff('total_cost')
            assert diff('direct')==0 and change==281*diff('extra_days')+520*diff('clean_days')+cartfees-reliefpay
            contrasts.append(dict(early=e,n=n,gate=g,**stats(d),
                late_pp=dec(100*diff('new_over60')/(3*n)),opening_wait=dec(diff('old_wait')),
                added_office_days=dec(diff('extra_days')),added_clean_days=dec(diff('clean_days')),
                office_base=dec(281*diff('extra_days')),clean_base=dec(520*diff('clean_days')),
                upgrade=dec(cartfees),relief=dec(reliefpay),net_usd=dec(change),
                tie_cart_day=dec((cartfees-change)/ncart),deadline_count=sum(x['by168']-y['by168'] for x,y in pairs),
                more_paid_days=sum(p['extra_days']>q['extra_days'] for p,q in pairs),
                fewer_paid_days=sum(p['extra_days']<q['extra_days'] for p,q in pairs),
                relief_faster=sum(v>0 for v in d),cart_faster=sum(v<0 for v in d),same_wait=d.count(0)))
        a,b=effects['separate'],effects['linked']
        delta=[y-x for x,y in zip(a,b)]
        for i in SEEDS:
            matched.append(dict(early=e,n=n,seed=i,separate_min=dec(a[i]),linked_min=dec(b[i]),change_min=dec(delta[i]),
                                reversal=int(a[i]*b[i]<0),cross15=int(a[i]*b[i]<0 and min(abs(a[i]),abs(b[i]))>15)))
        z=stats(delta);z.pop('screen')
        interactions.append(dict(early=e,n=n,**z,reversals=sum(x*y<0 for x,y in zip(a,b)),
                    strong=sum(x*y<0 and min(abs(x),abs(y))>15 for x,y in zip(a,b)),
                    opposite=int({stats(a)['screen'],stats(b)['screen']}=={'cart','relief'})))
    return results,contrasts,interactions,matched
def build(out):
    h=load()
    controls=legacy(h)
    rows=[];days=[];visits=[];arrivals=[]
    for s in SEEDS:
        stream=intake(s)
        for v in stream:
            arrivals.append(dict(seed=s,visit=v.visit,arrival=v.arrival,stay=v.stay,forms=v.forms,transport=v.transport))
        for early,n,g,p in product(WAVES,GRID,['separate','linked'],['base','cart','relief']):
            key=dict(early=early,n=n,gate=g,plan=p,seed=s)
            r,d,v=run(h[case(early)],select(stream,n),g,p)
            rows.append(dict(**key,**r))
            if s in (0,255):
                days.extend(dict(**key,**x) for x in d)
                visits.extend(dict(**key,**vars(x)) for x in v)
    summaries,diffs,gaps,matched=summarize(rows)
    out.mkdir()
    for stem,table in [('controls',controls),('runs',rows),('days',days),('visits',visits),('arrivals',arrivals),('policies',summaries),
                       ('contrasts',diffs),('interaction',gaps),('paired',matched)]:
        save(out/(stem+'.csv'),table)
if __name__=='__main__':build(Path(sys.argv[1]))
