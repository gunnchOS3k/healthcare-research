"""Private administrative reservation test. Strict separation of visibility and scoring."""
from itertools import product
from pathlib import Path
from collections import defaultdict
import csv,sys,hashlib

BASE=Path(__file__).resolve().parent
COMM=BASE.parents[1]/'community'
PREV=BASE.parent/'directory_referral/results'
REFRESH={'none':(0,''),'B':(20,'B'),'D':(20,'D'),'B+D':(40,'BD'),'D_failed':(20,'')}
ORDERS=('ascending','descending')
RULES=('queue','stale','handoff')
KEYS=('review','E_owner','backup_limit','order')
PRIMARY=('none',0,5,'ascending')
PICK=120
END=480

def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def ok(valid,key):
    if not valid:
        raise ValueError(key)

def get_inputs():
    for line in (BASE/'inputs.sha256').read_text().splitlines():
        sha,name=line.split('  ',1)
        ok(hashlib.sha256((BASE/name).read_bytes()).hexdigest()==sha,name)
    return ({r['unit']:r for r in read(COMM/'routing.csv')},
            {r['case']:r for r in read(COMM/'referrals.csv')})

def compatible(q,u):
    return all(q[k] and q[k]==u[k] for k in ('group','language'))

def historical(units,cases):
    saved=read(COMM/'results/CP-04.csv')
    trace=read(COMM/'results/trace.csv')
    ok(saved==read(BASE.parents[1]/'labs/CP-04/comparison.csv'),'lab')
    ledger={(r['setting'],r['case']):r for r in trace}
    for row in saved:
        title=row['setting']
        deadline=int(title.split()[-2])
        limit=int(title.split(',')[1].split()[0]) if title.startswith('Fallback') else 0
        late=sent=0
        waiting=[]
        for key,q in cases.items():
            r=ledger.pop((title,key))
            trail=[]
            elapsed=tries=0
            owner=None
            for stage in (('first','backup') if limit else ('first',)):
                z=q[stage]
                u=units[z]
                if limit and int(u['age_days'])>limit:
                    status='stale'
                elif not compatible(q,u):
                    status='incompatible or incomplete'
                else:
                    elapsed+=int(u['delay'])
                    tries+=1
                    if u['reply']=='no':
                        status='rejected'
                    elif not u['owner']:
                        status='owner missing'
                    else:
                        status='accepted by '+u['owner']
                        owner=elapsed
                trail.append(z+' '+status)
                if owner:
                    break
            timely=bool(owner and owner<=deadline)
            if not timely:
                waiting.append(key)
            late+=bool(owner and owner>deadline)
            sent+=tries
            ok((r['trail'],r['owner_minute'],int(r['attempts']),int(r['on_time']))==
               (' / '.join(trail),str(owner or ''),tries,int(timely)),r)
        ok((int(row['on_time']),int(row['late']),int(row['no_owner']),int(row['attempts']),row['detail'])==
           (len(cases)-len(waiting),late,len(waiting)-late,sent,'Review '+' '.join(waiting)),title)
    ok(not ledger,'unmatched traces')
    return len(saved),len(trace)

def replay(units,cases,key):
    review,owner,slots,order=key
    clock,updated=REFRESH[review]
    events=[]
    blocked=[]
    tasks=[]
    def eligible(q,step):
        z=q[step]
        return compatible(q,units[z]) and (int(units[z]['age_days'])<=30 or z in updated)
    for case,q in cases.items():
        for stage in ('first','backup'):
            if eligible(q,stage):
                tasks.append((0,case,stage))
                break
    while tasks:
        event=min(tasks,key=lambda e:(e[0],int(e[1][1:])*(1 if order=='ascending' else -1)))
        tasks.remove(event)
        ready,case,stage=event
        if stage=='backup':
            if not slots:
                blocked.append(case)
                continue
            slots-=1
        z=cases[case][stage]
        unit=units[z]
        start=max(clock,ready)
        clock=start+10
        response=clock+int(unit['delay'])
        name=('synthetic_E' if owner and z=='E' else unit['owner']) if unit['reply']=='yes' else ''
        events.append(dict(case=case,stage=stage,unit=z,ready=ready,start=start,sent=clock,
                           received=response,reply=unit['reply'],owner=name))
        if not name and stage=='first' and eligible(cases[case],'backup'):
            tasks.append((response,case,'backup'))
    return events,blocked

