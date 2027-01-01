"""PE-04 closure simulation. Reads frozen fictional controls only."""
import csv
import hashlib
import itertools
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent.parent
ORIGINAL = BASE / 'escalation'
PRIOR = HERE.parent / 'voice_response' / 'results'
SOURCE = ORIGINAL / 'PE-04' / 'inputs' / 'complaints.csv'
ROUTES = {'local': ('unit',0,0), 'local_delay': ('unit',120,0),
          'central_delay': ('central',120,0), 'rescue_delay': ('rescue',120,0),
          'charged_delay': ('central',120,30)}
WINDOW = 240

def read(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def write(p, rows):
    with p.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def check(b, detail):
    if not b:
        raise ValueError(detail)

def verify():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, name = line.split('  ', 1)
        check(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest, name)

def inputs():
    verify()
    scripted = {r['case']:r for r in read(HERE/'scripts.csv')}
    opening = {r['case']:int(r['opened']) for r in read(SOURCE)}
    check(len(opening)==12 and opening.keys()==scripted.keys(), 'script cases')
    prior = read(PRIOR/'cases.csv')
    check(len(prior)==1008 and all(r['resolution']=='unknown' for r in prior), 'prior changed')
    scenarios = {}
    for name, signature in ROUTES.items():
        cases = {}
        for r in prior:
            if (r['route'],int(r['A_start']),int(r['transfer'])) != signature:
                continue
            if (r['extra_window'],r['queue'])!=('60','fifo'):
                continue
            k = r['case']
            check(k not in cases, 'duplicate')
            s = scripted[k]
            first = int(r['response'])
            late = int(r['first_late_min'])
            follow = int(r['followup_end']) if late else None
            check(bool(late)==bool(r['followup_end']) and late==max(0,first-int(r['first_due'])),k)
            cases[k] = dict(opened=opening[k], first_due=int(r['first_due']), response=first,
                        late=late, follow=follow, source_resolution=r['resolution'],
                        eligible=(follow or first)+int(s['evidence_delay']),
                        work=int(s['first_work']), lag=int(s['reopen_lag'] or 0),
                        again=int(s['return_work'] or 0))
        check(cases.keys()==opening.keys(), 'incomplete case set')
        scenarios[name] = cases
    return scenarios

def schedule(cases, workers, rule):
    """Non-idling event replay. Job priority never consults future returns."""
    free = {i:0 for i in range(1,workers+1)}
    waiting = {k:(c['eligible'],1,c['work']) for k,c in cases.items()}
    events = {k:{} for k in cases}
    jobs = []
    while waiting:
        clock = max(min(free.values()),min(r[0] for r in waiting.values()))
        desk = min(i for i,v in free.items() if v<=clock)
        candidates = [k for k in waiting if waiting[k][0]<=clock]
        key = min(candidates, key=lambda k: (waiting[k][0] if rule=='ready' else cases[k]['opened'], k))
        eligible, step, cost = waiting.pop(key)
        end = clock+cost
        free[desk] = end
        jobs.append(dict(case=key,step=step,reviewer=desk,eligible=eligible,start=clock,end=end))
        events[key]['first' if step==1 else 'second'] = end
        c = cases[key]
        if step==1 and c['lag']:
            events[key]['back'] = end+c['lag']
            waiting[key] = (end+c['lag'],2,c['again'])
    return events,jobs

def seen(t,cut):
    return t if t is not None and t<=cut else None

def snapshot(k,c,events,cut):
    """Exclude all later events, including the future end of an active review."""
    origin = c['opened']
    check(origin + WINDOW <= cut and (c['follow'] or c['response'])<=cut, 'short follow-up')
    first, back, second = (seen(events.get(f),cut) for f in ('first','back','second'))
    elapsed = (first if first is not None else cut)-origin
    reopened_time = (second if second is not None else cut)-back if back is not None else 0
    state = 'pending' if first is None else 'resolved' if back is None else 'reopened' if second is None else 'reclosed'
    landmark = origin+WINDOW
    closed_240 = int(first is not None and first<=landmark)
    open_again = int(back is not None and back<=landmark and (second is None or second>landmark))
    complete = int(first is not None and first+WINDOW<=cut)
    returned = int(back is not None and back-first<=WINDOW)
    uncertain = int(first is not None and not complete and back is None)
    return dict(case=k, opened=origin,first_due=c['first_due'],response=c['response'],
        first_late_min=c['late'],followup_end=c['follow'],source_resolution=c['source_resolution'],
        eligible=seen(c['eligible'],cut),first=first,back=back,second=second,state=state,
        first_age=elapsed,first_event=int(first is not None),unresolved_min=elapsed+reopened_time,
        first_by_240=closed_240,closed_at_240=closed_240-open_again,full_window=complete,
        early_return=returned,unknown_return=uncertain)

def risk_table(records):
    ages = Counter((r['first_age'], r['first_event']) for r in records)
    at_risk = len(records)
    for t in sorted(set(a for a,_ in ages)):
        n, censored = ages[t,1],ages[t,0]
        yield dict(age=t,at_risk=at_risk,events=n,censored=censored,remaining=at_risk-n-censored)
        at_risk -= n+censored

def summarize(records, active, workers, cut):
    count = Counter(r['state'] for r in records)
    total = lambda f:sum(r[f] for r in records)
    busy = sum(j['observed_end']-j['start'] for j in active)
    closed = count['resolved']+count['reclosed']
    check(total('first_event')==closed+count['reopened'], 'state partition')
    check(busy<=workers*cut, 'capacity')
    return dict(cases=len(records),pending=count['pending'],resolved=count['resolved'],
        reopened=count['reopened'],reclosed=count['reclosed'],closed_now=closed,
        first_closures=total('first_event'),unresolved_min=total('unresolved_min'),
        first_by_240=total('first_by_240'),closed_at_240=total('closed_at_240'),
        mature=total('full_window'),mature_returns=sum(r['full_window']*r['early_return'] for r in records),
        return_min=total('early_return'),return_max=total('early_return')+total('unknown_return'),
        first_misses=sum(r['first_late_min']>0 for r in records),late_min=total('first_late_min'),
        busy=busy,idle=workers*cut-busy)

def calculate():
    result = {k:[] for k in ('decisions','cases','work','risk')}
    for name,cases in inputs().items():
        for workers,rule in itertools.product((1,2),('ready','opened')):
            events,jobs = schedule(cases, workers, rule)
            for cut in (480,960,1440):
                controls = dict(route=name,reviewers=workers,cut=cut,rule=rule)
                rows = [snapshot(k,cases[k],events[k],cut) for k in sorted(cases)]
                active = []
                for j in jobs:
                    if j['start']>=cut:
                        continue
                    d = j.copy()
                    finish = d.pop('end')
                    active.append(dict(**d,observed_end=min(cut,finish),complete=int(finish<=cut)))
                for group, values in [('cases',rows),('risk',risk_table(rows)),('work',active),
                                      ('decisions',[summarize(rows,active,workers,cut)])]:
                    result[group].extend(dict(**controls,**row) for row in values)
    return result

def package(out):
    # Rebuild from the original openings. No historical or hypothetical outcomes.
    design = re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',(HERE/'design.md').read_text())
    rules = design.split('Compare five inherited')[1]
    raw = {'complaints.csv':SOURCE.read_bytes(),'scripts.csv':(HERE/'scripts.csv').read_bytes(),
           'learn.md':(HERE/'learn.md').read_bytes(),
           'rules.md':('# Closure experiment\n\nCompare five inherited'+rules).encode()}
    with zipfile.ZipFile(out/'practice.zip','w') as archive:
        for key, data in sorted(raw.items()):
            zi = zipfile.ZipInfo(key, date_time=(2000,1,1,0,0,0))
            zi.create_system=3
            zi.external_attr=0o600 << 16
            archive.writestr(zi,data)

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    result = calculate()
    for key, rows in result.items():
        write(out/(key+'.csv'),rows)
    web = {key:result[key] for key in ('decisions','cases','risk')}
    encoded = json.dumps(web, separators=(',',':')).replace('<','\\u003c')
    (out/'index.html').write_text((HERE/'page.html.in').read_text().replace('__DATA__',encoded),encoding='utf-8')
    package(out)
    return {k:len(v) for k,v in result.items()}

if __name__=='__main__':
    print(build(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'))
