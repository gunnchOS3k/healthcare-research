"""Two unrelated synthetic exercise populations. Python 3.9+."""
import argparse
import csv
import hashlib
import math
from pathlib import Path
from itertools import product, combinations

ROOT = Path(__file__).resolve().parent


def load(name):
    with (ROOT/name).open() as file:
        return list(csv.reader(file))[1:]


def write(out, name, fields, rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def clinic(data):
    seen = set()
    weeks = [[] for _ in range(52)]
    months = [i for i in range(1,13) for _ in range(5 if i%3==0 else 4)]
    for ident, *fields in data:
        month, week, pos, switch, attend, refill = map(int,fields)
        if (not ident or ident in seen or not 1<=week<=52 or month!=months[week-1] or
            pos!=len(weeks[week-1])+1 or switch not in (0,1) or attend not in (0,1) or
            refill not in (0,switch)):
            raise ValueError('Bad appointment')
        seen.add(ident)
        weeks[week-1].append((switch,attend,refill))
    if not all(weeks):
        raise ValueError('Missing request week')
    totals, monthly = [], []
    for policy, allow, rate, fixed in product(['open','protect'],[0,1],[80,65],[4200,5000]):
        key = f'{policy}-{allow}-{rate}-{fixed}'
        log = []
        for m in range(1,13):
            booked = []
            for i, queue in enumerate(weeks):
                if months[i]==m:
                    booked.extend([r for r in queue if policy=='open' or not r[0]][:30])
            moved, attended, potential = (sum(r[i] for r in booked) for i in range(3))
            lost = moved-allow*potential
            margin = (rate-30)*attended - 40*lost - fixed
            log.append([len(booked),attended,moved,allow*potential,lost,len(booked)-attended,attended-lost,margin])
            monthly.append([key,m,*log[-1]])
        threshold = math.ceil(12*fixed/(52*(rate-30)))
        totals.append([key,*map(sum,zip(*log)),threshold,int(threshold<=30),sum(r[-1]<0 for r in log)])
    return totals, monthly


def positions(data):
    posts = {}
    for post, start, reason, spend in data:
        if (not post or post in posts or reason not in ('voluntary','other') or
            not 1<=int(start)<=52 or int(spend)<0):
            raise ValueError('Bad opening')
        posts[post]=(int(start),reason,int(spend))
    if len(posts)!=8 or sum(x[1]=='voluntary' for x in posts.values())!=6:
        raise ValueError('Incomplete roster')
    return posts


def ledger(posts, weeks, pool, training, end, log=None):
    internal, external, recruitment, onboarding = 0,0,0,0
    for t in range(1,end+1):
        vacant = sorted((start,p) for p,(start,_,_) in posts.items() if start<=t<start+weeks)
        hires = [p for p,(start,_,_) in posts.items() if start+weeks==t]
        recruited = sum(cost for start,_,cost in posts.values() if start==t)
        relief = min(pool,len(vacant)*40)
        agency = len(vacant)*40-relief
        internal += relief
        external += agency
        recruitment += recruited
        onboarding += training*45*len(hires)
        if log is not None:
            log.append([t, ''.join(p for _,p in vacant[:pool//40]), ''.join(p for _,p in vacant[pool//40:]),
                        ''.join(hires),recruited,training*45*len(hires),relief,agency])
    return [recruitment,onboarding,internal,external,recruitment+onboarding+internal*25//2+external*30]


def staffing(posts):
    totals, calendar, bounds = [], [], []
    for weeks, pool, train, view in product([6,12],[40,120],[40,0],['year','full']):
        horizon = 52 if view=='year' else 51+weeks
        base = f'{weeks}-{pool}-{train}-{view}'
        trace = []
        costs = ledger(posts,weeks,pool,train,horizon,trace)
        calendar.extend([[base,*row] for row in trace])
        saved = {}
        for n in range(9):
            for group in combinations(sorted(posts),n):
                scheduled = {k:v for k,v in posts.items() if k not in group}
                saved[group] = costs[-1]-ledger(scheduled,weeks,pool,train,horizon)[-1]
        for include in ('voluntary','all'):
            eligible = [g for g in saved if include=='all' or all(posts[j][1]=='voluntary' for j in g)]
            limits = []
            for n in range(max(map(len,eligible))+1):
                data = sorted((saved[g],''.join(g)) for g in eligible if len(g)==n)
                limits.append((data[0][0],data[-1][0]))
                bounds.append([base,include,n,*data[0],*data[-1]])
            for usd in (16000,24000):
                possible = next((i for i,r in enumerate(limits) if r[1]>=usd),-1)
                guaranteed = next((i for i,r in enumerate(limits) if r[0]>=usd),-1)
                totals.append([f'{base}-{include}-{usd}',*costs,possible,guaranteed,
                               limits[2][0]-usd,limits[2][1]-usd])
    return totals,calendar,bounds


def run(out):
    assert hashlib.sha256((ROOT/'design.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(parents=True,exist_ok=True)
    annual, monthly = clinic(load('HS-02/inputs/appointments.csv'))
    fields = 'booked attended moved refilled day_lost missed added_visits margin_usd'
    write(out,'HS-02','setting '+fields+' weekly_floor fits_capacity loss_months',annual)
    write(out,'months','setting month '+fields,monthly)
    summary, calendar, bounds = staffing(positions(load('HW-03/inputs/openings.csv')))
    write(out,'HW-03','setting recruitment_usd training_usd relief_h agency_h total_usd possible_count all_count two_low_usd two_high_usd',summary)
    write(out,'calendar','workload week relief_posts agency_posts new_hires recruit_usd train_usd relief_h agency_h',calendar)
    write(out,'bounds','workload eligibility avoided min_saved_usd min_set max_saved_usd max_set',bounds)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results')
    run(parser.parse_args().output)
