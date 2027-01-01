"""Read-only EX-01 verification and a deliberate pairing fault on fictional visits."""
import argparse
import csv
from collections import defaultdict, namedtuple
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from heapq import heappop, heappush
from io import StringIO
import json
from math import sqrt
from pathlib import Path
from statistics import fmean, stdev

ROOT = Path(__file__).resolve().parent
ORIG = ROOT.parents[2] / 'projects' / 'EX-01'
Q = 10**16
Arrival = namedtuple('Arrival','arrival visit intake observation')
Transfer = namedtuple('Transfer','end visit start desk source')
PLANS = ('base','intake','bay','reset')
COMPARE = ('bay','reset')
MODELS = ('split','linked')


def read(p):
    with p.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def load():
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        h, name = line.split('  ',1)
        if sha256((ROOT/name).read_bytes()).hexdigest()!=h:
            raise ValueError('Input changed: '+name)
    config = json.loads((ORIG/'assumptions.json').read_text())
    days=defaultdict(list)
    for r in read(ORIG/'arrivals.csv'):
        arr,desk,service=[Decimal(r[k])*Q for k in ('arrival','intake','observation')]
        if not all(v==int(v) for v in (arr,desk,service)) or min(desk,service)<=0 or arr<0:
            raise ValueError('Invalid time')
        days[r['demand'],int(r['day'])].append(Arrival(int(arr),int(r['visit']),int(desk),int(service)))
    return config, days


def transfer(visits, desks):
    if len({r.visit for r in visits})!=len(visits):
        raise ValueError('Duplicate visit within demand and day')
    free=[(0,i+1) for i in range(desks)]
    rows=[]
    for r in sorted(visits):
        t,i=heappop(free)
        start=max(t,r.arrival)
        rows.append(Transfer(start+r.intake,r.visit,start,i,r))
        heappush(free,(start+r.intake,i))
    return sorted(rows)


def pairings(ordered):
    right=[r.source for r in ordered]
    wrong=sorted(right)
    if sorted(r.observation for r in wrong)!=sorted(r.observation for r in right):
        raise ValueError('Service mismatch')
    return right,wrong


def counts(config,plan):
    roster=[config['roles'][r]['count']+int(plan==r) for r in PLANS[1:]]
    pay=sum(n*config['roles'][r]['shift_usd'] for n,r in zip(roster,PLANS[1:]))
    return (*roster,pay)


def replay(order,services,config,plan,model,turn,detail=False):
    desks,b,w,pay=counts(config,plan)
    room=[(0,i+1) for i in range(b)]
    staff=[(0,i+1) for i in range(w)]
    total=late=last=0
    close=Q*config['planned_end_min']
    trace={}
    ticks=[]
    # Equal resets make readiness order nondecreasing in release order.
    def release():
        depart,j=heappop(room)
        if depart==0:
            return 0,j
        if model=='linked':
            free,worker=heappop(staff)
            start=max(free,depart)
            heappush(staff,(start+turn,worker))
        else:
            start,worker=depart,'parallel'
        if detail:
            ticks.extend([(start,1),(start+turn,-1)])
            trace[j]['worker']=worker
            trace[j]['reset_start']=start/Q
            trace[j]['ready']=(start+turn)/Q
        return start+turn,j
    ledger=[]
    for r,s in zip(order,services):
        free,j=release()
        begin=max(r.end,free)
        depart=begin+s.observation
        heappush(room,(depart,j))
        wait=r.start-r.source.arrival+begin-r.end
        total+=wait
        late+=depart>close
        if detail:
            trace[j]=dict(visit=r.visit,source=s.visit,arrival=r.source.arrival/Q,desk=r.desk,
                          intake_start=r.start/Q,intake_end=r.end/Q,bay=j,bay_start=begin/Q,
                          departure=depart/Q,wait_min=wait/Q)
            ledger.append(trace[j])
    while room:
        last=max(last,release()[0])
    n=len(order)
    if len(services)!=n or len(set(r.visit for r in services))!=n:
        raise ValueError('Unbalanced episode count')
    out=dict(wait_min=total/(Q*n),remaining=late,overrun_min=max(0,last-close)/Q)
    if detail:
        peak=active=0
        for t,z in sorted(ticks):
            active+=z
            peak=max(peak,active)
        out.update(visits=n,done=n-late,peak_resets=peak,short_day=int(peak>w),
                   payroll_usd=pay,tracked_usd=pay+config['kit_usd']*n,visit_gap=0,cost_gap_usd=0)
        return out,ledger
    return out


