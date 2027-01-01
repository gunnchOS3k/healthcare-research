"""One of eight exclusive assignments each week. Python standard library."""
from collections import Counter, defaultdict, deque
from heapq import heappush, heappop
from itertools import product
import csv, hashlib, random, statistics, sys
from pathlib import Path

D=Path(__file__).resolve().parent
WEEK=10080
CUT=2880
PATTERNS=[''.join(x) for x in product('AW',repeat=3)]
VOLUMES={'regular':(12,0),'handover':(12,30),'surge':(14,0)}

def verify(manifest):
    for line in (D/manifest).read_text().splitlines():
        key,path=line.split('  ',1)
        if hashlib.sha256((D/path).read_bytes()).hexdigest()!=key:
            raise ValueError('Changed input '+path)
def read(p):
    with (D/p).open() as f:return list(csv.DictReader(f))
def dump(p,data):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,list(data[0]),lineterminator='\n')
        w.writeheader();w.writerows(data)
def inputs():
    verify('inputs.sha256')
    weeks=[tuple(map(int,r.values())) for r in read('../../researchoffice/RA-03/inputs/quarter.csv')]
    assert [w[0] for w in weeks]==list(range(1,14))
    key='16-16-60-0-60-60'
    req={r['visit']:r for r in read('../../operations/HA-03/requests.csv')}
    audits={r['visit']:int(r['end']) for r in read('../desk_window/results/office.csv')
            if r['job']=='audit' and r['case']==key}
    old={}
    for r in read('../desk_window/results/episodes.csv'):
        if r['case']!=key:continue
        v=r['visit']
        assert v not in old and r['release']==r['post']
        row=[int(r[k]) if r[k] else None for k in 'arrival placed room clear depart start clean post'.split()]
        if row[1] is None:row[3:6]=[int(req[v][k]) for k in ('stay','forms','transport')]
        old[v]=row+[audits.get(v)]
    assert len(old)==28
    return weeks,old

def demand(q,w,n):
    rng=random.Random(270101000+70000+13*q+w-1)
    out={}
    for day in range(3):
        for j in range(1,15):
            t=CUT+(w-1)*WEEK+day*1440+480+15*rng.randrange(41)
            s=rng.choice((180,240,300));f=rng.choice((15,30,45));b=rng.choice((20,40,60,80))
            if j<=n:out[f'N{w:02}{day+1}{j:02}']=[t,None,None,s,f,b,None,None,None]
    return out

def clean_at(t):
    day,minute=divmod(t,1440)
    if minute<=855:return day*1440+max(420,minute)
    if minute<=1335:return day*1440+max(900,minute)
    return (day+1)*1440+420

def ward(w,hist,new,plan,delay=0):
    """One terminal, one active cleaner. Times are absolute minutes."""
    if plan not in PATTERNS or delay not in (0,30):raise ValueError('shift')
    if hist.keys() & new.keys():raise ValueError('duplicate')
    begin=CUT+(w-1)*WEEK
    if w!=1 and hist:raise ValueError('opening belongs only to week 1')
    if any(not begin<=v[0]<begin+4320 or v[1]!=None for v in new.values()):raise ValueError('intake')
    visits={k:v.copy() for k,v in {**hist,**new}.items()}
    rooms=set(range(1,9))
    doors=[]; posts=[]; audits=[]; pending=[]
    queue=deque(sorted((v[0],k) for k,v in visits.items() if v[1] is None))
    for k,(_,placed,r,_,dep,_,clean,post,audit) in hist.items():
        if placed is None:continue
        if post is None:
            if r not in rooms:raise ValueError('double occupation')
            rooms.remove(r)
            if clean is None:heappush(pending,(dep,k))
            else:heappush(posts,(clean,k))
        elif audit is None:heappush(audits,(post,k))
    crew=terminal=begin
    clean_count=post_count=audit_count=0
    used=[0,0,0]
    for t in range(begin,begin+WEEK,15):
        if not(queue or pending or posts or audits):break
        while doors and doors[0][0]<=t:
            _,r=heappop(doors)
            assert r not in rooms
            rooms.add(r)
        while rooms and queue and queue[0][0]<=t:
            _,k=queue.popleft();v=visits[k]
            r=min(rooms);rooms.remove(r)
            clear=t+v[3];leave=clear+max(v[4:6])
            v[1:6]=[t,r,clear,leave,None]
            heappush(pending,(leave,k))
        if pending and pending[0][0]<=t:
            start=clean_at(max(crew,pending[0][0]))
            if start<=t:
                _,k=heappop(pending)
                crew=start+45;clean_count+=1
                visits[k][5:7]=[start,crew];heappush(posts,(crew,k))
        if terminal>t:continue
        day,m=divmod(t-begin,1440)
        if 480<=m<720:limit=720
        elif 750<=m<960:limit=960
        elif day<3 and plan[day]=='W' and 960+delay<=m<1200:limit=1200
        else:continue
        if posts and posts[0][0]<=t:
            _,k=heappop(posts)
            terminal=t+15;visits[k][7]=terminal
            heappush(doors,(terminal,visits[k][2]))
            heappush(audits,(terminal,k));post_count+=1
        elif audits and audits[0][0]<=t and m+30<=limit:
            _,k=heappop(audits)
            terminal=t+30;visits[k][8]=terminal;audit_count+=1
        else:continue
        if m>=960:used[day]+=terminal-t
    if queue or pending or posts or audits or terminal>begin+WEEK:
        raise RuntimeError('uncleared week')
    assert not doors and len(rooms)==8
    assert all(v[0]<=v[1]<=v[3]<=v[4]<=v[5]==v[6]-45<=v[7]-60<=v[8]-90 for v in visits.values())
    assert post_count+sum(v[7]!=None for v in hist.values())==len(visits)
    assert audit_count+sum(v[8]!=None for v in hist.values())==len(visits)
    assert clean_count+sum(v[6]!=None for v in hist.values())==len(visits)
    assert all(0<=a<=int(d=='W')*(240-delay) for a,d in zip(used,plan))
    waits=[visits[k][1]-visits[k][0] for k in new]
    return dict(wait=sum(waits),long=sum(x>60 for x in waits),maximum=max(waits,default=0),
        inherited=sum(visits[k][1]-begin for k,v in hist.items() if v[1] is None),
        clean=clean_count,post=post_count,audit=audit_count,last=max(v[8] for v in visits.values())-begin,
        mon=used[0],tue=used[1],wed=used[2]),visits

