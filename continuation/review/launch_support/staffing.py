"""Protect a fixed set of departments through any one absence."""
from controls import TEAMS, SHIFTS
from itertools import combinations, product

POSTS=tuple(product(TEAMS,SHIFTS))
STATES=('none',*range(len(POSTS)),'reserve')


def subsets(collection):
    return [a for length in range(len(collection)+1) for a in combinations(collection,length)]


def name(i):
    return i if isinstance(i,str) else ' '.join(POSTS[i])


def show(posts):
    return ' | '.join(map(name,posts)) or 'none'


def day(counts,protected,loss,reserve,eligible):
    if loss not in STATES or (reserve!='on_call' and reserve not in eligible):
        raise ValueError('Invalid absence or reserve assignment')
    gaps=[i for i,v in enumerate(counts) if v<=int(loss==i)]
    who='unavailable' if loss=='reserve' else reserve
    if who=='on_call':
        allowed=[i for i in gaps if i in eligible]
        who=min(allowed,key=lambda i:POSTS[i][0] not in protected,default='unused')
    remaining=[i for i in gaps if i!=who]
    ready=''.join(t for t in TEAMS if all(POSTS[i][0]!=t for i in remaining))
    return who,remaining,ready


def experiment(w):
    base=tuple(w[k][s] for k,s in POSTS)
    choices=subsets([i for i,b in enumerate(base) if b<2])
    cases,roster,trace=[],[],[]
    for night,dispatch in product((0,1),('fixed','on_call')):
        eligible=[i for i,(_,s) in enumerate(POSTS) if s!='night' or night]
        options=[]
        for courses in choices:
            counts=tuple(b+int(i in courses) for i,b in enumerate(base))
            for group in subsets(TEAMS):
                protected=''.join(group)
                for reserve in (eligible if dispatch=='fixed' else ['on_call']):
                    checks=[]
                    for loss in STATES:
                        rec=day(counts,protected,loss,reserve,eligible)
                        if not all(k in rec[2] for k in protected):
                            break
                        checks.append(rec)
                    else:
                        options.append(((-len(group),len(courses),protected,courses,reserve),counts,checks))
        for seats in range(7):
            key=dict(course_seats=seats,night_relief=night,dispatch=dispatch)
            plan,counts,checks=min((r for r in options if r[0][1]<=seats),key=lambda r:r[0])
            neg,used,protected,courses,reserve=plan
            cases.append(dict(**key,guaranteed=-neg,sites=protected or 'none',seats_used=used,
                              train=show(courses),reserve_post=name(reserve),nominal_ready=len(checks[0][2]),
                              worst_gaps=max(len(r[1]) for r in checks)))
            for i,(k,s) in enumerate(POSTS):
                roster.append(dict(**key,team=k,shift=s,before=base[i],course=int(i in courses),
                                   planned=counts[i],protected=int(k in protected),
                                   fixed_reserve=int(i==reserve)))
            for loss,(who,gaps,ready) in zip(STATES,checks):
                trace.append(dict(**key,loss=name(loss),reserve_at=name(who),uncovered=len(gaps),
                                  remaining=show(gaps),covered_sites=ready or 'none',
                                  committed=protected or 'none',all_committed_covered=int(set(protected)<=set(ready))))
    return dict(coverage=cases,roster=roster,checkpoints=trace)
