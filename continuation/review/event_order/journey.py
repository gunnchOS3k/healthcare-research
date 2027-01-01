"""PE-02. The common synthetic day origin is the only absolute clock."""
from heapq import heappush, heappop
from itertools import product
from math import ceil, sqrt
from statistics import mean, stdev
from typing import NamedTuple

from common import CONT, read, require

QUEUES = CONT/'queues'
TIES = ('ascending','descending','return_first','fresh_first')
SETTINGS = tuple(product((2,3),(0,1),(1,0)))


class Input(NamedTuple):
    deviation: int
    repeat: int
    desk: int
    reentry: int
    review: int


class Metrics(NamedTuple):
    arrival: int
    queue: int
    elapsed: int
    exit: int
    active: int
    repeat: int


def requests():
    days = {d:{} for d in range(1,61)}
    for r in read(QUEUES/'PE-02'/'inputs'/'requests.csv'):
        d,i = int(r['day']),int(r['id'])
        req = Input(*(int(r[f]) for f in Input._fields))
        require(d in days and 1<=i<=60 and i not in days[d],'Invalid request key')
        require(-10<=req.deviation<=10 and req.repeat in (0,1) and 3<=req.desk<=7 and
                3<=req.reentry<=6 and 9<=req.review<=17,'Bad request')
        days[d][i] = req
    require(all(len(day)==60 and {r.repeat for r in day.values()}=={0,1} for day in days.values()),
            'Incomplete day')
    return days


