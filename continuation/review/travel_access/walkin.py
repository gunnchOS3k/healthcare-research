"""Conditional opportunity screens. No service or itinerary is verified."""
from itertools import product
from records import check

STRESS=('main','lost_return3','return_plus15','long_visit','register_only',
        'no_early_wait','outbound_link_lost','return_link_lost','no_intake')
INF=10**6


def ready(trip,hours,L,stress='main'):
    check(L>=5 and stress in STRESS,'Unsupported scenario')
    opening,closing=hours
    a,b=trip[2]+5,trip[2]+30+L
    check(opening<closing,'Invalid service window')
    first,last=max(opening,a),max(opening,b)
    total=240 if stress=='long_visit' else 180
    min_ready=first+120+5+10
    max_ready=last+total+L+10+15*(stress=='return_plus15')
    if stress in ('outbound_link_lost','return_link_lost','no_intake'):
        gate=stress
    elif max(0,opening-a)>(0 if stress=='no_early_wait' else 90):
        gate='early_wait'
    elif last>closing:
        gate='registration'
    elif last+total>closing and stress!='register_only':
        gate='completion'
    else:
        gate='timing'
    return dict(row=trip[0],first_entry=first,last_entry=last,early_idle=max(0,opening-a),
                latest_finish=last+total,min_ready=min_ready,max_ready=max_ready,gate=gate)


def need(a,b,returns,policy):
    check(0<=a<=b and policy in ('flexible','fixed') and tuple(sorted(set(returns)))==returns,'Bad interval')
    if not returns or b>returns[-1]:
        return INF
    if policy=='fixed':
        return next(t for t in returns if t>=b)-a
    # The supremum occurs at a or immediately after a return strictly before b.
    first=next(t for t in returns if t>=a)-a
    return max([first]+[v-u for u,v in zip(returns,returns[1:]) if a<=u<b])


def options(times,grid):
    check(grid in (0,1,5,15),'Bad grid')
    yield None
    if grid:
        yield from (t for t in range(times[0],times[-1]+1) if t%grid==0 and t not in times)


def show(value):
    return 'impossible' if value==INF else value


def name(t):
    return 'none' if t is None else t


def analyze(trips,hours,L,grid,policy,stress='main'):
    base=dict(day=hours[0],link_cap=L,grid=grid,choice=policy,stress=stress)
    intervals=[ready(t,hours[1],L,stress) for t in trips]
    times=tuple(t[3] for t in trips if stress!='lost_return3' or t[0]!=3)
    trace=[]
    ranked=[]
    for t in options(times,grid):
        returns=times if t is None else tuple(sorted((*times,t)))
        waits=[need(r['min_ready'],r['max_ready'],returns,policy) if r['gate']=='timing' else INF for r in intervals]
        second=sorted(waits)[1]
        passed=[w for w in waits if w<=90]
        only=0
        for w,r in zip(waits,intervals):
            if r['gate']=='timing' and w>90 and policy=='flexible':
                endpoints=(r['min_ready'],r['max_ready'])
                only+=int(all(any(0<=back-x<=90 for back in returns) for x in endpoints))
        tie=(t is not None,t or 0)
        trace.append(dict(**base,extra=name(t),**{'wait'+str(i):show(v) for i,v in enumerate(waits,1)},
                          wait_for_two=show(second),protected_90=len(passed),endpoint_false_90=only))
        ranked.append(((second,*tie),(-len(passed),max(passed,default=0),*tie),trace[-1]))
    top=min(ranked,key=lambda r:r[0])[2]
    best=min(ranked,key=lambda r:r[1])[2]
    possible=top['wait_for_two']!='impossible'
    result=dict(**base,wait_for_two=top['wait_for_two'],extra_for_two=top['extra'] if possible else 'none',
                protected_90=best['protected_90'],extra_at_90=best['extra'],
                peak_at_90=max((best['wait'+str(i)] for i in range(1,5)
                    if best['wait'+str(i)]!='impossible' and best['wait'+str(i)]<=90),default='none'),
                schedules=len(trace),verified_routes=0)
    return result,trace,intervals


def exercise(trips,windows):
    allrows,trace,intervals=[],[],[]
    for day,L,grid,policy in product(windows,(15,30,45),(0,1,5,15),('fixed','flexible')):
        scenarios=STRESS if (day,L,grid,policy)==('Tue',30,15,'flexible') else ('main',)
        for case in scenarios:
            summary,options_,spans=analyze(trips,(day,windows[day]),L,grid,policy,case)
            allrows.append(summary)
            trace.extend(options_)
            if case!='main' or (grid==0 and policy=='fixed'):
                intervals.extend(dict(day=day,link_cap=L,stress=case,**r) for r in spans)
    return dict(travel=allrows,schedules=trace,intervals=intervals)
