"""Independent event queue for the fictional ward. Standard library only."""
import argparse
import csv
import hashlib
import heapq
import itertools
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
SOURCE = HERE/'../../operations'
ROSTERS = {'standard':(420,900),'staggered':(600,1020)}
ACTIONS = [(0,45),(50,45),(0,30),(50,30)]
CONTEXT = list(itertools.product(range(17),ROSTERS,(300,900),(0,2)))
KEY = 'early roster metres reserve cut_pct clean_min '


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def inputs():
    for row in (HERE/'freeze.sha256').read_text().splitlines():
        digest,name = row.split('  ',1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(f'Frozen input changed: {name}')
    def records(file):
        return {x['visit']:tuple(int(v) for k,v in x.items() if k!='visit')
                for x in read(SOURCE/file)}
    initial,requests = records('HA-04/discharges.csv'),records('HA-03/requests.csv')
    if (len(initial)!=8 or len(requests)!=20 or set(initial)&set(requests) or
            {r[0] for r in initial.values()}!=set(range(1,9))):
        raise ValueError('Invalid cohort')
    return initial,requests


class Episode(NamedTuple):
    visit: str
    room: int
    arrival: int
    placed: int
    clear: int
    departure: int
    crew: int
    shift_day: int
    start: int
    ready: int


def tasks(forms,transport,metres,fcut,tcut):
    if (min(forms,transport,fcut,tcut)<0 or max(fcut,tcut)>100 or metres not in (300,900)):
        raise ValueError('Invalid work')
    travel = transport+(metres-300)//50
    return ((forms*(100-fcut)+99)//100,(travel*(100-tcut)+99)//100)


def assign(departure,occupied,roster,duration):
    if not (0<duration<=480):
        raise ValueError('Cleaning duration')
    options = []
    for crew,opening in enumerate(ROSTERS[roster]):
        day = 0
        while True:
            begin = 1440*day+opening
            first = max(begin,occupied[crew],departure)
            if first+duration<=begin+480:
                options.append((first,crew,day))
                break
            day += 1
    first,crew,day = min(options)
    occupied[crew] = first+duration
    return crew,day,first,first+duration


def simulate(data,early,roster,metres,reserve,cut,duration):
    """At each event time execute all departures, returns and arrivals before placement."""
    if (early not in range(17) or reserve not in (0,2) or (cut,duration) not in ACTIONS):
        raise ValueError('Unknown scenario')
    initial,requests = data
    selected = {k:v for k,v in requests.items() if k.startswith('L') or int(k[1:])<=early}
    pending = {}
    agenda = [(1140,'release','')]
    for v,(room,clear,f,t) in initial.items():
        end = clear+max(tasks(f,t,metres,cut,cut))
        pending[v] = (room,0,0,clear,end)
        agenda.append((end,'departure',v))
    agenda.extend((r[0],'arrival',v) for v,r in selected.items())
    heapq.heapify(agenda)
    log,free,waiting = {},set(),[]
    crews = [0,0]
    while agenda:
        now = agenda[0][0]
        while agenda and agenda[0][0]==now:
            _,kind,v = heapq.heappop(agenda)
            if kind=='departure':
                service = duration if v in initial else 45
                job = assign(now,crews,roster,service)
                log[v] = Episode(v,*pending.pop(v),*job)
                heapq.heappush(agenda,(job[-1],'return',v))
            elif kind=='return':
                free.add(log[v].room)
            elif kind=='arrival':
                waiting.append((now,v))
        waiting.sort()
        slots = max(0,len(free)-(reserve if now<1140 else 0))
        if now==1140:
            front = [item for item in waiting if item[0]==1140][:reserve]
            waiting = front+[item for item in waiting if item not in front]
        for room,(arrival,v) in zip(sorted(free),waiting[:slots]):
            free.remove(room)
            _,stay,f,t = selected[v]
            clear = now+stay
            end = clear+max(tasks(f,t,metres,0,0))
            pending[v] = (room,arrival,now,clear,end)
            heapq.heappush(agenda,(end,'departure',v))
        waiting = waiting[slots:]
    if len(free)!=8 or pending or waiting or set(log)!=set(initial)|set(selected):
        raise ArithmeticError('Incomplete drain')
    return log


def audit(log,roster,reserve,duration):
    shifts,rooms = defaultdict(list),defaultdict(list)
    for row in log.values():
        if not row.arrival<=row.placed<=row.clear<=row.departure<=row.start<row.ready:
            raise ArithmeticError('Chronology')
        opening = ROSTERS[roster][row.crew]+1440*row.shift_day
        minutes = duration if row.visit.startswith('I') else 45
        if not (row.start>=opening and row.ready<=opening+480 and row.ready-row.start==minutes):
            raise ArithmeticError('Crew interval')
        shifts[row.crew].append((row.start,row.ready))
        rooms[row.room].append((row.placed,row.ready))
    for table in [rooms,shifts]:
        for values in table.values():
            sequence = sorted(values)
            if any(a[1]>b[0] for a,b in zip(sequence,sequence[1:])):
                raise ArithmeticError('Resource overlap')
    clocks = sorted({0,1140,1440}|{time for x in log.values()
                     for time in (x.arrival,x.placed,x.departure,x.start,x.ready)})
    area = night = 0
    for a,b in zip(clocks,clocks[1:]):
        waiting = sum(x.arrival<=a<x.placed for x in log.values())
        available = 8-sum(x.placed<=a<x.ready for x in log.values())
        if waiting and available>(reserve if a<1140 else 0):
            raise ArithmeticError('Unprotected vacancy')
        area += waiting*(b-a)
        if a>=1440:
            night += waiting*(b-a)
    if (area!=sum(x.placed-x.arrival for x in log.values()) or
            night!=sum(max(0,x.placed-max(x.arrival,1440)) for x in log.values())):
        raise ArithmeticError('Queue area')
    return clocks


class Totals(NamedTuple):
    board: int
    night_min: int
    early_wait_min: int
    late_wait_min: int
    turnover_usd: int
    wait_min: int


def totals(log):
    rows = list(log.values())
    early,late = [sum(x.placed-x.arrival for x in rows if x.visit.startswith(k)) for k in 'EL']
    return Totals(sum(x.arrival<=1440<x.placed for x in rows),
                  sum(max(0,x.placed-max(1440,x.arrival)) for x in rows),
                  early,late,520*(1+max(x.shift_day for x in rows))+5*len(rows),early+late)


def validate(data):
    initial,_ = data
    timeline = read(SOURCE/'HA-04/timeline.csv')
    reductions = defaultdict(int)
    for x in timeline:
        a,b = int(x['forms_cut_pct']),int(x['transport_cut_pct'])
        _,clear,f,t = initial[x['visit']]
        result = clear+max(tasks(f,t,300,a,b))
        delta = clear+max(f,t)-result
        if (result,delta)!=(int(x['after']),int(x['saved_min'])):
            raise ArithmeticError('Discharge control')
        reductions[a,b] += delta
    for row in read(SOURCE/'HA-04/results.csv'):
        if reductions[int(row['forms_cut_pct']),int(row['transport_cut_pct'])]!=int(row['saved_min']):
            raise ArithmeticError('Initial control')
    clean = {}
    for roster,metres,duration in itertools.product(ROSTERS,(300,900),(30,45,60)):
        releases = [(c+max(tasks(f,t,metres,0,0)),v,rm) for v,(rm,c,f,t) in initial.items()]
        occupied = [0,0]
        for d,v,rm in sorted(releases):
            j,s,a,b = assign(d,occupied,roster,duration)
            clean[roster,metres,duration,v] = rm,d,j,s,a,b,b-d
    for x in read(SOURCE/'FS-02/rooms.csv'):
        key = x['roster'],int(x['metres']),int(x['clean_min']),x['visit']
        if clean.pop(key)!=tuple(int(x[c]) for c in 'room depart crew shift_day start ready gap'.split()):
            raise ArithmeticError('Cleaning control')
    if clean or len(reductions)!=9 or len(timeline)!=72:
        raise ArithmeticError('Control length')
    history = defaultdict(dict)
    for x in read(SOURCE/'HA-03/episodes.csv'):
        key = int(x['early']),x['roster'],int(x['metres']),int(x['reserve'])
        history[key][x['visit']] = Episode(x['visit'],*(int(x[f]) for f in Episode._fields[1:]))
    archive = {}
    for x in read(SOURCE/'HA-03/results.csv'):
        for reserve,prefix in [(0,'pool'),(2,'hold')]:
            key = int(x['early']),x['roster'],int(x['metres']),reserve
            archive[key] = tuple(int(x[prefix+'_'+f]) for f in
                                 ('board','night_min','early_min','late_min','usd'))
    for key in CONTEXT:
        schedule = simulate(data,*key,0,45)
        if schedule!=history[key] or totals(schedule)[:5]!=archive[key]:
            raise ArithmeticError(('Baseline mismatch',key))
    if set(history)!=set(CONTEXT) or set(archive)!=set(CONTEXT):
        raise ArithmeticError('Context keys')
    return history


class Chain(NamedTuple):
    task_cuts_min: int
    overlap_removed_min: int
    departure_advance_min: int
    cleaning_work_saved_min: int
    cleaning_queue_saved_min: int
    ready_net_min: int
    ready_earlier_min: int
    ready_later_min: int
    successor_occupied_min: int
    successor_turnover_min: int
    vacant_no_queue_min: int
    vacant_with_queue_min: int
    unrealized_min: int


def chain(initial,before,after,metres,cut,clocks):
    rows = []
    for v,(room,_,f,t) in initial.items():
        x,y = before[v],after[v]
        original = tasks(f,t,metres,0,0)
        updated = tasks(f,t,metres,cut,cut)
        nominal = sum(original)-sum(updated)
        overlap = min(original)-min(updated)
        discharge = x.departure-y.departure
        labor = (x.ready-x.start)-(y.ready-y.start)
        queue = (x.start-x.departure)-(y.start-y.departure)
        net = x.ready-y.ready
        if discharge!=nominal-overlap or net!=discharge+labor+queue:
            raise ArithmeticError('Discharge or cleaning arithmetic')
        counts = [0]*4
        if net>0:
            points = [a for a in clocks if y.ready<=a<x.ready]+[x.ready]
            successors = [z for z in after.values() if z.room==room and z.visit!=v]
            for a,b in zip(points,points[1:]):
                if any(z.placed<=a<z.departure for z in successors):
                    group = 0
                elif any(z.departure<=a<z.ready for z in successors):
                    group = 1
                else:
                    group = 3 if any(z.arrival<=a<z.placed for z in after.values()) else 2
                counts[group] += b-a
        if sum(counts)!=max(0,net):
            raise ArithmeticError('Readiness partition')
        rows.append((v,room,x.ready,y.ready,Chain(nominal,overlap,discharge,labor,queue,
                                  net,max(0,net),max(0,-net),*counts,sum(counts[2:]))))
    return rows,Chain(*(sum(r[-1][i] for r in rows) for i in range(len(Chain._fields))))


def save(out,name,fields,rows):
    with (out/name).open('x',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def run(out):
    data = inputs()
    history = validate(data)
    comparisons,details,visits,interactions,protection = [],[],[],[],[]
    metrics = {}
    for context in CONTEXT:
        early,roster,metres,reserve = context
        base = history[context]
        default = totals(base)
        scores = []
        for cut,clean in ACTIONS:
            k = (*context,cut,clean)
            schedule = simulate(data,*k)
            clocks = audit(schedule,roster,reserve,clean)
            outcome = totals(schedule)
            metrics[k] = outcome
            scores.append(outcome)
            parts,sums = chain(data[0],base,schedule,metres,cut,clocks)
            comparisons.append((*k,*outcome,default.wait_min-outcome.wait_min,
                                default.board-outcome.board,*sums))
            details.extend((*k,v,room,x,y,*nums) for v,room,x,y,nums in parts)
            visits.extend((*k,*schedule[v]) for v in sorted(schedule))
        baseline,d,c,both = scores
        wait_d,wait_c,wait_both = [baseline.wait_min-z.wait_min for z in (d,c,both)]
        effects = [x+y-w-z for w,x,y,z in zip(*scores)]
        interactions.append((*context,wait_d,wait_c,wait_both,*effects))
        if reserve==2:
            for cut,clean in ACTIONS:
                paired = early,roster,metres
                pooled,held = [metrics[*paired,reserve_,cut,clean] for reserve_ in (0,2)]
                protection.append((*paired,cut,clean,*(y-x for x,y in zip(pooled,held))))
    out.mkdir(parents=True,exist_ok=False)
    chain_fields = ' '.join(Chain._fields)
    save(out,'comparison.csv',KEY+' '.join(Totals._fields)+' wait_saved_min board_reduction '
         +chain_fields,comparisons)
    save(out,'headstarts.csv',KEY+'visit room base_ready new_ready '+chain_fields,details)
    save(out,'episodes.csv',KEY+' '.join(Episode._fields),visits)
    save(out,'interaction.csv','early roster metres reserve discharge_only_saved_min '
         'clean_only_saved_min both_saved_min '+' '.join('interaction_'+s for s in Totals._fields),interactions)
    save(out,'reservation.csv','early roster metres cut_pct clean_min '+
         ' '.join('held_minus_pool_'+s for s in Totals._fields),protection)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_directory',type=Path)
    run(parser.parse_args().new_directory)