def simulate(day,staff,spaced,duplicate,rule):
    require(rule in TIES and staff>0 and spaced in (0,1) and duplicate in (0,1),'Queue setting')
    desk = []
    timeline = {}
    def push(t,i,returning):
        priority = (-returning if rule=='return_first' else returning if rule=='fresh_first' else 0)
        heappush(desk,(t,priority,-i if rule=='descending' else i,i,returning))
    for i,r in day.items():
        at = 15 + r.deviation + (6*(i-1) if spaced else 60*((i-1)//10))
        timeline[i] = [at]
        push(at,i,0)
    free = 0
    while desk:
        ready,_,_,i,again = heappop(desk)
        r = day[i]
        start = max(ready,free)
        free = start+(r.reentry if again else r.desk)
        timeline[i].extend((start,free))
        if not again:
            ready_for_next = free + 8*r.repeat
            if r.repeat and duplicate:
                push(ready_for_next,i,1)
            else:
                timeline[i].extend((ready_for_next,ready_for_next))
    available = [0]*staff
    for i in sorted(day,key=lambda k:(timeline[k][-1],-k if rule=='descending' else k)):
        start = max(timeline[i][-1],heappop(available))
        finish = start + day[i].review
        heappush(available,finish)
        timeline[i].extend((start,finish))
    return timeline


def measures(day,logs,duplicate):
    scores,components = {},[]
    groups = [[],[]]
    for i,row in logs.items():
        r = day[i]
        a,s,f,p,q,u,x = row
        parts = s-a,p-f-r.repeat*8,u-q
        work = r.desk + r.repeat*(8+duplicate*r.reentry) + r.review
        require(min(parts)>=0 and x-a == sum(parts)+work,'Journey attribution')
        scores[i] = Metrics(a,sum(parts),x-a,x,work,r.repeat)
        components.append(parts)
        groups[r.repeat].append(sum(parts))
    p95 = [sorted(v)[ceil(len(v)*0.95)-1] for v in groups]
    stats = [mean(m.queue for m in scores.values()),mean(m.elapsed for m in scores.values()),
             *(mean(c) for c in zip(*components)),*p95]
    return scores,stats


def recheck(daily,logs,full,days):
    ref = read(QUEUES/'results'/'PE-02.csv')
    require(ref==read(CONT/'labs'/'PE-02'/'comparison.csv') and len(ref)==8,'PE lab mismatch')
    logrows = read(QUEUES/'results'/'journey_log.csv')
    drows = read(QUEUES/'results'/'journey_days.csv')
    require(len(logrows)==len(drows)==480,'Historical dimensions')
    for row in logrows:
        key = tuple(map(int,row['setting'].split('-')))
        i = int(row['id'])
        require([days[1][i].repeat,*logs[key][i]]==list(map(int,list(row.values())[2:])),
                'Historical first day timeline')
    def close(vals,old):
        require(len(vals)==len(old) and all(abs(x-float(y))<=5.01e-7 for x,y in zip(vals,old)), 'PE control')
    for row in drows:
        key = tuple(map(int,row['setting'].split('-')))
        close(daily[key][int(row['day'])-1],list(row.values())[2:])
    for row in ref:
        key = tuple(map(int,row['setting'].split('-')))
        base = (key[0],0,1)
        stats = [mean(c) for c in zip(*daily[key])]
        for j in (0,5,6):
            diffs = [a[j]-b[j] for a,b in zip(daily[key],daily[base])]
            mid,radius = mean(diffs),1.96*stdev(diffs)/sqrt(len(diffs))
            stats.extend((mid,mid-radius,mid+radius))
        stats.append(sum(v.queue>full[base][i].queue for i,v in full[key].items()))
        close(stats,list(row.values())[1:])


def matched(current,base):
    require(current.keys()==base.keys(),'Unmatched visits')
    pairs = [(k,current[k],base[k]) for k in current]
    delta = {field:[getattr(a,field)-getattr(b,field) for _,a,b in pairs]
             for field in ('queue','elapsed','arrival','exit','active')}
    for i in range(len(pairs)):
        require(delta['exit'][i]==delta['arrival'][i]+delta['queue'][i]+delta['active'][i]
                and delta['elapsed'][i]==delta['queue'][i]+delta['active'][i], 'Exit accounting mismatch')
    return delta


def fmt(values):
    return f'{mean(values):.6f}'


def study():
    days = requests()
    rows,witness = [],[]
    legacy = None
    for tie in TIES:
        full, daily, logs = {},{},{}
        for settings in SETTINGS:
            s,spaced,dup = settings
            full[settings],daily[settings] = {},[]
            for d,day in days.items():
                events = simulate(day,*settings,tie)
                if d==1:
                    logs[settings] = events
                scores,stats = measures(day,events,dup)
                full[settings].update({(d,i):m for i,m in scores.items()})
                daily[settings].append(stats)
        if legacy is None:
            recheck(daily,logs,full,days)
            legacy = full
        for settings,obs in full.items():
            s,space,dup = settings
            ref = full[s,0,1]
            relative = matched(obs,ref)
            # A second contrast isolates appointment spacing at the same repeat-entry policy.
            contrast = matched(obs,full[s,0,dup])
            stage = list(zip(*daily[settings]))
            changed = sum(v.queue!=legacy[settings][k].queue for k,v in obs.items())
            row = dict(reviewers=s,spaced=space,duplicate=dup,tie_policy=tie,
                       visits=len(obs),mean_queue=fmt(v.queue for v in obs.values()),
                       mean_elapsed=fmt(v.elapsed for v in obs.values()),mean_exit=fmt(v.exit for v in obs.values()),
                       single_daily_p95=fmt(stage[5]),repeat_daily_p95=fmt(stage[6]),tie_changed_wait=changed)
            for prefix,delta in [('base',relative),('spacing',contrast)]:
                for k,v in delta.items():
                    row[prefix+'_'+k+'_delta'] = fmt(v)
                for j,name in enumerate(('single','repeat')):
                    row[prefix+'_'+name+'_exit_delta'] = fmt(
                        change for change,m in zip(delta['exit'],obs.values()) if m.repeat==j)
                row[prefix+'_longer_queue'] = sum(x>0 for x in delta['queue'])
                row[prefix+'_later_exit'] = sum(x>0 for x in delta['exit'])
                row[prefix+'_earlier_exit'] = sum(x<0 for x in delta['exit'])
                row[prefix+'_same_exit'] = delta['exit'].count(0)
                row[prefix+'_later_despite_less_queue'] = sum(x>0 and y<0 for x,y in zip(delta['exit'],delta['queue']))
                row[prefix+'_days_mean_exit_later'] = sum(sum(delta['exit'][i:i+60])>0 for i in range(0,3600,60))
            rows.append(row)
            if settings==(2,1,0):
                control = full[2,0,0]
                for d in days:
                    ids = [(d,i) for i in range(1,61)]
                    pairs = [(control[k],obs[k]) for k in ids]
                    shifted = [i for i in ids if obs[i].queue<control[i].queue and obs[i].exit>control[i].exit]
                    witness.append(dict(tie_policy=tie,day=d,
                           queue_change=fmt(b.queue-a.queue for a,b in pairs),
                           absolute_exit_change=fmt(b.exit-a.exit for a,b in pairs),
                           later_exit=sum(b.exit>a.exit for a,b in pairs),later_despite_less_queue=len(shifted),
                           example_id=shifted[0][1] if shifted else ''))
    return rows,witness