def status(cases,events,t):
    by_id=defaultdict(list)
    for e in events:
        by_id[e['case']].append(e)
    def disposition(k):
        times=[e['received'] for e in by_id[k] if e['owner']]
        if times:
            return 'named' if min(times)<=t else 'late'
        return 'no_name' if by_id[k] else 'unsent'
    return {k:disposition(k) for k in cases}

def prior(units,cases):
    original,trace=historical(units,cases)
    events=read(PREV/'dispatch.csv')
    summaries=read(PREV/'comparison.csv')
    batches={}
    records=[]
    results=[]
    for key in product(REFRESH,(0,1),(0,2,5,10),ORDERS):
        prefix=dict(zip(KEYS,key))
        work=REFRESH[key[0]][0]
        batch,blocked=replay(units,cases,key)
        batches[key]=batch
        records.extend(dict(**prefix,**r) for r in batch)
        for t in (PICK,END):
            state=status(cases,batch,t)
            named=[k for k,s in state.items() if s=='named']
            others=[k for k in cases if k not in named]
            sent=[r for r in batch if r['sent']<=t]
            replies=[r for r in sent if r['received']<=t]
            timely=[r for r in replies if r['received']<=t-60 and r['owner']]
            desks=len({r['owner'] for r in timely})
            used=len({r['case'] for r in sent})
            heard=len({r['case'] for r in replies})
            results.append(dict(**prefix,deadline=t,review_minutes=work,requests=len(cases),
                attempts_sent=len(sent),backup_sent=sum(r['stage']=='backup' for r in sent),
                sent_cases=used,receipt_cases=heard,owner_cases=len(named),unsent=len(cases)-used,
                sent_no_reply=used-heard,replied_no_owner=heard-len(named),owner_unconfirmed=len(others),
                possible_min=0,possible_max=desks,max_no_desk_cap=len(timely),max_no_lag_or_cap=len(named),
                actual_service='unknown',owner_ids=' '.join(named),waiting_ids=' '.join(others),
                all_dispatches=len(batch),batch_busy_minutes=work+10*len(batch),blocked_backup_ids=' '.join(blocked)))
    for rows,saved,label in [(records,events,'events'),(results,summaries,'summaries')]:
        ok([{k:str(v) for k,v in r.items()} for r in rows]==saved,label)
    log=[dict(target=s,checked=n,differences=0) for s,n in
         [('original plus lab',original),('original traces',trace),('shared batches',len(batches)),
          ('shared events',len(events)),('shared summaries',len(summaries))]]
    return batches,log

def visible(cases,units,review,events,lag):
    state={k:'no_send_yet' for k in cases}
    for event in sorted(events,key=lambda e:e['sent']):
        if event['sent']>PICK:
            continue
        if event['received']+lag>PICK:
            tag='awaiting'
        elif event['reply']=='no':
            tag='refusal'
        elif event['owner']:
            tag='named'
        else:
            tag='yes_no_owner'
        state[event['case']]=tag
    active=REFRESH[review][1]
    return {k:(state[k],int(units[q['first']]['age_days'])>30 and q['first'] not in active)
            for k,q in cases.items()}

def reserve(snapshot,rule,direction):
    def priority(k):
        state,aged=snapshot[k]
        high=(rule=='handoff' and state=='yes_no_owner') or (rule=='stale' and aged)
        return (not high,int(k[1:])*(1 if direction=='ascending' else -1))
    return sorted((k for k in snapshot if snapshot[k][0]!='named'),key=priority)

def evaluate(order,unresolved,slots):
    selected=order[:slots]
    caught=len(set(selected)&unresolved)
    return dict(picked=' '.join(selected),open_at_deadline=len(unresolved),
                captured=caught,missed=len(unresolved)-caught,reserved_on_named=len(selected)-caught,
                hindsight_max=min(slots,len(unresolved)),min_places_all=max((order.index(k)+1 for k in unresolved),default=0))

