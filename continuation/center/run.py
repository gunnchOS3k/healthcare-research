"""Two-day academic office, linked only to the original HA-03 ward replay."""
import argparse
import csv
import hashlib
from collections import defaultdict
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WARD = ROOT.parent/'operations'/'HA-03'


def load(file):
    groups = defaultdict(list)
    with (WARD/file).open() as f:
        for early, roster, m, reserve, *rest in list(csv.reader(f))[1:]:
            if early in ('9','16'):
                groups[(int(early),roster,int(m),int(reserve))].append(rest)
    return groups


def ward(key, visits, census, accounts):
    if len(visits)!=12+key[0] or len(set(x[0] for x in visits))!=len(visits):
        raise ValueError('Missing or duplicate visit')
    ready, cost = {}, [520,520]
    planes = []
    for v, *row in visits:
        room, arrival, placed, clear, depart, crew, day, start, end = map(int,row)
        shift = ((420,900) if key[1]=='standard' else (600,1020))[crew]+day*1440
        if not (0 <= arrival <= placed <= clear <= depart <= start < end and
                shift <= start and end <= shift+480 and end-start==45 and day in (0,1)):
            raise ValueError('Invalid event or shift')
        ready[v] = end
        cost[day] += 5
        planes.append((arrival,placed,end))
    if accounts != [['32','960','4','80',str(5*len(ready)),str(sum(cost))]]:
        raise ValueError('Turnover accounts differ')
    midnight = None
    for line in census:
        time, occupied, dirty, cleaning, vacant, waiting = map(int,line)
        if (occupied+dirty+cleaning+vacant!=8 or
                sum(p<=time<end for a,p,end in planes)!=8-vacant or
                sum(a<=time<p for a,p,end in planes)!=waiting):
            raise ValueError('Ward census discrepancy')
        if time==1440:
            midnight = waiting
    if midnight is None:
        raise ValueError('No midnight census')
    return ready, cost, midnight


def office(ready, academic, extra, outage):
    if academic not in (0,1) or extra not in (0,2) or outage not in (0,120):
        raise ValueError('Invalid office setting')
    posted, taught, audited, trace = {}, set(), set(), []
    expenses = [8*32+extra*48+25]*2
    expenses[0] += 90*academic
    for d in range(2):
        teaching_due = academic
        base = d*1440
        open_times = {t for t in range(480,960+60*extra,15)
                      if not 720<=t<750 and not (d==1 and 540<=t<540+outage)}
        t = 480
        while t < 960+60*extra:
            if t not in open_times:
                t += 15
                continue
            lesson = [v for v in posted if v not in taught]
            due = sorted((a,v) for v,a in ready.items() if a<=base+t and v not in posted)
            research = [v for v in posted if v not in audited]
            if teaching_due and lesson and 780<=t<=840 and all(t+i in open_times for i in range(0,60,15)):
                job, v, minutes, fee = 'teach', lesson[0], 60, 40
                taught.add(v)
                teaching_due = False
            elif due:
                job, v, minutes, fee = 'post', due[0][1], 15, 0
                posted[v] = base+t+minutes
            elif academic and research and t+15 in open_times:
                job, v, minutes, fee = 'audit', research[0], 30, 8
                audited.add(v)
            else:
                t += 15
                continue
            expenses[d] += fee
            trace.append((job,v,ready[v],base+t,base+t+minutes,fee))
            t += minutes
    counts = (len(posted),len(ready)-len(posted),len(taught),len(audited),
              sum(b-a for _,_,_,a,b,_ in trace),max([0]+[p-ready[v] for v,p in posted.items()]))
    return posted, expenses, counts, trace


def cash(posted, costs, lag):
    if lag not in (0,30):
        raise ValueError('Unknown payment delay')
    balance = 1800
    history = []
    for d in range(32):
        charge = costs[d] if d<2 else 0
        receipts = 100*sum(t//1440+lag==d for t in posted.values())
        history.append((d,charge,receipts,balance-charge,balance-charge+receipts))
        balance += receipts-charge
    trough = min(row[3] for row in history)
    return (history[1][-1],trough,max(-trough,0),balance-history[1][-1],balance),history


def write(path, header, records):
    with path.open('w',newline='') as file:
        writer = csv.writer(file,lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(records)


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    parts = [load(f+'.csv') for f in ('episodes','census','accounts')]
    summary, log, days = [], [], []
    for key in product([9,16],['standard','staggered'],[300,900],[0,2]):
        ready, turnover, board = ward(key, *(rows[key] for rows in parts))
        for mode, extra, outage in product([0,1],[0,2],[0,120]):
            code = '-'.join(map(str,(*key,mode,extra,outage)))
            posted, fees, counts, trace = office(ready,mode,extra,outage)
            log.extend((code,*item) for item in trace)
            for lag in (0,30):
                money, history = cash(posted,[a+b for a,b in zip(turnover,fees)],lag)
                days.extend((code,lag,*row) for row in history if row[0] in (0,1,30,31))
                summary.append((code,lag,board,len(ready),*counts,sum(turnover),sum(fees),*money))
    write(out/'decisions.csv','setting lag_days boarders episodes posted pending sessions audits busy_min '
          'max_post_delay_min turnover_usd office_usd day1_usd trough_usd advance_usd unpaid_usd settled_usd',summary)
    write(out/'tasks.csv','setting job visit ready start end material_usd',log)
    write(out/'cash.csv','setting lag_days day charge_usd receipt_usd before_receipts_usd closing_usd',days)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results')
    run(parser.parse_args().output)
