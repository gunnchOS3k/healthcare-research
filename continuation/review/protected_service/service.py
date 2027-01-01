"""Finite administrative allocation. Integer blocks and no overtime."""
from fractions import Fraction as F
from itertools import product
from typing import NamedTuple
from history import check

BUDGETS=(500,800,1400,2200)
TEACH=(0,8,16,24)
FLOORS=range(4)
RELIEF=(0,12,20)
LOSS=(0,8)
TARGETS=(0,32,64)
KEYS=('budget','teach_h','floor','relief_h','loss_h')


class Visit(NamedTuple):
    count:int
    usd:int
    hours:int
    vector:tuple


def menu(districts):
    for vector in product(*(range(1+int(r['capacity'])) for r in districts)):
        usd=sum(n*int(r['visit_usd']) for n,r in zip(vector,districts))
        cost=sum(int(r['staff_h'])*n+int(r['setup_h'])*(n>0) for n,r in zip(vector,districts))
        if cost<=16:
            yield Visit(sum(vector),usd,cost,vector)


def choice_map(districts):
    catalog=list(menu(districts))
    best={}
    for b,f,h in product(BUDGETS,FLOORS,range(17)):
        best[b,f,h]=max((p for p in catalog if p.usd<=b and min(p.vector)>=f and p.hours<=h),
                        key=lambda p:(p.count,-p.usd,p.vector),default=None)
    return best


def units(week,relief,loss):
    return week[1]+relief-loss*(week[0] in (4,8,12))


def solve(calendar,choices,budget,teach,floor,relief,loss):
    # For every exact cumulative count the remaining requests are determined.
    # Equal states differ only in additive objectives and the deterministic prefix.
    dp={0:(0,0,0,())}
    requests=0
    for row in calendar:
        week,_,mandatory,new=row
        requests+=new
        hours=units(row,relief,loss)-mandatory
        if hours<0:
            return {},week,'coverage'
        hours-=teach
        if hours<0:
            return {},week,'teaching'
        if choices[budget,floor,16] is None:
            return {},week,'district_budget'
        if choices[budget,floor,min(16,hours)] is None:
            return {},week,'district_time'
        following={}
        for amount,(visits,neg_sum,neg_cost,path) in dp.items():
            for research in range(min(hours//4,requests-amount)+1):
                v=choices[budget,floor,min(16,hours-research*4)]
                if not v:
                    break
                k=amount+research
                rank=(visits+v.count,neg_sum-(requests-k),neg_cost-v.usd,path+((research,*v.vector),))
                if k not in following or rank>following[k]:
                    following[k]=rank
        dp=following
    check(set(dp)==set(range(max(dp)+1)), 'Unexpected count gap')
    return dp,0,'ok'


def price_limits(v,k):
    # Compute the exact supporting interval for visits + price * blocks.
    low=max([F(0)]+[F(v[j]-v[k],k-j) for j in v if j<k])
    high=min((F(v[k]-v[j],j-k) for j in v if j>k),default=None)
    return low,high,int(high is None or low<=high)


def choose(dp,target):
    if target not in dp:
        return None
    # Larger research counts can never increase visits, by free disposal.
    return max(k for k in dp if dp[k][0]==dp[target][0] and k>=target)


def ledger(calendar,state,target,solution,lookup):
    params=dict(zip(KEYS,state))
    budget,teach,floor,relief,loss=state
    backlog=0
    for row,(r,a,b,c) in zip(calendar,solution[3]):
        w,_,base,new=row
        backlog+=new-r
        slot=lookup[a,b,c]
        paid=units(row,relief,loss)
        slack=paid-base-teach-4*r-slot.hours
        check(0<=backlog and 0<=slack and slot.usd<=budget and min(a,b,c)>=floor,'Impossible allocation')
        yield dict(**params,target=target,week=w,paid_h=paid,coverage_h=base,
                   research_in=new,research_blocks=r,backlog=backlog,A=a,B=b,C=c,
                   visits=slot.count,visit_h=slot.hours,visit_usd=slot.usd,slack_h=slack)


def experiment(districts,calendar):
    choices=choice_map(districts)
    lookup={v.vector:v for v in menu(districts)}
    all_states=list(product(BUDGETS,TEACH,FLOORS,RELIEF,LOSS))
    cache={s:solve(calendar,choices,*s) for s in all_states}
    grid,plans,frontier,compact=[],[],[],[]
    max_blocks=sum(r[3] for r in calendar)
    for state in all_states:
        budget,teach,floor,relief,loss=state
        controls=dict(zip(KEYS,state))
        dp,w,why=cache[state]
        no_teach=cache[budget,0,floor,relief,loss][0]
        exact={k:v[0] for k,v in dp.items()}
        for k in range(max_blocks+1):
            usable=k in dp
            if usable:
                low,high,support=price_limits(exact,k)
                efficient=int(k+1 not in dp or exact[k+1]<exact[k])
            frontier.append(dict(**controls,blocks=k,feasible=int(usable),visits=exact.get(k,''),
                                efficient=efficient if usable else '',weighted=support if usable else '',
                                price_min=str(low) if usable else '',
                                price_max=('unbounded' if high is None else str(high)) if usable else ''))
        for target in TARGETS:
            actual=choose(dp,target)
            ok=actual is not None
            cause='research' if dp and not ok else why
            row=dict(**controls,target=target,feasible=int(ok),visits='',blocks='',loss_teach='',
                     loss_research='',loss_both='',failure=cause,first_week=w or '',
                     max_blocks=max(dp,default=''),research_first_loss='',teaching_second_loss='',
                     visit_usd='',relief_usd=13*relief*45,backlog_sum='')
            if ok:
                visits,neg_sum,neg_cost,path=dp[actual]
                alone=dp[0][0]
                base=no_teach[0][0]
                research=no_teach[target][0]
                row.update(visits=visits,blocks=actual,loss_teach=base-alone,
                           loss_research=alone-visits,loss_both=base-visits,
                           research_first_loss=base-research,teaching_second_loss=research-visits,
                           visit_usd=-neg_cost,backlog_sum=-neg_sum)
                plans.extend(ledger(calendar,state,target,dp[actual],lookup))
            grid.append(row)
            if budget==1400 and teach<=16 and floor<=2 and relief>0:
                compact.append({k:v for k,v in row.items() if k in (*KEYS,'target','feasible','visits',
                                'blocks','loss_teach','loss_research','loss_both','failure','first_week')})
    return dict(service=compact,grid=grid,frontier=frontier,weeks=plans)
