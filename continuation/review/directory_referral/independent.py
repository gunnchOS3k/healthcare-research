"""Separate field-cost and minute-by-minute checks. Does not import the study implementations."""
import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]/'community'


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def field_check():
    directory = {r['page']:r for r in rows(BASE/'directory.csv')}
    codes = rows(BASE/'codes.csv')
    settings = rows(ROOT/'results'/'directory.csv')
    for r in settings:
        per_region = {}
        costs = {}
        for page in codes:
            label = page['page']
            d = directory[label]
            valid = (r['masked']=='0' and
                (date.fromisoformat(r['as_of']) - date.fromisoformat(d['audited_utc'])).days<=30)
            values = [page[q] for q in ('intake','language','group')]
            missing = 3 if not valid else values.count('0')+int(r['coding']=='strict')*values.count('?')
            check(missing>=1,'Current fixture requires an unresolved field on every page')
            per_region.setdefault(d['region'],[]).append(missing)
            costs[label] = missing
        # A failure can remove any one newly completed page. To keep both regions, duplicate each region.
        threshold = sum(min(v) for v in per_region.values())
        hedge = sum(sum(sorted(v)[:2]) for v in per_region.values())
        remaining = int(r['checks'])
        feasible = 0
        for cost in sorted(costs.values()):
            if remaining<cost:
                break
            feasible+=1
            remaining-=cost
        check(tuple(int(r[k]) for k in ('best_complete','guaranteed_one_failure',
                 'min_both_regions','min_both_regions_one_failure')) ==
                 (feasible,max(0,feasible-1),threshold,hedge),r)
    return len(settings)


def clock_run(units,requests,review,assigned,permits,order):
    enabled = set(review.split('+')) if review in ('B','D','B+D') else set()
    busy_to = 20*({'B+D':2,'none':0}.get(review,1))
    pending = {k:('first',0) for k in requests}
    ledger = []
    blocked = []
    replies = {}
    def okay(r,stage):
        k = r[stage]
        u = units[k]
        return bool(u['group'] and u['language'] and u['group']==r['group'] and
                    u['language']==r['language'] and (k in enabled or int(u['age_days'])<=30))
    for minute in range(2501):
        for case in replies.pop(minute,[]):
            pending[case] = ('backup',minute)
        for case,(stage,at) in list(pending.items()):
            q = requests[case]
            if not okay(q,stage):
                if stage=='first' and okay(q,'backup'):
                    pending[case] = ('backup',at)
                else:
                    del pending[case]
        if not pending and not replies:
            break
        if minute<busy_to:
            continue
        while pending:
            key = min(pending,key=lambda k:(pending[k][1],int(k[1:])*(1 if order=='ascending' else -1)))
            stage,at = pending.pop(key)
            if stage=='backup':
                if permits==0:
                    blocked.append(key)
                    continue
                permits-=1
            keyunit = requests[key][stage]
            unit = units[keyunit]
            sent = busy_to = minute+10
            due = sent+int(unit['delay'])
            owner = 'synthetic_E' if assigned and keyunit=='E' else unit['owner']
            if unit['reply']!='yes':
                owner = ''
            if not owner and stage=='first':
                replies.setdefault(due,[]).append(key)
            ledger.append((key,stage,keyunit,str(at),str(minute),str(sent),str(due),unit['reply'],owner))
            break
    check(not pending and not replies,'Independent clock ended early')
    return ledger, blocked


def referrals_check():
    units = {r['unit']:r for r in rows(BASE/'routing.csv')}
    requests = {r['case']:r for r in rows(BASE/'referrals.csv')}
    outcomes = rows(ROOT/'results'/'comparison.csv')
    batches = {}
    for r in rows(ROOT/'results'/'dispatch.csv'):
        key = tuple(list(r.values())[:4])
        batches.setdefault(key,[]).append(tuple(list(r.values())[4:]))
    seen = {}
    for r in outcomes:
        key = tuple(list(r.values())[:4])
        review,assigned,limit,order = key
        if key not in seen:
            seen[key] = clock_run(units,requests,review,int(assigned),int(limit),order)
        actual,blocked = seen[key]
        check(actual==batches[key] and blocked==r['blocked_backup_ids'].split(),key)
        horizon = int(r['deadline'])
        timing = [t for t in actual if int(t[5])<=horizon]
        responses = [t for t in timing if int(t[6])<=horizon]
        owner = [t for t in responses if t[-1]]
        eligible = [t for t in owner if int(t[6])+60<=horizon]
        groups = [len({e[0] for e in step}) for step in (timing,responses,owner,eligible)]
        maximum = len({e[-1] for e in eligible})
        check([int(r[col]) for col in ('sent_cases','receipt_cases','owner_cases','max_no_desk_cap',
                 'possible_max','possible_min')]==groups+[maximum,0],r)
        check(r['actual_service']=='unknown','Service flag changed')
    return len(seen),len(outcomes),sum(map(len,batches.values()))


if __name__=='__main__':
    print('Verified directory scenarios',field_check())
    print('Verified dispatch batches, cutoff summaries and event rows',*referrals_check())
