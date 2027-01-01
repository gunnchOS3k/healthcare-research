"""Competing crews for finite training and record repair."""
from functools import lru_cache
from fractions import Fraction as F
from itertools import combinations, product
from math import ceil
from controls import TEAMS


def requirements(h,resolved,t,q,weight):
    rows=[]
    for k,m in zip(TEAMS,resolved):
        r=h[k]
        n,b=r['eligible'],r['quality_checked']
        a,y=r['training_recorded']+m,r['quality_pass']
        if not (n>0 and b>0 and 0<=m<=r['training_missing'] and 0<=a<=n and 0<=y<=b):
            raise ValueError('Impossible resolved count')
        x=max(0,ceil(F(n*t,100))-a)
        z=max(0,ceil(F(b*q,100))-y)
        rows.append(dict(team=k,confirmed=a,passed=y,training_needed=x,quality_needed=z,
                         score=weight*F(a,n)+(100-weight)*F(y,b),packets=ceil(F(x,5))+ceil(F(z,5))))
    return rows


@lru_cache(None)
def allocate(jobs,crews,order):
    if crews not in (1,2) or len(jobs)!=3 or min(jobs)<0:
        raise ValueError('Invalid work queue')
    pending=tuple(i for i in (order or (0,1,2)) if jobs[i])
    if not pending:
        return 0,0,()
    n=min(len(pending),crews)
    options=(pending[:n],) if order else combinations(pending,n)
    candidates=[]
    for group in options:
        rest=tuple(v-int(i in group) for i,v in enumerate(jobs))
        wait,end,path=allocate(rest,crews,order)
        candidates.append((wait+len(pending),end+1,(tuple(sorted(group)),)+path))
    return min(candidates)


def detail(keys,rows,order,result,scorecard,timeline,summaries):
    wait,finish,plan=result
    complete=[0,0,0]
    todo=[[r['training_needed'],r['quality_needed']] for r in rows]
    for week,group in enumerate(plan,1):
        for slot,i in enumerate(group,1):
            field=int(todo[i][0]==0)
            amount=min(5,todo[i][field])
            todo[i][field]-=amount
            complete[i]=week
            timeline.append(dict(**keys,week=week,crew=slot,team=TEAMS[i],
                                 focus=('training','quality')[field],items=amount,
                                 training_left=todo[i][0],quality_left=todo[i][1],
                                 clears=int(sum(todo[i])==0)))
    for i,r in enumerate(rows):
        scorecard.append({**keys,**r,'score':float(r['score']),'rank':order.index(i)+1,
                          'ready_now':int(not r['packets']),'week_ready':complete[i]})
    summaries.append(dict(**keys,raw_first=TEAMS[order[0]],
                          eligible_first=next((TEAMS[i] for i in order if not complete[i]),'none'),
                          team_weeks=wait,weeks_to_all=finish,A_week=complete[0],B_week=complete[1],C_week=complete[2]))


def experiment(h):
    cards,trace,summary,bounds=[],[],[],[]
    maxima=tuple(h[k]['training_missing'] for k in TEAMS)
    for (t,q),w,crews in product(((85,80),(95,95)),(25,50,75),(1,2)):
        keys=dict(training_floor=t,quality_floor=q,training_weight=w,crews=crews)
        losses=[]
        for m in product(*(range(v+1) for v in maxima)):
            rows=requirements(h,m,t,q,w)
            jobs=tuple(r['packets'] for r in rows)
            order=tuple(sorted(range(3),key=lambda i:-rows[i]['score']))
            ranked=allocate(jobs,crews,order)
            best=allocate(jobs,crews,None)
            losses.append((ranked[0]-best[0],ranked[1]-best[1]))
            if m in ((0,0,0),maxima):
                for rule,result in [('score',ranked),('minimum_wait',best)]:
                    detail(dict(**keys,records='all' if m==maxima else 'none',rule=rule),
                           rows,order,result,cards,trace,summary)
        bounds.append(dict(**keys,profiles=len(losses),strict_wait_gain=sum(a>0 for a,b in losses),
                           equal_wait_earlier_finish=sum(a==0 and b>0 for a,b in losses),
                           tied_both=sum(a==0 and b==0 for a,b in losses),
                           max_team_weeks_saved=max(a for a,b in losses),
                           min_finish_gain=min(b for a,b in losses),max_finish_gain=max(b for a,b in losses)))
    return dict(remediation=summary,scorecard=cards,timeline=trace,profiles=bounds)