def transition(week,backlog,assigned):
    w,base,cover,needed=week
    hours=base-cover-8+assigned*4
    if hours<0:return None
    queue=backlog+tuple((w,j+1) for j in range(needed))
    return queue[:hours//4],queue[hours//4:],hours%4,max(0,(hours//4)-len(queue))

def optimize(weeks,scores,cap):
    # Future actions depend only on the residual ordered queue and week.
    states={(): (0,0,0,())}
    for week in weeks:
        w=week[0];nxt={}
        for backlog,(cost,age,num,path) in states.items():
            for plan in PATTERNS:
                status=transition(week,backlog,plan.count('A'))
                if not status:continue
                remain=status[1]
                if remain and w-remain[0][0]>=cap:continue
                entry=(cost+scores[w,plan],age+len(remain),num+plan.count('W'),path+(plan,))
                if remain not in nxt or entry<nxt[remain]:nxt[remain]=entry
        states=nxt
    return states.get(())

def calendar(weeks,plans):
    if len(plans)!=len(weeks):raise ValueError('length')
    back=();rows=[];blocks=[]
    for week,p in zip(weeks,plans):
        if p not in PATTERNS:raise ValueError('roles')
        w,base,cover,request=week
        use=transition(week,back,p.count('A'))
        if use is None:raise ValueError('unfunded teaching or coverage')
        done,back,fragment,idle=use
        gap=max(0,cover+8-base)
        assert base+12==cover+8+4*(len(done)+idle+p.count('W'))+fragment
        jobs=['coverage']*(gap//4)+[f'R{a:02}.{b}' for a,b in done[max(0,base-cover-8)//4:]]
        jobs+=['idle']*(p.count('A')-len(jobs))
        duty=[jobs.pop(0) if x=='A' else 'ward' for x in p]
        assert not jobs and gap%4==0
        rows.append(dict(week=w,plan=p,base_h=base,coverage_h=cover,teaching_h=8,ward_h=4*p.count('W'),
            required=request,done=len(done),open=len(back),oldest=0 if not back else w-back[0][0]+1,
            idle_blocks=idle,fragment_h=fragment,mon=duty[0],tue=duty[1],wed=duty[2]))
        for a,b in done:blocks.append(dict(request=f'R{a:02}.{b}',week=a,finish=w,delay=w-a))
    for a,b in back:blocks.append(dict(request=f'R{a:02}.{b}',week=a,finish='',delay=''))
    assert len(blocks)==sum(x[-1] for x in weeks)
    return rows,blocks

def fixed(weeks,mode):
    plans=[];back=()
    for wk in weeks:
        options=[(n,transition(wk,back,n)) for n in range(4) if transition(wk,back,n)]
        if mode=='clear':n,(_,back,*_)=min(options,key=lambda a:(len(a[1][1]),a[0]))
        elif mode=='ward':n,(_,back,*_)=options[0]
        elif mode=='academic':n,(_,back,*_)=options[-1]
        else:raise ValueError(mode)
        plans.append('A'*n+'W'*(3-n))
    return tuple(plans)

def train(out):
    weeks,old=inputs()
    out.mkdir()
    scores=Counter()
    rows=[]
    for q in range(64):
        for w,*_ in weeks:
            new=demand(q,w,12)
            for plan in PATTERNS:
                metrics,_=ward(w,old if w==1 else {},new,plan)
                rows.append(dict(q=q,week=w,plan=plan,**metrics))
                scores[w,plan]+=metrics['wait']
    dump(out/'weeks.csv',rows)
    choices={m:fixed(weeks,m) for m in ('academic','ward','clear')}
    for cap in (0,1,2,12):
        result=optimize(weeks,scores,cap)
        choices['limit'+str(cap)]=result[-1] if result else ()
    picks=[];records=[];jobs=[]
    for m,path in choices.items():
        if not path:
            picks.append(dict(rule=m,status='infeasible',calendar='',wait='',block_weeks='',outstanding='',ward_shifts=''))
            continue
        roster,requests=calendar(weeks,path)
        records.extend(dict(rule=m,**r) for r in roster)
        jobs.extend(dict(rule=m,**r) for r in requests)
        picks.append(dict(rule=m,status='scored',calendar=' '.join(path),
                   wait=sum(scores[w,p] for w,p in enumerate(path,1)),block_weeks=sum(r['open'] for r in roster),
                   outstanding=roster[-1]['open'],ward_shifts=sum(p.count('W') for p in path)))
    dump(out/'decisions.csv',picks);dump(out/'calendars.csv',records);dump(out/'requests.csv',jobs)

if __name__=='__main__':train(Path(sys.argv[1]))
