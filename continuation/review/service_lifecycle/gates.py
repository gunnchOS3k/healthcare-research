"""An 'eligible' result permits discussion only in this fictional exercise."""
from itertools import product
from common import confirm,source,put

GATES = tuple('G'+str(i) for i in range(1,7))
DAYS = range(15,91)


def index(updates=True):
    data = {k:{} for k in GATES}
    rows = source('RA-05/dossier.csv')
    if updates:
        rows.extend(source('RA-05/additions.csv'))
    for row in rows:
        d = int(row['review_day'])
        history = data[row['gate']]
        if d<0 or d in history:
            raise ValueError('Ambiguous review day')
        history[d] = row
    return data


def evaluate(data,meeting,valid,lead,horizon):
    for gate,hist in data.items():
        cutoff = meeting-lead
        date = max((d for d in hist if d<=cutoff),default=None)
        if date is None:
            yield (gate,next(iter(hist.values()))['topic'],'','','','','','absent',0)
            continue
        r = hist[date]
        age = meeting+horizon-date
        failures = []
        if not r['record']:
            failures.append('no record')
        if not r['steward']:
            failures.append('no owner')
        if r['result']!='verified':
            failures.append(r['result'] or 'unrated')
        if age>valid:
            failures.append('stale')
        yield (*r.values(),age,' / '.join(failures),int(not failures))


def control():
    summary,trace = [],[]
    for updates,day,limit in product((0,1),(15,25,45,55),(30,60)):
        name = f'updates {updates} day {day} valid {limit}d'
        records = list(evaluate(index(updates),day,limit,0,0))
        trace.extend((name,*r) for r in records)
        held = sum(1-r[-1] for r in records)
        summary.append((name,held,int(not held),sum(r[-3]>limit for r in records),
                        1-records[1][-1],1-records[4][-1]))
    return [confirm('RA-05',summary),confirm('RA-05-trace',trace)]


def windows(eligible):
    spans = []
    for d in eligible:
        if not spans or spans[-1][1]!=d-1:
            spans.append([d,d])
        else:
            spans[-1][1] = d
    return spans


def run(out):
    index_by_gate = index()
    summary,calendar,dossier,spans = [],[],[],[]
    for key in product((30,60),(0,5,10),(0,7,14)):
        validity,lead,horizon = key
        eligible,today = [],[]
        for d in DAYS:
            checks = list(evaluate(index_by_gate,d,*key))
            if all(r[-1] for r in evaluate(index_by_gate,d,validity,lead,0)):
                today.append(d)
            holds = [r[0] for r in checks if not r[-1]]
            if not holds:
                eligible.append(d)
            calendar.append((*key,d,d-lead,d+horizon,int(d in today),int(not holds),len(holds),
                             '+'.join(holds) or 'none'))
            if d in (15,25,29,30,31,43,45,50,55,57,80):
                dossier.extend((*key,d,d-lead,d+horizon,*r) for r in checks)
        intervals = windows(eligible)
        spans.extend((*key,a,b,b-a+1) for a,b in intervals)
        for cadence in (1,7,14):
            agenda = range(15,91,cadence)
            dates = [d for d in agenda if d in eligible]
            count = sum(d in today for d in agenda)
            summary.append((*key,cadence,len(agenda),len(eligible),len(intervals),len(dates),
                            min(dates,default=-1),max(dates,default=-1),count,count-len(dates)))
    prefix = 'valid_days lead_days horizon '
    put(out,'RA-05',prefix+'cadence meetings eligible_days windows eligible_meetings first_day last_day '
        'date_only horizon_losses',summary)
    put(out,'windows',prefix+'first_day last_day length',spans)
    put(out,'calendar',prefix+'meeting cutoff required_through date_only discussion_only held_gates blocked',calendar)
    put(out,'dossier',prefix+'meeting cutoff required_through gate topic record review_day result steward '
        'age_at_end reason passed',dossier)
