"""Keep separate clocks for the two legs and model release times within each desk."""
from itertools import product
from prior import check


def prepare(r,timer,stagger):
    check(r['reply'] in ('yes','no','none') and bool(r['delay'])==(r['reply']!='none'),'Missing primary timing')
    check(bool(r['backup_delay'])==bool(r['backup_owner']),'Incomplete backup definition')
    offset=stagger*(int(r['case'][1:])-1)
    primary=int(r['delay']) if r['delay'] else None
    valid=r['reply']=='yes' and bool(r['owner']) and '+' not in r['owner']
    request=None if valid and primary<=timer else timer
    if primary is not None and not valid:
        request=min(primary,timer)
    return dict(id=int(r['task'][1:]),offset=offset,deadline=offset+int(r['due']),
                release=offset+request if request is not None else None,
                primary=primary+offset if valid else None,
                length=int(r['backup_delay']) if r['backup_delay'] else None,
                start=None,end=None,worker=None,status='not requested' if request is None else
                'no backup named' if not r['backup_owner'] else 'queued')


def dispatch(pool,workers,rule):
    free=[0]*workers
    queue=[r for r in pool if r['status']=='queued']
    while queue:
        index=free.index(min(free))
        t=max(free[index],min(j['release'] for j in queue))
        for j in queue:
            if j['primary'] is not None and j['primary']<=t:
                j['status']='primary before start'
        queue=[j for j in queue if j['status']=='queued']
        released=[j for j in queue if j['release']<=t]
        if not released:
            continue
        def rank(j):
            base=(j['release'],j['id'])
            return base if rule=='fifo' else (int(t+j['length']>j['deadline']),j['deadline'],*base)
        job=min(released,key=rank)
        free[index]=t+job['length']
        job.update(start=t,end=free[index],worker=index+1,status='served')
        queue.remove(job)


def simulate(tasks,timer,stagger,workers,rule):
    check(timer>0 and stagger>=0 and workers>0 and rule in ('fifo','feasible_due'),'Invalid queue')
    key=dict(fallback=timer,stagger=stagger,workers_per_desk=workers,rule=rule)
    jobs=[prepare(r,timer,stagger) for r in tasks]
    for leg in ('unit_to_facility','facility_to_home'):
        pool=[j for r,j in zip(tasks,jobs) if r['transition']==leg]
        check(len({r['backup_owner'] for r in tasks if r['transition']==leg and r['backup_owner']})==1,'Desk mapping')
        dispatch(pool,workers,rule)
    log=[]
    for row,job in zip(tasks,jobs):
        def blank(n):
            return '' if n is None else n
        primary,backup=job['primary'],job['end']
        candidates=[(time,i,role) for i,(time,role) in enumerate(((primary,row['owner']),(backup,row['backup_owner'])))
                    if time is not None]
        at,_,owner=min(candidates,default=(None,None,''))
        state='open' if at is None else 'late' if at>job['deadline'] else 'on time'
        log.append(dict(**key,case=row['case'],leg=row['transition'],task=row['task'],item=row['item'],
                        sent=job['offset'],due=job['deadline'],primary_at=blank(primary),requested=blank(job['release']),
                        desk=row['backup_owner'],worker=blank(job['worker']),started=blank(job['start']),
                        reply=blank(backup),dispatch=job['status'],owner=owner,accepted=blank(at),
                        state=state,needs_reconciliation=int(len(candidates)==2),
                        service_minutes=job['length'] if backup is not None else 0))
    gaps=[r for r in log if r['state']!='on time']
    return dict(**key,deadline_gaps=len(gaps),affected_cases=len(set(r['case'] for r in gaps)),
                late=sum(r['state']=='late' for r in gaps),open=sum(r['state']=='open' for r in gaps),
                requests=sum(r['requested']!='' for r in log),starts=sum(r['started']!='' for r in log),
                suppressed=sum(r['dispatch']=='primary before start' for r in log),
                desk_minutes=sum(r['service_minutes'] for r in log),
                duplicate_replies=sum(r['needs_reconciliation'] for r in log)),log


def study(tasks):
    summary,logs=[],[]
    for options in product((30,60),(0,15,30),(1,2,3,4),('fifo','feasible_due')):
        row,trace=simulate(tasks,*options)
        summary.append(row)
        logs.extend(trace)
    return dict(handoff=summary,transition_map=logs)
