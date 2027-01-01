"""One-role queues under equal coverage. Synthetic checks only."""
import csv
from fractions import Fraction
from itertools import product
from pathlib import Path
import hashlib
import sys

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'relief_roster'/'results'
ARR=ROOT.parents[2]/'projects'/'HW-02'/'arrivals.csv'
METHODS=('split','whole','fit')
CORE=('arrivals','new_min','completed','deferred','paid_min','break_min','worked_min','idle_min','pay_usd')
EXTRAS=('waiting_idle_min','bypasses')
TOTALS=CORE+('closing','closing_min')+EXTRAS

def read(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))

def ensure(condition,note):
    if not condition:
        raise ValueError(note)

def external():
    # Liao, Chu and Ho 2022, section 4.2. Minutes scaled to thousandths for rounding.
    data=[]
    for label,a,b,published in [('queue_2',7020,8820,'20.4'),('stay',67210,32560,'51.55')]:
        for name in ('measured','predicted','larger'):
            def pct(x,y):
                den={'measured':x,'predicted':y,'larger':max(x,y)}[name]
                return Fraction(100*abs(x-y),den)
            estimates=[pct(a+i,b+j) for i,j in product((-5,5),repeat=2)]
            step=Fraction(1,2*10**len(published.split('.')[1]))
            target=Fraction(published)
            data.append(dict(measure=label,reference=name,published_pct=published,
                calculated_pct=f'{float(pct(a,b)):.5f}',min_pct=f'{float(min(estimates)):.5f}',
                max_pct=f'{float(max(estimates)):.5f}',
                compatible=int(min(estimates)<target+step and max(estimates)>target-step)))
    return data

def worker_spans(starts,pause):
    boundary=(pause-1)*12
    # Each element represents consecutive five-minute slots for a single position.
    intervals=[[(0,boundary),(boundary+6,144)]]+[[((i-1)*12,(i+3)*12)] for i in starts]
    ensure(any(i<=pause<i+4 for i in starts),'coverage')
    return [[max([b-t for a,b in intervals_i if a<=t<b] or [0]) for intervals_i in intervals]
            for t in range(144)]

