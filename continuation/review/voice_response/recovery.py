"""PE-04. Retain missed initial deadlines and simulate a separate follow-up worker."""
from itertools import product
from common import OPS,check,read

DURATION = 20


def source():
    rows = read(OPS/'PE-04'/'inputs'/'complaints.csv')
    check(len(set(r['case'] for r in rows))==len(rows)==12,'Repeated complaint')
    cases = []
    for r in rows:
        opened, duration, limit = [int(r[k]) for k in ('opened','minutes','budget')]
        check(min(duration,limit)>0 and opened>=0 and r['unit'] in ('A','B'),'Complaint inputs')
        cases.append(dict(case=r['case'],unit=r['unit'],opened=opened,minutes=duration,budget=limit))
    return sorted(cases,key=lambda r:(r['opened'],r['case']))


def route(cases,policy,start_A,extra):
    free = {'A':start_A,'B':0}
    events = []
    for r in cases:
        local = r['unit']
        end = r['opened']+r['budget']
        begin = max(free[local],r['opened'])
        finish = begin + r['minutes']
        who = local
        if policy=='central' or (policy=='rescue' and finish>end):
            other = 'B' if local=='A' else 'A'
            alt = max(free[other],r['opened'])
            if alt+r['minutes']+extra<finish:
                begin,finish,who = alt,alt+r['minutes']+extra,other
        free[who] = finish
        events.append(dict(**r,assigned=who,redirected=int(who!=local),start=begin,due=end,
                          response=finish,elapsed=finish-r['opened'],late_min=max(0,finish-end)))
    return events


def sources():
    cases = source()
    previous = read(OPS/'results'/'PE-04.csv')
    old = read(OPS/'results'/'PE-04-trace.csv')
    ref = {(r['setting'],r['case']):r for r in old}
    check(len(previous)==21 and len(ref)==len(old)==252,'Prior complaint dimensions')
    def misses(events):
        return {e['case'] for e in events if e['late_min']}
    for r in previous:
        policy,_,_,away,_,transfer = r['setting'].split()
        away,transfer = int(away),int(transfer)
        cases_now = route(cases,policy,away,transfer)
        late = misses(cases_now)
        baseline = misses(route(cases,'unit',away,0))
        saved,added = baseline-late,late-baseline
        labor = sum(e['response']-e['start'] for e in cases_now)
        prior = [len(late),sum(e['unit']=='A' and e['late_min']>0 for e in cases_now),len(saved),len(added),
                 sum(e['late_min'] for e in cases_now),max(e['elapsed'] for e in cases_now),
                 sum(e['redirected'] for e in cases_now),labor]
        check(prior==list(map(int,list(r.values())[1:])),'Prior routing mismatch')
        for e in cases_now:
            label = 'saved' if e['case'] in saved else 'new miss' if e['case'] in added else 'unchanged'
            actual = ref[r['setting'],e['case']]
            check(actual['change']==label and all(actual[k]==str(v) for k,v in e.items()),'Routing trace mismatch')
        yield policy,away,transfer,cases_now,labor


def actions(case_events,window):
    return {e['case']:(e['response'],e['due']+window) for e in case_events if e['late_min']>0}


def assign(jobs,discipline):
    todo = dict(jobs)
    clock = 0
    log = {}
    while todo:
        clock = max(clock,min(r for r,d in todo.values()))
        ready = [k for k,(release,due) in todo.items() if release<=clock]
        if discipline=='fifo':
            choice = min(ready,key=lambda k:(todo[k][0],k))
        else:
            feasible = [k for k in ready if clock+DURATION<=todo[k][1]]
            choice = min(feasible or ready,key=lambda k:(todo[k][1],todo[k][0],k))
        _,due = todo.pop(choice)
        log[choice] = (clock,clock+DURATION,int(clock+DURATION<=due))
        clock+=DURATION
    return log


def oracle(jobs):
    """Earliest completion by subset, allowing infeasible tasks to be deferred."""
    items = list(jobs.values())
    earliest = {0:0}
    for mask in range(1<<len(items)):
        if mask not in earliest:
            continue
        for i,(release,due) in enumerate(items):
            if mask&(1<<i):
                continue
            finish = max(earliest[mask],release)+DURATION
            if finish<=due:
                candidate = mask|(1<<i)
                earliest[candidate] = min(earliest.get(candidate,finish),finish)
    return max(bin(mask).count('1') for mask in earliest)


def study():
    out,ledger = [],[]
    for route_name,away,transfer,events,labor in sources():
        for window,discipline in product((60,90),('fifo','feasible_due')):
            fields = dict(route=route_name,A_start=away,transfer=transfer,extra_window=window,queue=discipline)
            jobs = actions(events,window)
            log = assign(jobs,discipline)
            timely = sum(row[2] for row in log.values())
            ceiling = oracle(jobs)
            check(timely<=ceiling<=len(jobs),'Follow-up feasibility')
            out.append(dict(**fields,cases=len(events),first_late=len(jobs),followup_on_time=timely,
                       followup_late=len(jobs)-timely,oracle_on_time=ceiling,avoidable_late=ceiling-timely,
                       impossible_at_release=sum(release+DURATION>due for release,due in jobs.values()),
                       response_staff_minutes=labor,followup_staff_minutes=DURATION*len(jobs),
                       actual_resolution='unknown'))
            for e in events:
                k = e['case']
                start,end,ok = log.get(k,('','',''))
                ledger.append(dict(**fields,case=k,unit=e['unit'],response_agent=e['assigned'],
                            first_due=e['due'],response=e['response'],first_late_min=e['late_min'],
                            followup_due=jobs[k][1] if k in jobs else '',followup_start=start,
                            followup_end=end,followup_on_time=ok,resolution='unknown'))
    return out,ledger
