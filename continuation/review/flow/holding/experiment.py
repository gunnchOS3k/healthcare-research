"""Finite waiting capacity after intake. Times in minutes. No person data."""
import csv,sys,hashlib,math,statistics as st,random,heapq
from collections import namedtuple
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'validation'))
import opening as history
CELLS=history.CELLS
DAYS=range(1,901)
ARMS={'desk':(3,6),'bay':(2,7)}
LIMITS=['open',0,1,2,4]
Z=st.NormalDist().inv_cdf(1-.05/144)
Trace=namedtuple('Trace','ident arrival start finish free enter depart reset')
Daily=namedtuple('Daily','mean tail intake held between over out active desk_min bay_min')
def draws(day,rate,shape,scale):
    count,time,duration,observation=(random.Random(140602700+4*day+j).random for j in range(4))
    requests=[]
    for a,b,x in [(0,120,4),(120,360,6),(360,480,4)]:
        target=math.exp(-x*rate*(b-a)/60);v=count();times=[]
        while v>target:
            times.append(a+(b-a)*time());v*=count()
        for arrival in sorted(times):
            t=12+duration()*12;u=observation()
            requests.append((arrival,t,scale*((30+60*u) if shape=='uniform' else (40 if u<.8 else 140))))
    return requests
def simulate(rows,desks,bays,places):
    if min(desks,bays)<1 or (places!='open' and (not isinstance(places,int) or places<0)):raise ValueError('capacity')
    if any(b[0]<a[0] for a,b in zip(rows,rows[1:])):raise ValueError('arrival order')
    # The j-th intake completion can enter an area with B places once
    # completion j-B has reached a bay. The release times are nondecreasing.
    pending=[];available=[0.0]*bays
    result=[];moved=[];next_id=0
    def issue(at):
        nonlocal next_id
        v=next_id;next_id+=1
        t,job,stay=rows[v]
        if min(job,stay)<=0 or t<0:raise ValueError('clock')
        start=max(t,at)
        heapq.heappush(pending,(start+job,v,t,start,stay))
    for _ in range(min(desks,len(rows))):issue(0.)
    while pending:
        finish,i,t,start,stay=heapq.heappop(pending)
        enter=max(available[0],finish)
        leave=enter+stay
        heapq.heapreplace(available,leave+10)
        moved.append(enter)
        free=finish if places=='open' or len(moved)<=places else max(finish,moved[-1-places])
        assert t<=start<finish<=free<=enter<leave
        if result:assert free>=result[-1].free and enter>=result[-1].enter
        result.append(Trace(i,t,start,finish,free,enter,leave,leave+10))
        if next_id<len(rows):issue(free)
    return result

def summarize(events):
    n=len(events) or 1
    avg=lambda numbers:math.fsum(numbers)/n
    front=avg(r.start-r.arrival for r in events)
    hold=avg(r.free-r.finish for r in events)
    between=avg(r.enter-r.free for r in events)
    waits=[(r.start-r.arrival)+(r.enter-r.finish) for r in events]
    assert math.isclose(avg(waits),front+hold+between,abs_tol=1e-10)
    before=sum(r.depart<=600 for r in events)
    over=max(0,max((r.reset for r in events),default=0)-600)
    return Daily(avg(waits),100*sum(w>60 for w in waits)/n,front,hold,between,over,before,len(events)-before,
                 math.fsum(r.free-r.start for r in events),math.fsum(r.reset-r.enter for r in events))
def verify():
    for line in (D/'input.sha256').read_text().splitlines():
        h,f=line.split('  ',1)
        if hashlib.sha256((D/f).read_bytes()).hexdigest()!=h:raise ValueError(f)
    control={}
    with (D.parent/'validation/results/daily.csv').open() as f:
        for row in csv.DictReader(f):
            if row['occupied']=='0' and row['rush']=='0':
                c=(float(row['rate']),row['shape'],float(row['scale']))
                control[c,int(row['day'])]=row
    assert len(control)==3600
    for c in CELLS:
        worst=0
        for d in DAYS:
            row=control[c,d];rows=history.holdout(d,*c)
            desk,bay=(summarize(simulate(rows,*a,'open')) for a in ARMS.values())
            assert int(row['visits'])==len(rows)
            for field,v in zip(['diff_min','diff_pp','desk_over_min','bay_over_min'],[bay.mean-desk.mean,bay.tail-desk.tail,desk.over,bay.over]):
                worst=max(worst,abs(v-float(row[field])))
        assert worst<1e-9
        yield (*c,len(DAYS),worst)

def band(values):
    x=st.mean(values);se=st.stdev(values)/math.sqrt(len(values))
    return x,se,x-Z*se,x+Z*se
def write(path,header,rows):
    with path.open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
def run(out):
    out.mkdir(exist_ok=True)
    write(out/'controls.csv','rate shape scale days max_abs_error',verify())
    axes='rate shape scale places'
    stats='diff_min se_min lo_min hi_min diff_pp se_pp lo_pp hi_pp'
    daily=[];summary=[];compare=[];sample=[]
    for cell in CELLS:
        days=[draws(d,*cell) for d in DAYS]
        for k in LIMITS:
            arms={name:[] for name in ARMS}
            for d,rows in enumerate(days,1):
                for name,a in ARMS.items():
                    trace=simulate(rows,*a,k)
                    assert sorted(r.ident for r in trace)==list(range(len(rows)))
                    y=summarize(trace)
                    assert y.out+y.active==len(rows)
                    arms[name].append(y)
                    daily.append((*cell,k,d,name,len(rows),*y))
                    if cell==CELLS[1] and d==1:sample.extend((k,name,*x) for x in trace)
            d,b=arms.values()
            minutes=[j.mean-i.mean for i,j in zip(d,b)];tail=[j.tail-i.tail for i,j in zip(d,b)]
            bm=band(minutes);bt=band(tail)
            decision,warn=history.screen(bm,bt)
            components=[st.mean(getattr(j,m)-getattr(i,m) for i,j in zip(d,b)) for m in ['intake','held','between','over']]
            summary.append((*cell,k,*bm,*bt,decision,warn,*components,st.mean(i.mean for i in d),st.mean(i.mean for i in b)))
            if k=='open':baseline=minutes,tail
            else:compare.append((*cell,k,*band([i-j for i,j in zip(minutes,baseline[0])]),*band([i-j for i,j in zip(tail,baseline[1])])))
    write(out/'days.csv',axes+' day arm visits '+' '.join(Daily._fields),daily)
    write(out/'levels.csv',axes+' '+stats+' decision adverse_tail intake_min held_min between_min over_min desk_wait bay_wait',summary)
    write(out/'changes.csv',axes+' '+stats,compare)
    write(out/'trace.csv','places arm '+' '.join(Trace._fields),sample)
if __name__=='__main__':run(Path(sys.argv[1]))
