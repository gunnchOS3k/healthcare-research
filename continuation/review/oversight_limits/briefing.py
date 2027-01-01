"""Compare the frozen facts first. Then bound separate reallocations of late labels."""
from controls import PERIODS,AREAS,compare,decision
from itertools import product

BUDGETS=(0,1,2,3,4,6)


def factual(briefs,sources):
    tasks,log=[],[]
    for i,b in briefs.items():
        s=sources[i]
        defects=compare(b,s)
        own,reference=decision(b),decision(s)
        key=dict(brief=i,period=b['period'],area=b['area'])
        tasks.append(dict(**key,registered_late=s['late'],registered_scheduled=s['scheduled'],
                          brief_late=b['late'],brief_scheduled=b['scheduled'],source_scope=s['scope'],
                          brief_scope=b['scope'] or 'missing',expected=reference,reported=b['recommendation'],
                          from_brief=own,correct_fields=4-len(defects),wrong_action=int(reference!=b['recommendation']),
                          masked=int(reference!=own and own==b['recommendation']),scope_gap=int('scope' in defects),
                          faulty=int(bool(defects))))
        for field in defects:
            expected=reference if field=='rule' else s[field]
            recorded=b['recommendation'] if field=='rule' else b[field] or 'missing'
            effect={'rule':'wrong action','scope':'context lost'}.get(field)
            if not effect:
                effect='changes implied action' if decision({**b,field:s[field]})!=own else 'count only'
            log.append(dict(**key,field=field,expected=expected,recorded=recorded,effect=effect))
    return tasks,log


def study(briefs,sources):
    tasks,log=factual(briefs,sources)
    by_key={(b['period'],b['area']):i for i,b in briefs.items()}
    overview,witness=[],[]
    for area,budget in product(('all',*AREAS),BUDGETS):
        keys=dict(area=area,swap_budget=budget)
        possible={}
        # For each spent amount and error count retain one path with those exact coordinates.
        paths={(0,0):()}
        for p in PERIODS:
            steps=[]
            for x in range(-budget,budget+1):
                state=[]
                for loc,delta in [('East',x),('West',-x)]:
                    i=by_key[p,loc]
                    val=int(sources[i]['late'])+delta
                    if val<0 or val>int(sources[i]['scheduled']):
                        break
                    if area in ('all',loc):
                        error=decision({**sources[i],'late':val})!=briefs[i]['recommendation']
                        state.append((i,error))
                else:
                    for i,error in state:
                        possible.setdefault(i,set()).add(error)
                    steps.append((x,sum(e for _,e in state)))
            updated={}
            for (spent,wrong),path in paths.items():
                for shift,missed in steps:
                    new=spent+abs(shift),wrong+missed
                    if new[0]<=budget:
                        updated.setdefault(new,path+(shift,))
            paths=updated
        totals={}
        for endpoint,direction in [('min',1),('max',-1)]:
            spent,wrong=min(paths,key=lambda z:(direction*z[1],z[0]))
            totals[endpoint]=wrong
            witness.append(dict(**keys,bound=endpoint,wrong=wrong,spent=spent,
                                **dict(zip(PERIODS,paths[spent,wrong]))))
        selected=[r for r in tasks if r['brief'] in possible]
        overview.append(dict(**keys,briefs=len(selected),source_wrong=sum(r['wrong_action'] for r in selected),
                             masked=sum(r['masked'] for r in selected),
                             always_wrong=sum(v=={True} for v in possible.values()),
                             uncertain=sum(len(v)>1 for v in possible.values()),
                             possible_individually=sum(True in v for v in possible.values()),
                             min_wrong=totals['min'],max_wrong=totals['max']))
    return dict(brief_audit=overview,scored_tasks=tasks,factual_log=log,allocations=witness)