def cohort():
    data={r['measure']:r['reported'] for r in read(BASE/'cohort.csv')}
    get=lambda k:int(data[k])
    def possible(n,percent):
        t=int(percent.replace('.',''))
        return ' '.join(str(k) for k in range(n+1) if (2000*k+n)//(2*n)==t) or 'none'
    n=get('referrals')
    c=get('admitted')
    excluded=n-c
    reasons=sum(get(k) for k in ('already_supported','declined','awaited_placement'))
    return [dict(question='referrals_to_caseload',base=n,printed_percent=data['admission_percent'],
                 compatible_count=possible(n,data['admission_percent'])),
            dict(question='nonadmissions_unaccounted_if_distinct',base=excluded,printed_percent='',
                 compatible_count=excluded-reasons)]+[
            dict(question='connection_among_'+k,base=get(k),printed_percent=data['connection_percent'],
                 compatible_count=possible(get(k),data['connection_percent'])) for k in ('discharged','discharge_discussion')]

def practice_check():
    for line in (BASE/'practice_inputs.sha256').read_text().splitlines():
        h,p=line.split('  ',1)
        ok(hashlib.sha256((BASE/p).read_bytes()).hexdigest()==h,p)
    rows=read(BASE/'practice_counts.csv')
    out=[]
    for group in ('total','practice_sum'):
        use=[r for r in rows if (r['practice']=='total')==(group=='total')]
        n,c=(sum(int(r[k]) for r in use) for k in ('referrals','closed'))
        out.append(dict(basis=group,referrals=n,closed=c,closure_percent=f'{100*c/n:.1f}'))
    return out

def build():
    units,cases=get_inputs()
    batches,controls=prior(units,cases)
    choices=[]
    sensitivity=[]
    summary=[]
    example=[]
    for key,batch in batches.items():
        prefix=dict(zip(KEYS,key))
        after=status(cases,batch,END)
        unresolved={k for k,v in after.items() if v!='named'}
        # Each report remains visible at equality and disappears one minute later.
        cuts=sorted({0,121}|{PICK+1-r['received'] for r in batch if r['received']<=PICK})
        views=[(a,b-1,visible(cases,units,key[0],batch,a)) for a,b in zip(cuts,cuts[1:])]
        for tie,rule in product(ORDERS,RULES):
            controls_key=dict(**prefix,tie=tie,rule=rule)
            ranked=[(a,b,reserve(snapshot,rule,tie)) for a,b,snapshot in views]
            metrics=[evaluate(order,unresolved,2) for _,_,order in ranked]
            choices.append(dict(**controls_key,**metrics[0]))
            summary.append(dict(**controls_key,initial_captured=metrics[0]['captured'],
                          first_change=next((a for (a,_,_),m in zip(ranked,metrics)
                                  if m['captured']!=metrics[0]['captured']),'none'),
                          worst_captured=min(r['captured'] for r in metrics),
                          best_captured=max(r['captured'] for r in metrics),
                          max_places_all=max(r['min_places_all'] for r in metrics)))
            if key==PRIMARY and tie=='ascending':
                for k,(state,aged) in views[0][2].items():
                    example.append(dict(rule=rule,case=k,visible_at_120=state,stale=int(aged),
                          reserved=int(k in ranked[0][2][:2]),actual_480=after[k],actual_service='unknown'))
            for a,b,order in ranked:
                sensitivity.append(dict(**controls_key,lag=a,through=b,ranking=' '.join(order),
                    captured_by_places=' '.join(str(evaluate(order,unresolved,n)['captured']) for n in range(11)),
                    **evaluate(order,unresolved,2)))
    return dict(controls=controls,comparison=choices,stress=summary,
                intervals=sensitivity,example=example,cohort=cohort(),practice=practice_check())

def save(dest):
    tables=build()
    dest.mkdir(parents=True,exist_ok=True)
    for name,rows in tables.items():
        with (dest/(name+'.csv')).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    return {k:len(v) for k,v in tables.items()}

if __name__=='__main__':
    print(save(Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'results'))
