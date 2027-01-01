"""OR-02. Synthetic queue timestamps. No other population is used."""
import itertools
import math
import statistics as st


STAGES = ('reception','processing','review')
Z = st.NormalDist().inv_cdf(1-.05/(2*39))


def stage(ready,work,n,window=None):
    if n<1 or min(work.values())<1 or set(ready)!=set(work):
        raise ValueError('Invalid stage')
    free = [0]*n
    if window:
        free.append(window[0])
    last = 0
    rows = {}
    for i in sorted(ready,key=lambda k:(ready[k],k)):
        duration = work[i]
        choices = []
        for j,t in enumerate(free):
            start = max(last,t,ready[i])
            if j<n or start+duration<=window[1]:
                choices.append((start,j))
        last,assigned = min(choices)
        free[assigned] = last+duration
        rows[i] = (last,free[assigned],assigned)
    return rows


def clock(day,spacing,extra,opening,unlimited=False):
    if spacing not in (0,2,4,6) or extra not in ('none',*STAGES):
        raise ValueError('Unknown plan')
    origin = {i:60*((i-1)//10)+day[i][0] for i in day}
    ready = {i:t+spacing*((i-1)%10) for i,t in origin.items()}
    trace = {i:[origin[i],ready[i]] for i in day}
    busy = 0
    for k,(name,staff) in enumerate(zip(STAGES,(1,2,1)),1):
        hired = name==extra
        temp = (opening,opening+120) if hired and not unlimited else None
        service = stage(ready,{i:v[k] for i,v in day.items()},staff+int(hired and unlimited),temp)
        for i,(start,end,server) in service.items():
            trace[i].extend([start,end,server])
            if temp and server==staff:
                busy += end-start
        ready = {i:v[1] for i,v in service.items()}
    if busy>120:
        raise ArithmeticError('Coverage exceeded')
    return trace,busy


def performance(trace,origin=0):
    elapsed = {i:v[9]-v[origin] for i,v in trace.items()}
    top = sorted(elapsed,key=lambda i:(-elapsed[i],i))[:4]
    return sorted(elapsed.values())[75],sum(elapsed.values())/80,elapsed,set(top)


def original(days,read,check):
    metrics = {(r['setting'],int(r['day'])):r for r in read('lab_days.csv')}
    logs = {(r['setting'],int(r['id'])):r for r in read('lab_log.csv')}
    summary = {r['setting']:r for r in read('OR-02.csv')}
    controls = []
    for step,label in [(0,'batch'),(6,'spaced')]:
        for extra in ('none',*STAGES):
            tag = label+'-'+extra
            observed = []
            for d,day in days.items():
                trace,_ = clock(day,step,extra,0,True)
                p95,avg,elapsed,top = performance(trace,1)
                durations = []
                for i,row in trace.items():
                    segments = [row[k] for k in [1,2,3,5,6,8,9]]
                    if d==1:
                        check(logs.pop((tag,i)),2,segments)
                    if i in top:
                        durations.append([y-x for x,y in zip(segments,segments[1:])])
                parts = [sum(x)/4 for x in zip(*durations)]
                values = (p95,avg,sum(parts),*parts)
                check(metrics.pop((tag,d)),2,values)
                observed.append(values)
            ps = [x[0] for x in observed]
            if extra=='none':
                local = ps
                if step==0:
                    base = ps
            delta = [x-y for x,y in zip(ps,base)]
            avg = st.mean(delta)
            w = 1.96*st.stdev(delta)/math.sqrt(60)
            current = [st.mean(x) for x in zip(*observed)]
            check(summary.pop(tag),1,[*current,avg,avg-w,avg+w,st.mean(ps)-st.mean(local)])
            controls.append((tag,current[0],current[1],avg))
    if logs or metrics or summary:
        raise ValueError('Unused historical lab rows')
    return controls


def experiment(days):
    summary,daily,ledger = [],[],[]
    baseline = {d:performance(clock(day,0,'none',-1)[0]) for d,day in days.items()}
    choices = [('none',-1)]+list(itertools.product(STAGES,(0,180,360)))
    for spacing,(stage_name,start) in itertools.product((0,2,4,6),choices):
        key = spacing,stage_name,start
        rows = []
        for d,day in days.items():
            trace,busy = clock(day,*key)
            p95,avg,elapsed,top = performance(trace)
            released,after,_,_ = performance(trace,1)
            p0,_,elapsed0,top0 = baseline[d]
            hidden = sum(t[1]-t[0] for t in trace.values())/80
            if abs(avg-after-hidden)>1e-8:
                raise ArithmeticError('Clock mismatch')
            vals = (p95,released,avg,after,hidden,busy,max(x[9] for x in trace.values()),
                    sum(elapsed[i]>elapsed0[i] for i in elapsed),len(top&top0),p95-p0)
            rows.append(vals)
            daily.append((*key,d,*vals))
            if d==1:
                ledger.extend((*key,i,*trace[i]) for i in sorted(trace))
        means = [st.fmean(col) for col in zip(*rows)]
        se = st.stdev(x[-1] for x in rows)/math.sqrt(60)
        summary.append((*key,*means[:7],sum(x[7] for x in rows),sum(x[8] for x in rows),
                        means[-1],se,means[-1]-Z*se,means[-1]+Z*se))
    return summary,daily,ledger
