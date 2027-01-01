"""Three queue exercises. Standard Python only. Inputs remain untouched."""
import csv
import math
import argparse
import hashlib
import statistics as st
from heapq import heapify, heappop, heappush
from pathlib import Path
from itertools import product
from generate import SIZES, LABELS

ROOT = Path(__file__).resolve().parent


def read(k):
    days = {d:{} for d in range(1,61)}
    with (ROOT/k/'inputs/requests.csv').open() as f:
        reader = csv.reader(f)
        if next(reader)!=['day','id']+LABELS[k].split():
            raise ValueError('Bad header')
        for row in reader:
            d, i, *values = map(int,row)
            if d not in days or i in days[d] or not 1<=i<=SIZES[k]:
                raise ValueError('Bad request')
            if k=='OR-02':
                j,a,b,c = values
                valid = 0<=j<=4 and 3<=a<=8 and 9<=b<=15 and 4<=c<=7
            elif k=='OR-03':
                x,y,z = values
                valid = 1<=x<=100 and y in (0,1) and z in (24,48,72,168)
            else:
                a,b,c,e,g = values
                valid = -10<=a<=10 and b in (0,1) and 3<=c<=7 and 3<=e<=6 and 9<=g<=17
            if not valid:
                raise ValueError('Invalid duration or group')
            days[d][i] = values
    if any(len(d)!=SIZES[k] for d in days.values()):
        raise ValueError('Incomplete days')
    return list(days.values())


def put(path, names, data):
    with path.open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(names.split())
        for row in data:
            w.writerow([round(x,6) if isinstance(x,float) else x for x in row])


def mean(values):
    return st.mean(values)


def ci(delta):
    m = mean(delta)
    s = st.stdev(delta)/math.sqrt(len(delta))
    return m,m-1.96*s,m+1.96*s


def stage(ready, work, servers):
    if servers<1 or any(x<=0 for x in work.values()):
        raise ValueError('Invalid resource')
    clocks = [0]*servers
    start, end = {}, {}
    for i in sorted(ready,key=lambda i:(ready[i],i)):
        start[i] = max(ready[i],heappop(clocks))
        end[i] = start[i]+work[i]
        heappush(clocks,end[i])
    return start,end


def p95(x):
    return sorted(x)[math.ceil(.95*len(x))-1]


