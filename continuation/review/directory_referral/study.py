"""Two independent offline exercises. No real contact, routing or services."""
import argparse
import csv
from datetime import date
from heapq import heappush, heappop
from io import StringIO
from itertools import combinations, product
from pathlib import Path
from control import ROOT, FIELDS, inputs, require

CALENDAR = (('2027-01-01',False),('2027-01-26',False),('2027-01-27',False),('2027-01-01',True))
REVIEWS = {'none':(0,()),'B':(20,('B',)),'D':(20,('D',)),'B+D':(40,('B','D')),'D_failed':(20,())}
ORDERS = ('ascending','descending')
BUDGETS = (0,2,5,10)
LIMITS = (120,480)


def needed(directory,codes,asof,masked,style):
    missing = {}
    for key,row in directory.items():
        age = (date.fromisoformat(asof)-date.fromisoformat(row['audited_utc'])).days
        require(age>=0,'Review occurs after evaluation')
        good = {'1','?'} if style=='generous' else {'1'}
        missing[key] = tuple(f for f in FIELDS if masked or age>30 or codes[key][f] not in good)
    return missing


def directory_scenarios(directory,codes):
    regions = {p:r['region'] for p,r in directory.items()}
    out = []
    for ((asof,masked),style) in product(CALENDAR,('strict','generous')):
        missing = needed(directory,codes,asof,masked,style)
        # Spending part of a page's requirements cannot complete that page. Enumerate page bundles.
        unverified = sorted(k for k in missing if missing[k])
        carried = set(directory)-set(unverified)
        targets = set(regions.values())
        possibilities = []
        for size in range(len(unverified)+1):
            for selected in combinations(unverified,size):
                cost = sum(len(missing[k]) for k in selected)
                resolved = carried|set(selected)
                outcomes = [resolved]+[resolved-{k} for k in selected]
                guaranteed = min(map(len,outcomes))
                both = all(any(regions[k]==r for k in resolved) for r in targets)
                robust = all({regions[k] for k in outcome}==targets for outcome in outcomes)
                possibilities.append((cost,selected,len(resolved),guaranteed,both,robust))
        min_two = min(p[0] for p in possibilities if p[4])
        min_robust = min(p[0] for p in possibilities if p[5])
        age = (date.fromisoformat(asof)-date.fromisoformat('2026-12-27')).days
        for budget in range(16):
            valid = [p for p in possibilities if p[0]<=budget]
            best = min(valid,key=lambda p:(-p[2],p[0],p[1]))
            hedge = min(valid,key=lambda p:(-p[3],p[0],p[1]))
            out.append(dict(as_of=asof,masked=int(masked),coding=style,checks=budget,
                            audit_age='' if masked else age,pages=len(directory),
                            carried_fields=15-sum(len(r) for r in missing.values()),
                            needed_hours=sum('intake' in r for r in missing.values()),
                            needed_language=sum('language' in r for r in missing.values()),
                            needed_group=sum('group' in r for r in missing.values()),
                            best_complete=best[2],guaranteed_one_failure=hedge[3],
                            best_pages=' '.join(best[1]),hedge_pages=' '.join(hedge[1]),
                            min_both_regions=min_two,min_both_regions_one_failure=min_robust))
    return out


def eligible(unit,request,refreshed):
    return ((unit['unit'] in refreshed or int(unit['age_days'])<=30)
            and all(request[f] and unit[f]==request[f] for f in ('group','language')))


