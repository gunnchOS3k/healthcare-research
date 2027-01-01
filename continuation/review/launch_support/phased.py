"""Recheck local gates, assign one start per wave and retain outstanding work."""
from collections import deque
from itertools import product
from math import ceil
from fractions import Fraction as F
from controls import TEAMS


def simulate(d,first,loss,capacity,priority):
    if first not in ('A','B') or loss not in (0,2,3,4) or capacity<=0 or priority not in ('volume','new_first'):
        raise ValueError('Invalid timing or launch rule')
    key=dict(first_repair=first,loss_wave=loss,manual_capacity=capacity,priority=priority)
    active=set()
    ever=set()
    phases,barriers,queue=[],[],deque()
    loads=[]
    for w in range(1,6):
        restored=w>=(2 if first=='A' else 3)
        extra=w>=(2 if first=='B' else 3)
        eligible=set()
        checks={}
        for k in TEAMS:
            r=d[k]
            if not (0<r['total'] and 3<=r['success']<=r['total'] and r['support']>=0 and r['offline_tasks']>=0):
                raise ValueError('Inconsistent local checks')
            n=r['support']+int(k=='B' and extra)
            hits=min(r['total'],r['success']+5*int(k=='A' and restored)-3*int(w==loss))
            issues=[]
            if n<2:
                issues.append('support')
            if 100*hits<95*r['total']:
                issues.append('connectivity')
            if not issues:
                eligible.add(k)
            checks[k]=(n,hits,issues)
        paused=active-eligible
        active &= eligible
        def rank(k):
            return int(priority=='new_first' and k in ever),-d[k]['offline_tasks'],k
        selected=min(eligible-active,key=rank,default=None)
        restart=int(selected in ever)
        if selected:
            active.add(selected)
            ever.add(selected)
        loads.append(sum(d[k]['offline_tasks'] for k in TEAMS if k not in active))
        before=sum(n for _,_,n in queue)
        for k in TEAMS:
            n,hits,issues=checks[k]
            if k not in active:
                queue.append([w,k,d[k]['offline_tasks']])
                if not issues:
                    issues.append('activation slot')
            barriers.append(dict(**key,wave=w,team=k,support=n,success=hits,checks=d[k]['total'],
                                 barrier=' + '.join(issues) or 'clear',active=int(k in active),
                                 offline_arrivals=d[k]['offline_tasks']*int(k not in active)))
        remaining=capacity
        while queue and remaining:
            count=min(queue[0][2],remaining)
            queue[0][2]-=count
            remaining-=count
            if not queue[0][2]:
                queue.popleft()
        phases.append(dict(**key,wave=w,paused=''.join(sorted(paused)) or 'none',
                           activated=selected or 'none',restart=restart,active=''.join(sorted(active)) or 'none',
                           opening=before,arrivals=loads[-1],processed=capacity-remaining,
                           backlog=sum(n for _,_,n in queue),oldest_open_wave=queue[0][0] if queue else 0))
    clearance=max(ceil(F(sum(loads[i:]),len(loads)-i)) for i in range(len(loads)))
    summary=dict(**key,manual_tasks=sum(loads),peak=max(p['backlog'] for p in phases),
                 terminal=phases[-1]['backlog'],backlog_sum=sum(p['backlog'] for p in phases),
                 min_clear_by_end=clearance,min_no_carry=max(loads),
                 first_all=next((p['wave'] for p in phases if p['active']=='ABC'),'none'),
                 final_all=next((i+1 for i in range(len(phases)) if all(p['active']=='ABC' for p in phases[i:])),'none'),
                 restarts=sum(p['restart'] for p in phases))
    return summary,phases,barriers


def experiment(d):
    recap,rows,register=[],[],[]
    for args in product('AB',(0,2,3,4),(50,70,100),('volume','new_first')):
        r,phases,barriers=simulate(d,*args)
        recap.append(r)
        rows.extend(phases)
        register.extend(barriers)
    return dict(rollout=recap,phases=rows,barriers=register)
