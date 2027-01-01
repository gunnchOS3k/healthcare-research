"""Synthetic office scheduling only. Plain standard Python."""
import argparse
import csv
from pathlib import Path
from itertools import product
import hashlib

ROOT = Path(__file__).resolve().parent


def read(path):
    with (ROOT/path).open() as f:
        return [(r[0],*map(int,r[1:])) for r in list(csv.reader(f))[1:]]


def save(path,columns,rows):
    with path.open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(columns.split())
        w.writerows(rows)


def docs(records,day,lag):
    versions = {}
    for ident,version,active,*items in records:
        rows = versions.setdefault(ident,{})
        if (not ident or version not in (1,2) or version in rows or len(items)!=3 or
                active<1 or any(0<x<active or x<0 for x in items)):
            raise ValueError('Invalid file record')
        if items[1]:
            items[1] += lag
        rows[version]=(active,items)
    for ident, rows in sorted(versions.items()):
        if 1 not in rows or rows[1][0]!=1 or (2 in rows and rows[2][0]<=1):
            raise ValueError('Invalid version sequence')
        current = max(k for k,(active,_) in rows.items() if active<=day)
        flags = [int(not (0<x<=day)) for x in rows[current][1]]
        first = flags.index(1)+1 if any(flags) else 0
        stale = all(any(0<items[i]<=day for _,items in rows.values()) for i in range(3))
        yield [ident,current,*flags,first,int(stale and any(flags))]


def setup(records, seats, order, earlier, outage):
    if seats not in (1,2) or order not in ('target','ready') or earlier not in ('base','docs','funds'):
        raise ValueError('Unsupported plan')
    queue, holds = {}, []
    for ident,p,r,a,b,d,target in records:
        if not ident or ident in queue or ident in holds or min(p,r,a,b)<0 or min(d,target)<1:
            raise ValueError('Invalid schedule')
        if min(p,r,a,b)==0:
            holds.append(ident)
            continue
        docs_day = max(1,max(p,r,a)-3*int(earlier=='docs'))
        funding = max(1,b-3*int(earlier=='funds'))
        ready = max(docs_day,funding)
        queue[ident] = (ready,target,d,docs_day,funding)
    calendar, output = [], []
    for ident in holds:
        output.append([ident,'hold',*['']*12])
    t = 1
    while queue:
        if outage and t==9:
            t += 1
            continue
        occupied = [c for _,c,_,end in calendar if end>=t]
        due = sorted((values[int(order=='target')],ident) for ident,values in queue.items() if values[0]<=t)
        for staff in range(1,seats+1):
            if staff in occupied or not due:
                continue
            _,ident = due.pop(0)
            ready,target,d,doc,funds = queue.pop(ident)
            pause = int(outage and t<=9<t+d)
            end = t+d-1+pause
            calendar.append((ident,staff,t,end))
            overlap = min(doc,funds)-1
            lost_doc, lost_funds = max(0,doc-funds), max(0,funds-doc)
            assert overlap+lost_doc+lost_funds+(t-ready)+d+pause==end
            output.append([ident,'on_time' if end<=target else 'late',target,ready,staff,t,end,
                           overlap,lost_doc,lost_funds,t-ready,pause,d,6*d])
        t+=1
    return sorted(output)


def quarter(rows, teaching, relief, disruption):
    if [int(row[0]) for row in rows]!=list(range(1,14)) or min(teaching,relief)<0:
        raise ValueError('Invalid calendar')
    backlog = []
    for i, paid, service, blocks in rows:
        week = int(i)
        hours = paid+relief-8*int(disruption and week in (4,8,12))
        if min(hours,service,blocks)<0:
            raise ValueError('Negative time')
        work = min(hours,service)
        teach = min(teaching,hours-work)
        available = hours-work-teach
        backlog += [week]*blocks
        run = min(len(backlog),available//4)
        backlog = backlog[run:]
        yield [week,hours,work,service-work,teach,teaching-teach,available,
               4*run,available%4,available//4-run,len(backlog),week-backlog[0]+1 if backlog else 0]


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    launch = read('RA-01/inputs/startups.csv')
    doc = read('RA-04/inputs/documents.csv')
    workload = read('RA-03/inputs/quarter.csv')
    assert sorted((r[0],*r[3:]) for r in doc if r[1]==1)==sorted(r[:4] for r in launch)
    assert len(launch)==12 and len(doc)==18
    scores, log = [], []
    for day, lag in product([5,10,15,20,30],[0,5]):
        key = f'{day}-{lag}'
        entries = list(docs(doc,day,lag))
        log.extend([[key,*r] for r in entries])
        scores.append([key,*(sum(r[5]==i for r in entries) for i in range(4)),
                       sum(sum(r[2:5]) for r in entries),sum(r[6] for r in entries)])
    save(out/'documents.csv','setting packet version protocol_gap rights_gap route_gap first_hold false_route',log)
    save(out/'RA-04.csv','setting route_count protocol_first rights_first route_first missing_items stale_error',scores)

    scores, log = [], []
    for seats, order, outage, earlier in product([1,2],['target','ready'],[0,1],['base','docs','funds']):
        key = f'{seats}-{order}-{outage}-{earlier}'
        events = setup(launch,seats,order,earlier,outage)
        log.extend([[key,*r] for r in events])
        present = [r for r in events if r[1]!='hold']
        good = sum(r[1]=='on_time' for r in events)
        if earlier=='base':
            ref = good
        scores.append([key,good,len(present)-good,len(events)-len(present),good-ref,
                       *(sum(r[i] for r in present) for i in (8,9,10,11,13)),max(r[6] for r in present)])
    save(out/'launch.csv','setting packet status deadline ready coordinator start finish common doc_extra funds_extra queue interruption setup_days work_h',log)
    save(out/'RA-01.csv','setting on_time late held gained doc_extra_days funds_extra_days queue_days closure_days paid_work_h final_day',scores)

    scores, log = [], []
    for teaching, relief, outage in product([8,16,24],[0,12],[0,1]):
        key = f'{teaching}-{relief}-{outage}'
        weeks = list(quarter(workload,teaching,relief,outage))
        log.extend([[key,*r] for r in weeks])
        totals = [sum(r[i] for r in weeks) for i in range(1,9)]
        scores.append([key,*totals,weeks[-1][10],relief*13*45,int(totals[2]+totals[4]==0)])
    save(out/'calendar.csv','setting week paid_h coverage_h service_gap_h teach_h teach_gap_h available_h research_h fragment_h idle_blocks backlog_blocks oldest_weeks',log)
    save(out/'RA-03.csv','setting paid_h coverage_h service_gap_h teach_h teach_gap_h available_h research_h fragment_h backlog_blocks relief_usd feasible',scores)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
