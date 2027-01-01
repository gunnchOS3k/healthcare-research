"""Retrospective two-person staffing calculator. All workloads are fictional."""
import argparse
from itertools import product,combinations
from typing import NamedTuple
from common import source,check,put,confirm

FEEDS = ('intact','unmatched','reconciled')


class Day(NamedTuple):
    day: int
    opening: int
    added: int
    slots: int
    handled: int
    actual: int
    wait: int
    age: int
    visible: int
    missing: int
    clerical: int
    relief: int
    relief_minutes: int


def week():
    return [(int(r['generated']),240-int(r['other_minutes_per_person'])) for r in source('DH-03/week.csv')]


def replay(data,minutes,outage,feed,relief,staff=2):
    # Daily counts indexed by original generation date. Reconciliation restores original age.
    visible,hidden,rows = [],[],[]
    cost = completed = generated = 0
    for d in range(1,22):
        n,free = data[(d-1)%7]
        extra = int(d in relief)
        capacity = (staff+extra)*(free//minutes) if d>outage else 0
        before = sum(visible)+sum(hidden)
        lost = n//4 if d<=outage and feed!='intact' else 0
        visible.append(n-lost)
        hidden.append(lost)
        if d==outage+3 and feed=='reconciled':
            cost = sum(hidden)
            visible = [a+b for a,b in zip(visible,hidden)]
            hidden = [0]*d
        clerical = min(capacity,cost)
        cost -= clerical
        spare = capacity-clerical
        handled = 0
        oldest = -1
        for index,count in enumerate(visible):
            if count and spare:
                done = min(count,spare)
                oldest = max(oldest,d-1-index)
                visible[index] -= done
                handled += done
                spare -= done
        screen = sum(visible)
        missing = sum(hidden)
        pending = screen+missing
        generated += n
        completed += handled
        if generated-completed!=pending or before+n-handled!=pending or handled+clerical>capacity:
            raise ValueError('Queue imbalance')
        age = next((d-1-i for i in range(d) if visible[i]+hidden[i]),-1)
        rows.append(Day(d,before,n,capacity,handled,pending,oldest,age,screen,missing,clerical,extra,extra*free))
    return rows


def recovery(rows,outage,field):
    first = next((r.day-outage for r in rows[outage:] if getattr(r,field)==0),-1) if outage else 0
    return first, sum(getattr(r,field)>0 for r in rows[outage+first:]) if first>=0 else -1


def control():
    data = week()
    summary,trace = [],[]
    for staff,m,o in product((1,2,3),(5,6),(0,2,4)):
        label = f'{staff} staff {m}min {o}d offline'
        rows = replay(data,m,o,'intact',(),staff)
        first,later = recovery(rows,o,'actual')
        summary.append((label,first,sum(r.handled for r in rows),max(r.actual for r in rows),
                        rows[-1].actual,max(r.wait for r in rows),later))
        trace.extend((label,*r[:8]) for r in rows)
    return [confirm('DH-03',summary),confirm('DH-03-trace',trace)]


def calculate(data,m,o,feed,k):
    if m not in (5,6) or o not in (2,4) or feed not in FEEDS or k not in range(8):
        raise ValueError('Use the frozen grid')
    best = None
    for shifts in combinations(range(o+1,o+8),k):
        log = replay(data,m,o,feed,shifts)
        rank = log[-1].actual,sum(r.actual for r in log),shifts
        if best is None or rank<best[0]:
            best = rank,log
    (end,area,shifts),log = best
    first,later = recovery(log,o,'actual')
    seen,_ = recovery(log,o,'visible')
    fields = (m,o,feed,k,'+'.join(map(str,shifts)) or 'none',sum(r.relief_minutes for r in log),
              sum(r.handled for r in log),end,log[-1].visible,log[-1].missing,seen,first,later,
              area,max(r.actual for r in log),max(r.wait for r in log),sum(r.clerical for r in log))
    return fields,log


KEYS = 'minutes outage feed shifts '
FIELDS = KEYS+'relief_days relief_minutes handled pending visible missing screen_clear actual_clear later_positive '+\
         'report_days peak max_completed_wait clerical_slots'


def run(out):
    data = week()
    summary,trace,threshold = [],[],[]
    for m,o,feed in product((5,6),(2,4),FEEDS):
        min_k = None
        for k in range(8):
            rec,log = calculate(data,m,o,feed,k)
            summary.append(rec)
            trace.extend((m,o,feed,k,*r) for r in log)
            if rec[7]==0 and min_k is None:
                min_k = k
        threshold.append((m,o,feed,int(min_k is not None),min_k))
    put(out,'DH-03',FIELDS,summary)
    put(out,'daily',KEYS+' '.join(Day._fields),trace)
    put(out,'minimum','minutes outage feed feasible shifts_for_empty_day21',threshold)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('minutes',type=int,choices=[5,6])
    parser.add_argument('outage',type=int,choices=[2,4])
    parser.add_argument('feed',choices=FEEDS)
    parser.add_argument('shifts',type=int,choices=range(8))
    a = parser.parse_args()
    check()
    record,days = calculate(week(),a.minutes,a.outage,a.feed,a.shifts)
    for field,value in zip(FIELDS.split(),record):
        print(field,value)
    print('day   slots   clerical   reviewed   visible   missing   outstanding')
    for r in days:
        print(f'{r.day:3} {r.slots:7} {r.clerical:10} {r.handled:10} {r.visible:9} {r.missing:9} {r.actual:13}')