def day(q,spans,counts,role,service,method):
    entering=len(q)
    carry=sum(q)*5
    arrivals=sum(counts)
    paid=960 if role=='RN' else 1200
    idx=added=work=deferred=blocked=bypassed=0
    running={}
    for t,durations in enumerate(spans):
        if t%12==0:
            for _ in range(counts[t//12]):
                length=3 if service=='fixed' else (2+idx%3)
                idx+=1
                q.append(length)
                added+=length*5
        if method=='split':
            size=sum(x>0 for x in durations)
            active=min(size,len(q))
            q[:active]=[v-1 for v in q[:active] if v>1]
            work+=active*5
        else:
            idle={worker:span for worker,span in enumerate(durations) if span>0 and worker not in running}
            while idle and q:
                longest=max(idle.values())
                pos=0
                if method=='fit':
                    pos=next((i for i,n in enumerate(q) if n<=longest),len(q))
                if pos==len(q) or q[pos]>longest:
                    break
                bypassed+=int(pos>0)
                length=q.pop(pos)
                worker=min((span,w) for w,span in idle.items() if span>=length)[1]
                del idle[worker]
                running[worker]=length
            if q:
                blocked+=5*len(idle)
            work+=5*len(running)
            for worker in list(running):
                ensure(durations[worker]>=running[worker],'task interrupted')
                running[worker]-=1
                if not running[worker]:
                    del running[worker]
        if t%12==11:
            deferred+=len(q)+len(running)
    remaining=5*sum(q)
    ensure(not running and carry+added==remaining+work,'work conservation')
    ensure(0<=blocked<=paid-30-work,'idle')
    return dict(entering=entering,carry_min=carry,arrivals=arrivals,new_min=added,
                completed=entering+arrivals-len(q),deferred=deferred,closing=len(q),closing_min=remaining,
                paid_min=paid,break_min=30,worked_min=work,idle_min=paid-30-work,pay_usd=640 if role=='RN' else 400,
                waiting_idle_min=blocked,bypasses=bypassed)

def scenario(volume,template,period,wave,service,method):
    row=dict(period=period,wave=wave,service=service,method=method,rule=template['rule'],template=template['template'])
    r,p1,p2,rb,pb=map(int,template['template'].split('-'))
    ensure(rb!=pb and (r,p1,p2,rb,pb)==tuple(int(template[c]) for c in
      ['rn_start','pct_start_1','pct_start_2','rn_break','pct_break']),'template')
    daily=[]
    groups=[]
    scores={}
    for dept,role in product(('West','East'),('RN','PCT')):
        positions,pause=([r],rb) if role=='RN' else ([p1,p2],pb)
        cont=worker_spans(positions,pause)
        queue=[]
        prefix=dict(**row,department=dept,role=role)
        for d in (range(1,8) if period=='first' else range(8,15)):
            counts=[int(volume[dept,d,h][role])+2*int(wave=='late' and h>=11) for h in range(1,13)]
            one=day(queue,cont,counts,role,service,method)
            daily.append(dict(**prefix,day=d,**one))
        total={k:sum(x[k] for x in daily[-7:]) for k in CORE+EXTRAS}
        total.update(closing=one['closing'],closing_min=one['closing_min'])
        score=Fraction(total['deferred'],total['arrivals'])
        scores[dept+' '+role]=score
        groups.append(dict(**prefix,**total,ratio=f'{float(score):.6f}'))
    combined={k:sum(g[k] for g in groups) for k in TOTALS}
    ensure((combined['paid_min'],combined['break_min'],combined['pay_usd'])==(30240,840,14560),'fixed roster')
    worst=max(scores,key=scores.get)
    return daily,groups,dict(**row,**combined,pooled_ratio=f"{combined['deferred']/combined['arrivals']:.6f}",
                           worst_ratio=f'{float(scores[worst]):.6f}',worst_group=worst)

def reconcile(name,calculated):
    old=read(BASE/(name+'.csv'))
    columns=tuple(old[0])
    def ordered(items):
        return sorted(tuple(str(r[k]) for k in columns) for r in items)
    new=[r for r in calculated if r['method']=='split']
    ensure(ordered(old)==ordered(new),name)
    return dict(control=name,records=len(old),fields=len(columns),matches=len(new))

def compute():
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        sha,name=line.split('  ',1)
        ensure(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha,name)
    volume={(x['department'],int(x['day']),int(x['hour'])):x for x in read(ARR)}
    ensure(len(volume)==336,'arrivals')
    daily,groups,totals,contrasts=[],[],[],[]
    for period,wave,service,method in product(('first','second'),('usual','late'),('cycle','fixed'),METHODS):
        plans={}
        for plan in read(BASE/'choices.csv'):
            days,by_group,s=scenario(volume,plan,period,wave,service,method)
            daily+=days
            groups+=by_group
            totals.append(s)
            plans[plan['rule']]=s
        a,b=plans['aggregate'],plans['group']
        contrast=dict(period=period,wave=wave,service=service,method=method)
        for m in ('deferred','completed','closing_min','waiting_idle_min','bypasses'):
            contrast[m+'_6']=a[m]
            contrast[m+'_5']=b[m]
            contrast[m+'_change']=b[m]-a[m]
        for index in (0,2):
            x,y=groups[-12+index],groups[-8+index]
            ensure(x['role']==y['role']=='RN' and x['rule']=='aggregate' and y['rule']=='group','comparison')
            contrast[x['department'].lower()+'_rn_change']=y['deferred']-x['deferred']
        contrasts.append(contrast)
    output=dict(daily=daily,groups=groups,totals=totals)
    checks=[reconcile(name,rows) for name,rows in output.items()]
    return dict(**output,controls=checks,comparison=contrasts,external=external())

def build(dest):
    data=compute()
    dest.mkdir(exist_ok=True,parents=True)
    for name,items in data.items():
        with (dest/(name+'.csv')).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(items[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(items)
    return {k:len(v) for k,v in data.items()}

if __name__=='__main__':
    print(build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results'))
