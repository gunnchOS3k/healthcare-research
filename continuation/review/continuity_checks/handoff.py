"""HQ-04 only. Received, reviewed, confirmed and completed are separate events."""
import csv
import itertools
from collections import Counter
from pathlib import Path
from typing import NamedTuple

BASE = Path(__file__).resolve().parent/'../../transfers'
RESOLUTION = {'hold':0,'fresh_5':5,'fresh_15':15}


def read(filename):
    with (BASE/filename).open() as f:
        return list(csv.DictReader(f))


class Leg(NamedTuple):
    case: str
    unit: str
    receive: int
    acknowledgment: int
    available: int
    deadline: int
    absent: tuple
    conflict: tuple


def load():
    raw = read('HQ-04/inputs/register.csv')
    events = read('HQ-04/inputs/events.csv')
    source = {x['case']:x for x in raw}
    rows = {(x['case'],x['to']):x for x in events}
    if (len(raw)!=8 or len(source)!=8 or len(events)!=16 or
            set(rows)!=set(itertools.product(source,'BC'))):
        raise ValueError('Incomplete case inventory')
    legs = []
    for case in sorted(source):
        reg = source[case]
        if not all(reg.values()):
            raise ValueError('Incomplete source')
        boundary = int(rows[case,'C']['minute'])
        if int(rows[case,'B']['minute'])>=boundary:
            raise ValueError('Invalid sequence')
        for unit in 'BC':
            event = rows[case,unit]
            cutoff = min(boundary,int(reg['due'])) if unit=='B' else int(reg['due'])
            recv = int(event['minute'])
            ack = int(event['ack_minute'] or -1)
            missing,disputed = [],[]
            for key in ('task','language','due','owner'):
                if event[key]=='':
                    missing.append(key)
                elif event[key]!=reg['owner_'+unit if key=='owner' else key]:
                    disputed.append(key)
            if ack<0:
                missing.append('ack')
            elif ack<recv:
                disputed.append('premature')
            legs.append(Leg(case,unit,recv,ack,max(recv,ack),cutoff,tuple(missing),tuple(disputed)))
    return source,legs


def controls(legs):
    previous = read('results/handoff-audit.csv')
    summaries = read('results/HQ-04.csv')
    rows,table = [],[]
    for policy,minutes in [('free',0),('required',0),('verified',0),('verified',5),('verified',15)]:
        key = f'{policy} +{minutes} min'
        accepted,disqualified,instant = set(),set(),set()
        policy_held = set()
        missing = failures = 0
        for l in legs:
            errors = list(l.conflict)
            if l.acknowledgment>=l.receive and l.acknowledgment+minutes>l.deadline:
                errors.append('late')
            valid = not errors and not l.absent
            ok = policy=='free' or (policy=='required' and not l.absent) or valid
            prev = l.case not in policy_held
            if not ok:
                policy_held.add(l.case)
            if not valid:
                disqualified.add(l.case)
                failures += 1
            if l.absent or l.conflict or l.acknowledgment>l.deadline:
                instant.add(l.case)
            missing += len(l.absent)
            if l.unit=='C' and prev and ok:
                accepted.add(l.case)
            rows.append((key,l.case,l.unit,' '.join(l.absent),' '.join(errors),l.deadline,
                         int(valid),int(ok),int(prev),int(prev and ok)))
        table.append((key,len(accepted),len(accepted&disqualified),8-len(accepted),
                      8-len(disqualified),missing,failures,len(disqualified-instant),16*minutes))
    for calculated,old in [(rows,previous),(table,summaries)]:
        if [list(map(str,x)) for x in calculated]!=[list(x.values()) for x in old]:
            raise ArithmeticError('Handoff reference mismatch')
    return table


class Review(NamedTuple):
    server: int
    start: int
    finish: int
    fresh: int
    valid: int


def dispatch(legs,servers,policy,minutes,resolution):
    if servers<1 or minutes<=0 or policy not in ('fifo','deadline') or resolution not in RESOLUTION:
        raise ValueError('Invalid review rule')
    free = [0]*servers
    todo = list(legs)
    done = {}
    while todo:
        now = max(min(free),min(x.available for x in todo))
        server = next(i for i,t in enumerate(free) if t<=now)
        job = min((x for x in todo if x.available<=now),
                  key=lambda x:(x.deadline if policy=='deadline' else 0,x.available,x.case,x.unit))
        todo.remove(job)
        disputed = bool(job.absent or job.conflict)
        extra = RESOLUTION[resolution] if disputed else 0
        finish = now+minutes+extra
        fresh = int(extra>0)
        valid = int((not disputed or fresh) and finish<=job.deadline)
        done[job.case,job.unit] = Review(server,now,finish,fresh,valid)
        free[server] = finish
    return done


def followups(source,reviews,duration):
    scheduled = []
    for case,reg in source.items():
        b,c = reviews[case,'B'],reviews[case,'C']
        if b.valid and c.valid:
            scheduled.append((max(b.finish,c.finish),case,reg['owner_C'],int(reg['due'])))
    free = Counter()
    work = {}
    for release,case,role,due in sorted(scheduled):
        start = max(release,free[role])
        end = start+duration
        free[role] = end
        work[case] = (release,start,end,int(end<=due))
    return work


def experiment(source,legs):
    combos = itertools.product((1,2),('fifo','deadline'),(5,15),RESOLUTION,(10,20))
    table,tasks,cases = [],[],[]
    for key in combos:
        n,dispatch_rule,minutes,resolution,duration = key
        done = dispatch(legs,n,dispatch_rule,minutes,resolution)
        jobs = followups(source,done,duration)
        no_final = sum(1-done[k,'C'].valid for k in source)
        finished = sum(x[-1] for x in jobs.values())
        for x in legs:
            review = done[x.case,x.unit]
            tasks.append((*key,x.case,x.unit,x.receive,x.acknowledgment,x.available,x.deadline,
                          '|'.join(x.absent+x.conflict),*review))
        for case,reg in source.items():
            cases.append((*key,case,reg['owner_C'],reg['due'],done[case,'B'].valid,
                          done[case,'C'].valid,*jobs.get(case,('','','',0))))
        table.append((*key,sum(z.finish-z.start for z in done.values()),
                      sum(z.fresh for z in done.values()),sum(done[x.case,x.unit].finish>x.deadline
                      for x in legs),no_final,8-len(jobs),len(jobs),len(jobs)*duration,finished,
                      len(jobs)-finished,8-finished,max(z.finish for z in done.values())))
    return table,tasks,cases
