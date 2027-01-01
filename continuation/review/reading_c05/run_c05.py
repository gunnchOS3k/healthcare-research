"""Read only private synthetic inputs, generate sensitivity tables under the requested folder."""
from collections import Counter,defaultdict,namedtuple
from itertools import combinations,groupby,product
from functools import lru_cache
from pathlib import Path
import csv,sys,hashlib

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
PREV=BASE.parent/'workplace_tasks/results'
MOTION=ROOT/'movement'
SRC=MOTION/'WR-05/inputs'
Plan=namedtuple('Plan','swaps longest active remaining sched review first1 last1 first2 last2')
def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))
def verify(check,label):
    if not check:
        raise ValueError(label)
def before():
    for row in (BASE/'inputs.sha256').read_text().splitlines():
        code,filename=row.split('  ',1)
        verify(hashlib.sha256((BASE/filename).read_bytes()).hexdigest()==code,filename)

def events(signal,step,width,offset):
    # Group by file index, then split over-threshold runs.
    for _,times in groupby(range(len(signal)),lambda i:(i-offset)//width):
        previous=None
        for high,run in groupby(times,lambda i:signal[i]>.5):
            if high:
                peak=max(run,key=signal.__getitem__)
                if previous is None or peak-previous>=step:
                    yield peak
                    previous=peak

def motion():
    signals=defaultdict(list)
    for r in read(SRC/'signals.csv'):
        trace=signals[r['trace']]
        verify(len(trace)==int(r['sample']),'order')
        trace.append(float(r['value']))
    # Freeze detections before joining any labels.
    configs=read(PREV/'WR-05.csv')
    detected={}
    for r in configs:
        pace,pause,d,w,start=list(r.values())[:5]
        for task in 'AB':
            trace='-'.join((pace,pause,task))
            k=trace,d,w,start
            verify(k not in detected,k)
            detected[k]=list(events(signals[trace],round(float(d)*20),20*int(w),int(start)))
    labels=read(SRC/'labels.csv')
    spans={}
    for r in labels:
        k=r['trace']
        pace,pause,task=k.split('-')
        period={('fixed','A'):[20],('fixed','B'):[10],('vary','A'):[10,30],('vary','B'):[8,12]}[pace,task]
        for j in range(int(r['truth'])):
            n=period[j%len(period)]
            start=sum(period)*(j//len(period))+sum(period[:j%len(period)])
            if task=='B' and int(pause) and start>=400:
                start+=400
            spans[k,j+1]=(start,start+n)
        verify(len(signals[k])==int(r['samples'])==1200 and spans[k,j+1][1]==1200,k)
    intervals=read(PREV/'event_labels.csv')
    verify(spans=={(r['trace'],int(r['event'])):(int(r['start']),int(r['stop_exclusive']))
                    for r in intervals},'interval labels')
    errors={tuple(r.values())[:6]:list(map(int,list(r.values())[6:])) for r in read(PREV/'errors.csv')}
    truth={r['trace']:int(r['truth']) for r in labels}
    original={r['setting']:list(map(int,list(r.values())[1:])) for r in read(MOTION/'results/WR-05.csv')}
    verify(read(MOTION/'results/WR-05.csv')==read(ROOT/'labs/WR-05/comparison.csv'),'lab copy')
    peaks=defaultdict(list)
    for r in read(MOTION/'results/peaks.csv'):
        peaks[r['setting'],r['trace']].append(int(r['accepted_sample']))
    weights={}
    for r in configs:
        config=tuple(r.values())[:5]
        pace,pause,d,w,start=config
        setting='-'.join(config[:3])
        counts=[]
        lost=extra=quiet=0
        for t in 'AB':
            k='-'.join((pace,pause,t))
            hits=detected[k,d,w,start]
            n=truth[k]
            frequencies=[sum(a<=h<b for h in hits) for a,b in (spans[k,i] for i in range(1,n+1))]
            m=frequencies.count(0)
            x=sum(max(0,v-1) for v in frequencies)
            q=len(hits)-sum(frequencies)
            verify(errors.pop(config+(k,))==[n,len(hits),m,x,q],(k,config))
            if w=='60':
                verify(peaks.pop((setting,k))==hits,k)
            lost+=m
            extra+=x
            quiet+=q
            counts.append((n,len(hits)))
        (a,x),(b,y)=counts
        weights[config]=(a,b,x,y)
        info=[a,b,x,y,abs(a-x)+abs(b-y)]
        order=[int((a-b)*(x-y)<0),int(x==y)]
        verify(info+[lost,extra,quiet]+order==list(map(int,list(r.values())[5:])),config)
        if w=='60':
            verify(original.pop(setting)==info+order,setting)
    verify(not original and not errors and not peaks,'extra previous rows')
    return weights,[('original decisions and lab',12),('accepted sample records',sum(len(v) for k,v in detected.items() if k[2]=='60')),
                   ('interval labels',len(spans)),('window decisions',len(configs)),('task scores',len(detected))]

def swaps(blocks,n):
    # Consider all subsets of productive change points, accepting 14 assignments each.
    for where in combinations(range(1,28),n):
        edges=(0,)+where+(28,)
        if sum(b-a for a,b in zip(edges[::2],edges[1::2]))==14:
            yield tuple(blocks[i] for i in where)

def shift(work,changes,cost,save=False):
    person=1
    job=review=planned=actual=pos=longest=active=0
    logged=[0]*4
    rows=[]
    for block,pause,arrive,check in work:
        change=int(block in changes)
        if change:
            person=3-person
        if change or pause:
            planned=actual=0
        effective=0 if pause else 15-cost*change
        pos+=1-pause
        planned+=effective
        job+=arrive
        review+=check
        used=min(effective,job)
        done=min(effective,review)
        actual+=used
        job-=used
        review-=done
        longest=max(longest,planned)
        active=max(active,actual)
        logged[(person-1)*2+int(pos>14)]+=used
        if save:
            rows.append([block,0 if pause else person,change,effective,planned,used,done,job,review,actual,pos])
        if used<effective:
            actual=0
    return Plan(changes,longest,active,job+review,job,review,*logged),rows

def halves(s,order):
    return ((s.first1,s.last1,s.first2,s.last2) if order=='AB' else
            (s.last1,s.first1,s.last2,s.first2))

def totals(s,order,a,b):
    x,y,z,w=halves(s,order)
    return x*a+y*b,z*a+w*b

def minutes(s):
    x,y=totals(s,'AB',1,1)
    return abs(x-y)

def code(p):
    return '+'.join(map(str,p.swaps))

def calendars(weights):
    work=[tuple(map(int,r.values())) for r in read(ROOT/'ergonomics/HW-05/inputs/work.csv')]
    productive=[r[0] for r in work if not r[1]]
    verify(len(productive)==28,'productive blocks')
    saved={tuple(r.values())[:3]:list(r.values())[3:] for r in read(PREV/'HW-05.csv')}
    log=defaultdict(list)
    for r in read(PREV/'calendar.csv'):
        log[tuple(r.values())[:3]].append(list(map(int,list(r.values())[3:])))
    chosen={}
    pools={}
    audit=[]
    for n in range(1,7):
        changes=list(swaps(productive,n))
        for loss in (0,2,5):
            candidates=[shift(work,x,loss)[0] for x in changes]
            for rule in ['throughput','short_run']:
                key=str(n),str(loss),rule
                def prior_rank(p):
                    first=(p.remaining,p.longest) if rule=='throughput' else (p.longest,p.remaining)
                    return first,minutes(p),p.swaps
                s=min(candidates,key=prior_rank)
                one,two=totals(s,'AB',1,1)
                chosen[key]=s
                verify(saved.pop(key)==list(map(str,[s.longest,s.active,s.remaining,s.sched,s.review,one,two,
                       n*loss*2,len(candidates),code(s)])),key)
                verify(log.pop(key)==shift(work,s.swaps,loss,True)[1],key)
            if n>=4:
                allowed=[p for p in candidates if p.longest<=90]
                best=min((p.remaining,p.sched) for p in allowed)
                pool=[p for p in allowed if (p.remaining,p.sched)==best]
                pools[n,loss]=pool
                audit.append(dict(swaps=n,lost=loss,balanced=len(candidates),within_cap=len(allowed),
                                  equal_work=len(pool),pending=best[0],scheduling_left=best[1]))
    verify(not saved and not log,'unused calendar')
    transfers=read(PREV/'transfer.csv')
    for r in transfers:
        k=tuple(r.values())
        s=chosen[k[:3]]
        a,b,x,y=weights[k[4:7]+('60','0')]
        f,g=totals(s,k[3],a,b)
        j,h=totals(s,k[3],x,y)
        verify(list(map(int,k[7:]))==[f,g,j,h,int((f-g)*(j-h)<0),int(f==g),int(j==h)],k)
    return pools,audit,[('previous choices',len(chosen)),('calendar rows',len(chosen)*len(work)),('transfers',len(transfers))]

def gap(s,order,a,b):
    x,y=totals(s,order,a,b)
    return x-y

def decisions(pools,weights):
    scored=[]
    edges=[]
    witnesses=[]
    secondary=[]
    for (n,loss),pool in pools.items():
        # Same first and second differences yield equal gaps for any count pair.
        # Retain only the winner on the fixed tie rule in each class.
        candidates={}
        for p in sorted(pool,key=lambda s:(s.longest,minutes(s),s.swaps)):
            v=(p.first1-p.first2,p.last1-p.last2)
            candidates.setdefault(v,p)
        shortlist=tuple(candidates.values())
        for order in ('AB','BA'):
            @lru_cache(None)
            def choose(a,b):
                return min(shortlist,key=lambda s:abs(gap(s,order,a,b)))
            guarded=min(shortlist,key=lambda s:max(abs(gap(s,order,1,r)) for r in (1,2)))
            time=choose(1,1)
            prefix=dict(swaps=n,lost=loss,sequence=order)
            for (pace,pause,sep,window,offset),(a,b,x,y) in weights.items():
                est=choose(x,y)
                target=choose(a,b)
                truth=gap(est,order,a,b)
                reported=gap(est,order,x,y)
                benchmark=abs(gap(target,order,a,b))
                scored.append(dict(**prefix,pace=pace,pause=pause,spacing=sep,window=window,offset=offset,
                      detected=code(est),guarded=code(guarded),minutes=code(time),benchmark=code(target),
                      count_a=x,count_b=y,reference_a=a,reference_b=b,reported_gap=reported,true_gap=truth,
                      guarded_gap=gap(guarded,order,a,b),minutes_gap=gap(time,order,a,b),best_abs=benchmark,
                      excess=abs(truth)-benchmark,guarded_excess=abs(gap(guarded,order,a,b))-benchmark,
                      role_reversal=int(truth*reported<0),reported_tie=int(reported==0),true_tie=int(truth==0),
                      plan_change=int(est.swaps!=target.swaps),unprocessed=est.remaining))
                if (n,loss,order) in ((6,2,'AB'),(5,0,'BA')) and (pace,pause,window)==('fixed','20','60'):
                    detail=witnesses if n==6 else secondary
                    for name,p in [('detected',est),('guarded',guarded),('minutes',time),('benchmark',target)]:
                        u,v,w,z=halves(p,order)
                        detail.append(dict(spacing=sep,rule=name,swaps=code(p),a1=u,b1=v,a2=w,b2=z,
                             reported1=u*x+v*y,reported2=w*x+z*y,reference1=u*a+v*b,reference2=w*a+z*b,
                             assigned_run=p.longest,pending=p.remaining))
            for winner,values in groupby(range(181),lambda v:choose(60,v)):
                band=list(values)
                diff=gap(winner,order,60,80)
                edges.append(dict(**prefix,from_b=band[0],through_b=band[-1],selected=code(winner),
                          paused_gap=diff,continuous_gap=gap(winner,order,60,120)))
    return scored,edges,witnesses,secondary

def save(path):
    before()
    weights,checks=motion()
    pools,audit,more=calendars(weights)
    comparison,edges,example,secondary=decisions(pools,weights)
    data=dict(controls=[dict(test=k,checked=n,differences=0) for k,n in checks+more],
              pools=audit,comparison=comparison,sweep=edges,example=example,secondary=secondary)
    path.mkdir(parents=True,exist_ok=True)
    for name,rows in data.items():
        with (path/(name+'.csv')).open('w',newline='') as out:
            w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    return {name:len(rows) for name,rows in data.items()}

if __name__=='__main__':
    print(save(Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'results'))