def compare_row(record,calc):
    for k,x in calc.items():
        if k=='source':
            if x!=int(record['visit']):
                raise ValueError('Unexpected source')
        elif isinstance(x,float):
            if abs(float(record[k])-x)>1e-6:
                raise ValueError((k,record[k],x,record))
        elif record[k]!=str(x):
            raise ValueError((k,record[k],x,record))


def controls(cfg,days):
    pilot=ORIG/'results'
    simulated=defaultdict(list)
    samples={}
    key=lambda r:(r['demand'],int(r['reset_min']),r['model'],r['plan'])
    for r in read(pilot/'daily.csv'):
        d,m,model,p=k=key(r)
        day=int(r['day'])
        timeline=transfer(days[d,day],counts(cfg,p)[0])
        result,ledger=replay(timeline,pairings(timeline)[0],cfg,p,model,m*Q,True)
        compare_row(r,result)
        simulated[k].append(result)
        if day==1 and m==15 and p in COMPARE:
            for x in ledger:
                samples[k,x['visit']]=x
    matched=0
    for r in read(pilot/'ledger.csv'):
        compare_row(r,samples.pop((key(r),int(r['visit']))))
        matched+=1
    if samples:
        raise ValueError('Untraced episodes')
    ranked=defaultdict(list)
    for r in read(pilot/'summary.csv'):
        d,m,model,p=k=key(r)
        rows=simulated[k]
        pay=counts(cfg,p)[3]
        calc={f:fmean(x[f] for x in rows) for f in ('wait_min','remaining','overrun_min','tracked_usd')}
        calc.update(days=len(rows),payroll_usd=pay,eligible=int(pay<=cfg['payroll_cap_usd']),
                    conflict_days=sum(x['short_day'] for x in rows))
        compare_row(r,calc)
        if calc['eligible']:
            ranked[d,m,model].append((calc['wait_min'],pay,p))
    decisions=[]
    for r in read(pilot/'decisions.csv'):
        d,m=r['demand'],int(r['reset_min'])
        a,b=[min(ranked[d,m,model])[2] for model in MODELS]
        gains=[x['wait_min']-y['wait_min'] for x,y in
               zip(simulated[d,m,'linked',a],simulated[d,m,'linked',b])]
        calc=dict(split_pick=a,linked_pick=b,saved_min=fmean(gains),paired_se=stdev(gains)/sqrt(len(gains)),
                  lower_days=sum(x>1e-7 for x in gains),higher_days=sum(x<-1e-7 for x in gains))
        compare_row(r,calc)
        decisions.append(dict(demand=d,reset_min=m,**calc))
    return decisions,[dict(trace=matched,daily=sum(map(len,simulated.values())),
                           summary=len(simulated),decisions=len(decisions))]


def strict_flip(x,y):
    return min(x,y)<-1e-6 and max(x,y)>1e-6