def laboratory(day, pattern, extra):
    arrival = {i:r[0]+(6*(i-1) if pattern=='spaced' else 60*((i-1)//10)) for i,r in day.items()}
    ready = arrival
    times = {i:[arrival[i]] for i in day}
    for j, (name, units) in enumerate(zip(['reception','processing','review'],[1,2,1]),1):
        start, ready = stage(ready,{i:r[j] for i,r in day.items()},units+int(extra==name))
        for i in day:
            times[i].extend([start[i],ready[i]])
    elapsed = {i:t[-1]-t[0] for i,t in times.items()}
    top = sorted(times,key=lambda i:(-elapsed[i],i))[:4]
    portions = [mean(times[i][j+1]-times[i][j] for i in top) for j in range(6)]
    assert sum(portions)==mean(elapsed[i] for i in top)
    return [p95(list(elapsed.values())),mean(elapsed.values()),sum(portions),*portions],times


def reminders(day, risk, notice, lead):
    missing = [i for i in sorted(day) if day[i][0]<=risk]
    ack = [i for i in missing if day[i][1] and 0<lead<=day[i][2]]
    used = ack[:3] if lead>=notice else []
    blocked = sum(not day[i][1] for i in missing)
    assert len(used)<=len(ack)<=len(missing)
    return [len(missing)-len(used),len(missing),blocked,len(ack),len(used)]


def journeys(day, spaced, duplicate, staff):
    events = {i:[15+r[0]+(6*(i-1) if spaced else 60*((i-1)//10))] for i,r in day.items()}
    todo = [(row[0],i,0) for i,row in events.items()]
    heapify(todo)
    free = 0
    while todo:
        t,i,returning = heappop(todo)
        _,repeat,desk,reentry,_ = day[i]
        start = max(free,t)
        free = start+(reentry if returning else desk)
        events[i].extend([start,free])
        if not returning:
            form = free+8*repeat
            if repeat and duplicate:
                heappush(todo,(form,i,1))
            else:
                events[i].extend([form,form])
    start,end = stage({i:t[-1] for i,t in events.items()},{i:r[-1] for i,r in day.items()},staff)
    waits, durations, clocks = {}, [], []
    for i,t in events.items():
        t.extend([start[i],end[i]])
        w = (t[1]-t[0],t[3]-t[2]-8*day[i][1],t[5]-t[4])
        waits[i] = sum(w)
        durations.append(t[6]-t[0])
        assert min(w)>=0
        clocks.append(w)
    groups = [[waits[i] for i in day if day[i][1]==v] for v in (0,1)]
    if not all(groups):
        raise ValueError('No group for daily percentile')
    return [mean(waits.values()),mean(durations),*map(mean,zip(*clocks)),*map(p95,groups)],events,waits


def summary(rows,base,contrasts=(0,)):
    return [*map(mean,zip(*rows)),*(x for i in contrasts for x in ci([a[i]-b[i] for a,b in zip(rows,base)]))]


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    lab, clinic, visit = [read(k) for k in SIZES]
    result, daily, log = [], [], []
    for pattern, extra in product(('batch','spaced'),('none','reception','processing','review')):
        code = pattern+'-'+extra
        data, traces = zip(*(laboratory(day,pattern,extra) for day in lab))
        if extra=='none':
            local = data
            if pattern=='batch':
                base = data
        result.append([code,*summary(data,base),mean(a[0]-b[0] for a,b in zip(data,local))])
        daily.extend([[code,d,*r] for d,r in enumerate(data,1)])
        log.extend([[code,i,*row] for i,row in traces[0].items()])
    fields = 'p95_min mean_min tail_min recv_wait recv_work process_wait process_work review_wait review_work'
    put(out/'OR-02.csv','setting '+fields+' diff_min lo hi local_diff',result)
    put(out/'lab_days.csv','setting day '+fields,daily)
    put(out/'lab_log.csv','setting id arrival r_start r_end p_start p_end v_start v_end',log)
    result, daily = [], []
    for risk, notice, lead in product((20,10,35),(48,24,96),(0,24,48,72,168)):
        code = f'{risk}-{notice}-{lead}'
        data = [reminders(day,risk,notice,lead) for day in clinic]
        if lead==0:
            base = data
        daily.extend([[code,d,*r] for d,r in enumerate(data,1)])
        result.append([code,*summary(data,base)])
    fields = 'empty absent unreachable released filled'
    put(out/'OR-03.csv','setting '+fields+' diff_slots lo hi',result)
    put(out/'booking_days.csv','setting day '+fields,daily)
    result, daily, log = [], [], []
    for staff, spaced, duplicate in product((2,3),(0,1),(1,0)):
        code = f'{staff}-{spaced}-{duplicate}'
        data, traces, waits = zip(*(journeys(day,spaced,duplicate,staff) for day in visit))
        if not spaced and duplicate:
            base, original = data, waits
        worse = sum(w[i]>b[i] for w,b in zip(waits,original) for i in b)
        result.append([code,*summary(data,base,(0,5,6)),worse])
        daily.extend([[code,d,*r] for d,r in enumerate(data,1)])
        log.extend([[code,i,visit[0][i][1],*row] for i,row in traces[0].items()])
    fields = 'wait_min elapsed_min desk_min repeat_min room_min single_p95 repeat_p95'
    put(out/'PE-02.csv','setting '+fields+' diff_min lo hi single_diff single_lo single_hi repeat_diff repeat_lo repeat_hi longer_count',result)
    put(out/'journey_days.csv','setting day '+fields,daily)
    put(out/'journey_log.csv','setting id repeat arrival start finish second_start second_end room_start exit',log)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
