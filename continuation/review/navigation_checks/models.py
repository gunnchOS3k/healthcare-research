"""Three independent experiments and a logical intersection for classroom practice."""
from itertools import permutations,product
from controls import BASE,MORE,LANGS,require

FIXES={'Original':set(),**{f'Step {i}':{i} for i in range(1,6)},'Scheduling':{2,3},'All':set(range(1,6))}
POLICIES=('single','run','bridge')
SLOTS=('Thursday 14:00','Friday 10:00')
LOSSES=('none','chosen','other','both')
MOMENTS=('review','confirm')


def evaluate(order,cost,blocks):
    end={}
    hour=0
    for step in order:
        hour+=cost[step]
        end[step]=hour
    first={k:max(end[i] for i in v) for k,v in blocks.items()}
    delay=max(first[k]-sum(cost[i] for i in v) for k,v in blocks.items())
    return dict(order=''.join(order),route_hours=sum(first.values()),worst_delay=delay,opens=first,end=end)


def sequence(steps):
    summary,checks,trace,all_orders=[],[],[],[]
    cost={r['step']:int(r['repair_h']) for r in steps}
    require(set(cost)==set('1234') and min(cost.values())>0,'Invalid repair hours')
    for profile,modes in [('four',BASE),('seven',MORE)]:
        blocks={k:{r['step'] for r in steps if any(int(r[token]) for token in k.split('+'))} for k in modes}
        candidates=[evaluate(o,cost,blocks) for o in permutations(cost)]
        ceiling={h:max(sum(t<=h for t in c['opens'].values()) for c in candidates)
                 for h in range(sum(cost.values())+1)}
        lower=sum(len(modes)-c for c in ceiling.values())
        for c in candidates:
            all_orders.append(dict(profile=profile,sequence=c['order'],route_hours=c['route_hours'],
                                   worst_delay=c['worst_delay']))
        rules={'step_order':candidates[0],
               'shortest':evaluate(sorted(cost,key=lambda i:(cost[i],i)),cost,blocks),
               'minimum_wait':min(candidates,key=lambda x:(x['route_hours'],x['worst_delay'],x['order'])),
               'minimum_delay':min(candidates,key=lambda x:(x['worst_delay'],x['route_hours'],x['order']))}
        for rule,c in rules.items():
            key=dict(profile=profile,rule=rule)
            summary.append(dict(**key,sequence=c['order'],route_hours=c['route_hours'],
                                worst_delay=c['worst_delay'],hourly_floor=lower,
                                excess_over_floor=c['route_hours']-lower,
                                first_open=min(c['opens'].values()),all_open=max(c['opens'].values())))
            for mode in modes:
                best=sum(cost[i] for i in blocks[mode])
                checks.append(dict(**key,mode=mode,blockers=''.join(sorted(blocks[mode])),
                                   earliest=best,first_complete=c['opens'][mode],delay=c['opens'][mode]-best))
            for hour,best in ceiling.items():
                repaired={i for i,t in c['end'].items() if t<=hour}
                complete=sum(v<=hour for v in c['opens'].values())
                trace.append(dict(**key,hour=hour,repaired=''.join(sorted(repaired)) or 'none',
                                  complete=complete,independent_ceiling=best,gap=best-complete,
                                  first_blocks=' | '.join(k+' '+min(blocks[k]-repaired,default='0') for k in modes)))
    return dict(repairs=summary,test_cases=checks,milestones=trace,orders=all_orders)


def support(labels,language,repair,contacts,policy):
    require(language in LANGS and repair in FIXES and contacts in (0,1,2) and policy in POLICIES,'Bad guide option')
    last=None
    events=used=assisted=stop=0
    path=[]
    reach={'single':0,'run':1,'bridge':2}[policy]
    for n,label in enumerate(labels,1):
        gap=language!='english' and label['missing_'+language]=='1' and n not in FIXES[repair]
        if gap:
            if last is None or n-last>reach:
                events+=1
            last=n
        if stop:
            status='unreached'
        elif not gap:
            status='local'
        elif events<=contacts:
            used=events
            assisted+=1
            status='assisted'
        else:
            status='stop'
            stop=n
        path.append(dict(step=n,gap=int(gap),session=events if gap else 0,status=status))
    return dict(needed=events,used=used,assisted=assisted,first_stop=stop,
                completed=stop-1 if stop else 5,finished=int(not stop)),path


def language_study(labels):
    grid,log=[],[]
    for language,repair,contacts in product(LANGS,FIXES,(0,1,2)):
        key=dict(language=language,repair=repair,contacts=contacts)
        row=dict(**key)
        for policy in POLICIES:
            outcome,path=support(labels,language,repair,contacts,policy)
            for field in ('needed','completed','finished'):
                row[policy+'_'+field]=outcome[field]
            log.extend(dict(**key,policy=policy,**r) for r in path)
        grid.append(row)
    return dict(guide=grid,language_audit=log)


def portable(chosen,loss,moment,rule,retry):
    require(chosen in SLOTS and loss in LOSSES and moment in MOMENTS and retry in (0,1)
            and rule in ('blind','substitute','recheck'),'Invalid time scenario')
    choices=[x for x in SLOTS if loss=='none' or (loss=='chosen' and x!=chosen) or (loss=='other' and x==chosen)]
    explicit=True
    retried=False
    attempt=chosen
    if chosen not in choices and rule!='blind':
        attempt=None
        if choices and (rule=='substitute' or retry):
            attempt=choices[0]
            explicit=rule=='recheck'
            retried=explicit
    submitted=attempt is not None
    return dict(remaining=len(choices),withdrawn=int(chosen not in choices),
                reviews=int(moment=='confirm')+int(submitted and (moment=='review' or retried)),
                reselections=int(retried),attempted=int(submitted),stale=int(submitted and attempt not in choices),
                substituted=int(not explicit),valid=int(attempt in choices and explicit),result=attempt or 'stopped')


def portal_study():
    outcomes=[]
    for loss,moment,rule,retry in product(LOSSES,MOMENTS,('blind','substitute','recheck'),(0,1)):
        result=portable(SLOTS[0],loss,moment,rule,retry)
        mirror=portable(SLOTS[1],loss,moment,rule,retry)
        require({k:v for k,v in result.items() if k!='result'}=={k:v for k,v in mirror.items() if k!='result'},
                'Selection asymmetry')
        outcomes.append(dict(loss=loss,moment=moment,rule=rule,retry=retry,**result))
    return dict(portal=outcomes)


def combined(tables):
    cases=[]
    for row in tables['milestones']:
        if row['profile']!='four':
            continue
        for repair,retry in product(('Original','Step 2'),(0,1)):
            languages=sum(r['run_finished'] for r in tables['guide'] if r['repair']==repair and r['contacts']==2)
            portal=next(r['valid'] for r in tables['portal'] if r['rule']=='recheck' and r['loss']=='chosen'
                        and r['moment']=='confirm' and r['retry']==retry)
            cases.append(dict(rule=row['rule'],hour=row['hour'],repair=repair,retry=retry,
                              routes=row['complete'],languages=languages,recheck_completed=portal,
                              combinations=row['complete']*languages*portal,possible=12))
    return dict(linked=cases)