def challenge(cfg,days):
    gaps=defaultdict(list)
    pair_rows=[]
    swaps=[]
    daily=[]
    trace=[]
    for (d,day),visits in sorted(days.items()):
        order=transfer(visits,2)
        correct,wrong=pairings(order)
        pos={r.visit:i for i,r in enumerate(correct)}
        moved=sum(a.visit!=b.visit for a,b in zip(correct,wrong))
        for rank,(a,b) in enumerate(zip(correct,wrong),1):
            pair_rows.append(dict(demand=d,day=day,transfer_position=rank,visit=a.visit,
                                  arrival_order_source=b.visit,wrong=int(a.visit!=b.visit)))
        for model in MODELS:
            for q in range(40,81):
                m=q/4
                vals=[]
                for name,stream in [('key',correct),('position',wrong)]:
                    pair={}
                    for p in COMPARE:
                        if (d,day,model,m)==('usual',1,'linked',15):
                            pair[p],details=replay(order,stream,cfg,p,model,q*Q//4,True)
                            trace.extend(dict(pairing=name,plan=p,**t) for t in details)
                        else:
                            pair[p]=replay(order,stream,cfg,p,model,q*Q//4)
                    vals.append([pair['bay'][k]-pair['reset'][k] for k in
                                 ('wait_min','remaining','overrun_min')])
                keyed,ranked=vals
                x,y=keyed[0],ranked[0]
                gaps[d,model,q].append((*keyed,*ranked))
                if q in (40,60,80):
                    daily.append(dict(demand=d,model=model,reset_min=int(m),day=day,n=len(visits),
                        wrong_sources=moved,key_gap=x,position_gap=y,change=y-x,opposite=int(strict_flip(x,y)),
                        key_remaining_gap=keyed[1],position_remaining_gap=ranked[1],
                        key_overrun_gap=keyed[2],position_overrun_gap=ranked[2]))
                if model=='linked' and q==60:
                    for i,(u,v) in enumerate(zip(wrong,wrong[1:]),1):
                        a,b=pos[u.visit],pos[v.visit]
                        if a<b:
                            continue
                        single=correct.copy()
                        single[a],single[b]=single[b],single[a]
                        left,right=[replay(order,single,cfg,p,model,15*Q)['wait_min'] for p in COMPARE]
                        diff=left-right
                        swaps.append(dict(demand=d,day=day,position=i,earlier=u.visit,later=v.visit,
                                          key_gap=x,swapped_gap=diff,change=diff-x,opposite=int(strict_flip(x,diff))))
    results=[]
    for (d,model,q),v in sorted(gaps.items()):
        x,n,a,y,z,b=map(fmean,zip(*v))
        choice=lambda g:'bay' if g<0 else 'reset'
        results.append(dict(demand=d,model=model,reset_min=q/4,days=len(v),
            key_gap=x,position_gap=y,change=y-x,key_pick=choice(x),position_pick=choice(y),
            different=int(choice(x)!=choice(y)),opposite_days=sum(strict_flip(r[0],r[3]) for r in v),
            max_abs_day_change=max(abs(r[0]-r[3]) for r in v),
            key_remaining_gap=n,position_remaining_gap=z,key_overrun_gap=a,position_overrun_gap=b))
    return dict(decisions=results,days=daily,links=pair_rows,single=swaps,trace=trace)


def printed():
    # Read only isolated reported values to check arithmetic. No external model fitted.
    out=[]
    def add(source,detail,number,unit):
        out.append(dict(source=source,metric=detail,value=float(number),unit=unit))
    for name,early,late,total_distance,component_distance in [
        ('ED',8,24,(-770+400),(-930+480)),('POST',39,55,(-62+260),(-880+490))]:
        add('Tan','43_mean_minus_observed_'+name,Fraction(early)-Fraction(372,10),'min')
        add('Tan','34_minus_43_mean_'+name,late-early,'min')
        add('Tan','34_minus_43_total_D_'+name,Fraction(total_distance,1000),'distance')
        add('Tan','34_minus_43_wait_D_'+name,Fraction(component_distance,1000),'distance')
    add('Tan','43_POST_wait_D_minus_total_D',Fraction(880-62,1000),'distance')
    add('Clark','reported_matched_share',Fraction(775018*100,958057),'percent')
    add('Clark','pooled_available_minus_missing_minus_matched',958057-169222-775018,'records')
    add('Clark','Alpha_available_minus_missing_minus_matched',76932-38782-69339,'records')
    add('Clark','text_subtotals_minus_matched',790397+167660-775018,'records')
    for name,base,scenario in [('wait',605,151),('ED_stay',2846,2392)]:
        add('Hassanzadeh',name+'_reduction',Fraction(base-scenario,10),'min')
        add('Hassanzadeh',name+'_reduction_relative',Fraction((base-scenario)*100,base),'percent')
    return out


def tables():
    cfg,days=load()
    picks,counts_ok=controls(cfg,days)
    return dict(controls=counts_ok,original=picks,external=printed(),**challenge(cfg,days))


def render(rows):
    f=StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k:format(v,'.6f') if type(v) is float else v for k,v in r.items()})
    return f.getvalue().encode('utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--new',type=Path,help='Create fresh output folder')
    args=parser.parse_args()
    data=tables()
    if args.new:
        args.new.mkdir(exist_ok=False)
    for name,rows in data.items():
        path=(args.new or ROOT/'results')/(name+'.csv')
        if args.new:
            path.write_bytes(render(rows))
        elif path.read_bytes()!=render(rows):
            raise ValueError('Regeneration differs in '+name)
        print(name,len(rows))