def simulate(units,cases,review,assign,backup_limit,order):
    """Existing replies are fixtures, with no downstream observations or completed-service rows."""
    clock, refreshed = REVIEWS[review]
    slots = backup_limit
    queue, events, skipped = [], [], []
    def ready(key,stage,at):
        q = cases[key]
        unit = q[stage]
        if eligible(units[unit],q,refreshed):
            tie = int(key[1:])*(1 if order=='ascending' else -1)
            heappush(queue,(at,tie,key,stage))
        elif stage=='first':
            ready(key,'backup',at)
    for key in cases:
        ready(key,'first',0)
    while queue:
        at,_,key,stage = heappop(queue)
        if stage=='backup':
            if not slots:
                skipped.append(key)
                continue
            slots -= 1
        start = max(clock,at)
        clock = start+10
        unit = cases[key][stage]
        u = units[unit]
        received = clock+int(u['delay'])
        owner = u['owner'] if u['reply']=='yes' else ''
        if unit=='E' and assign and u['reply']=='yes':
            owner = 'synthetic_E'
        events.append(dict(case=key,stage=stage,unit=unit,ready=at,start=start,sent=clock,
                           received=received,reply=u['reply'],owner=owner))
        if not owner and stage=='first':
            ready(key,'backup',received)
    return events,skipped


def endpoint(cases,events,deadline):
    reached = [e for e in events if e['sent']<=deadline]
    sent = {e['case'] for e in reached}
    replies = [e for e in reached if e['received']<=deadline]
    confirmed = {e['case'] for e in replies}
    accepted = {e['case']:e for e in replies if e['owner']}
    timely = {key:e for key,e in accepted.items() if e['received']+60<=deadline}
    desks = {e['owner'] for e in timely.values()}
    unresolved = set(cases)-accepted.keys()
    awaiting = sent-confirmed
    no_owner = confirmed-accepted.keys()
    require(len(cases)-len(sent)+len(awaiting)+len(no_owner)+len(accepted)==len(cases),'Cases lost')
    require(len(desks)<=len(timely)<=len(accepted)<=len(confirmed)<=len(sent)<=len(cases),'Endpoint order')
    return dict(requests=len(cases),attempts_sent=len(reached),
                backup_sent=sum(e['stage']=='backup' for e in reached),sent_cases=len(sent),
                receipt_cases=len(confirmed),owner_cases=len(accepted),unsent=len(cases)-len(sent),
                sent_no_reply=len(awaiting),replied_no_owner=len(no_owner),
                owner_unconfirmed=len(unresolved),possible_min=0,possible_max=len(desks),
                max_no_desk_cap=len(timely),max_no_lag_or_cap=len(accepted),
                actual_service='unknown',owner_ids=' '.join(k for k in cases if k in accepted),
                waiting_ids=' '.join(k for k in cases if k in unresolved))


def referrals(units,cases):
    results, ledger = [],[]
    for review,owner,limit,order in product(REVIEWS,(0,1),BUDGETS,ORDERS):
        settings = dict(review=review,E_owner=owner,backup_limit=limit,order=order)
        events, skipped = simulate(units,cases,review,owner,limit,order)
        for d in LIMITS:
            results.append(dict(**settings,deadline=d,review_minutes=REVIEWS[review][0],
                                **endpoint(cases,events,d),all_dispatches=len(events),
                                batch_busy_minutes=REVIEWS[review][0]+10*len(events),
                                blocked_backup_ids=' '.join(skipped)))
        ledger.extend(dict(**settings,**e) for e in events)
    return results,ledger


def encode(rows):
    stream = StringIO()
    writer = csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def tables():
    public,fictional = inputs()
    workload = directory_scenarios(*public)
    cases,ledger = referrals(*fictional)
    return {name+'.csv':encode(rows) for name,rows in dict(directory=workload,comparison=cases,
                                                            dispatch=ledger).items()}


def run(new=None):
    data = tables()
    if new:
        new.mkdir(mode=0o700,exist_ok=False)
    for name, content in data.items():
        if new:
            with (new/name).open('xb') as f:
                f.write(content)
        else:
            require(content==(ROOT/'results'/name).read_bytes(),'Mismatch '+name)
        print('Created' if new else 'Matched',name,content.count(b'\n')-1,'data rows')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new',type=Path,help='Create a new local output folder')
    run(parser.parse_args().new)
