"""Fix the household cohort before realizing the travel delay."""
from itertools import product,combinations
from prior import check

DELAYS=(0,20,45)


def feasible(people,pair,length,delay):
    routes=[]
    for f in people:
        earliest=int(f['first_arrival'])+delay*int(f['mode']=='bus')
        latest=int(f['caregiver_home_by'])-int(f['return_minutes'])-length
        routes.append(tuple(i for i,r in enumerate(pair) if earliest<=int(r['start'])<=latest))
    return routes


def assignments(people,pair,length,delay):
    check(len(pair)==2 and length>0 and delay>=0,'Invalid window choices')
    options=feasible(people,pair,length,delay)
    available=[]
    for seq in product(*(x+(2,) for x in options)):
        if all(seq.count(i)<=int(w['capacity']) for i,w in enumerate(pair)):
            placed=len(people)-seq.count(2)
            bus=sum(x!=2 and f['mode']=='bus' for f,x in zip(people,seq))
            available.append((placed,bus,seq))
    return sorted(available,key=lambda s:(-s[0],-s[1],s[2]))


def adjust(start,options,cap):
    # A previously unassigned family cannot join. A dropped place is a loss, not a move.
    paths=[]
    for placed,bus,seq in options:
        if any(i==2 and j!=2 for i,j in zip(start,seq)):
            continue
        moves=sum(i!=j and j!=2 for i,j in zip(start,seq))
        if moves<=cap:
            paths.append((-placed,-bus,moves,seq))
    return min(paths)


def study(people,windows):
    summary,trace=[],[]
    for pair,length in product(combinations(windows,2),(45,60)):
        names=[r['slot'] for r in pair]+['unplaced']
        label='_'.join(names[:2])
        paths={d:assignments(people,pair,length,d) for d in DELAYS}
        placed,bus,historical=paths[0][0]
        choices=[s for p,t,s in paths[0] if (p,t)==(placed,bus)]
        for cap in (0,1):
            plans={s:{d:adjust(s,paths[d],cap) for d in DELAYS} for s in choices}
            def rank(s):
                values=list(plans[s].values())
                return max(x[0] for x in values),sum(x[0] for x in values),sum(x[2] for x in values),s
            best=min(choices,key=rank)
            for delay,(policy,start) in product(DELAYS,[('historical',historical),('robust',best)]):
                key=dict(windows=label,duration=length,bus_delay=delay,move_limit=cap,plan=policy)
                neg,nb,moves,final=plans[start][delay]
                summary.append(dict(**key,initial=placed,initial_bus=bus,retained=-neg,retained_bus=-nb,
                                    lost=placed+neg,moves=moves,worst_retained=-rank(start)[0],
                                    flexible_ceiling=paths[delay][0][0],eligible_plans=len(choices)))
                possible=feasible(people,pair,length,delay)
                for f,i,j,opts in zip(people,start,final,possible):
                    change='outside initial' if i==2 else 'lost' if j==2 else 'moved' if i!=j else 'kept'
                    trace.append(dict(**key,family=f['family'],mode=f['mode'],
                                      earliest=int(f['first_arrival'])+delay*(f['mode']=='bus'),
                                      latest=int(f['caregiver_home_by'])-int(f['return_minutes'])-length,
                                      feasible=' '.join(names[k] for k in opts) or 'none',
                                      original=names[i],final=names[j],status=change,
                                      return_at=int(pair[j]['start'])+length+int(f['return_minutes']) if j<2 else '',
                                      home_by=f['caregiver_home_by']))
    return dict(scheduling=summary,appointments=trace)
