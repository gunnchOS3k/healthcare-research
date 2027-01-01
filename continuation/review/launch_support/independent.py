"""Alternative checks of the three objectives using only fixture and saved CSVs."""
from functools import lru_cache
from itertools import product,combinations
from controls import HERE,TEAMS,SHIFTS,inputs,read


def require(condition,label):
    if not condition:
        raise ValueError('Independent check failed: '+label)


def output(key):
    return read(HERE/'results'/(key+'.csv'))


@lru_cache(None)
def deadline_bound(work,limit):
    # Enumerate deadlines. For every subset the available team-to-week links
    # offer sum(min(crews, eligible teams)) slots. This is the sum of its
    # largest "limit" deadlines. Every valid schedule must satisfy each cut.
    subsets=[part for n in (1,2,3) for part in combinations(range(3),n)]
    bounds=[]
    for dates in product(*(range(j,sum(work)+1) if j else [0] for j in work)):
        if all(sum(work[i] for i in part)<=sum(sorted(dates[i] for i in part)[-limit:]) for part in subsets):
            bounds.append((sum(dates),max(dates)))
    return min(bounds)


def score_check(h):
    anchors={tuple(list(r.values())[:6]):r for r in output('remediation')}
    require(len(anchors)==48,'missing anchor')
    total=0
    for row in output('profiles'):
        t,q,weight,crews=map(int,list(row.values())[:4])
        losses=[]
        for m in product(range(6),range(11),range(5)):
            training=[h[k]['training_recorded']+extra for k,extra in zip(TEAMS,m)]
            quality=[h[k]['quality_pass'] for k in TEAMS]
            # All three eligible and reviewed denominators are exactly 100.
            work=tuple((max(t-a,0)+4)//5+(max(q-b,0)+4)//5 for a,b in zip(training,quality))
            order=sorted(range(3),key=lambda i:-(weight*training[i]+(100-weight)*quality[i]))
            # Rank policy as static list scheduling on the next free crew.
            free=[0]*crews
            dates=[0,0,0]
            for i in order:
                if work[i]:
                    slot=free.index(min(free))
                    free[slot]+=work[i]
                    dates[i]=free[slot]
            optimum=deadline_bound(work,crews)
            losses.append((sum(dates)-optimum[0],max(dates)-optimum[1]))
            if m in ((0,0,0),(5,10,4)):
                base=tuple(map(str,(t,q,weight,crews)))+(('none' if m[0]==0 else 'all'),)
                rank,best=[anchors[base+(rule,)] for rule in ('score','minimum_wait')]
                require(dates==[int(rank[k+'_week']) for k in TEAMS],'rank dates')
                require(optimum==(int(best['team_weeks']),int(best['weeks_to_all'])),'deadline lower bound')
                require(rank['raw_first']==TEAMS[order[0]],'leader')
            total+=1
        require([len(losses),sum(a>0 for a,b in losses),sum(a==0 and b>0 for a,b in losses),
                 losses.count((0,0)),max(a for a,b in losses),min(b for a,b in losses),max(b for a,b in losses)]
                ==list(map(int,list(row.values())[4:])),'training profile count')
    return total


def staffing_check(w):
    rows=output('coverage')
    for row in rows:
        budget,night=map(int,(row['course_seats'],row['night_relief']))
        plans=[]
        for n in range(4):
            for protected in combinations(TEAMS,n):
                required=0
                candidates=0
                forced=0
                possible=True
                for k,s in product(protected,SHIFTS):
                    regular=w[k][s]
                    if regular>=2:
                        continue
                    if s=='night' and not night:
                        if not regular:
                            possible=False
                        required+=1
                    else:
                        candidates+=1
                        if not regular:
                            forced+=1
                if row['dispatch']=='fixed':
                    # Every vulnerable cell needs two staff except the reserve post.
                    possible &= forced<=1
                    required+=forced+max(0,candidates-1)
                else:
                    # Single-day disruption can strike just one vulnerable post.
                    required+=forced
                if possible and required<=budget:
                    plans.append((-n,required,''.join(protected) or 'none'))
        expect=min(plans)
        require(expect==(-int(row['guaranteed']),int(row['seats_used']),row['sites']),'robust subset')
    return len(rows)


def phase_check(d):
    sheets=output('rollout')
    for row in sheets:
        first,loss,capacity,rule=list(row.values())[:4]
        capacity=int(capacity)
        active,seen=set(),set()
        inflow=[]
        attendance=[]
        for i in range(1,6):
            # Enumerated local cutoffs at the frozen threshold. Only C fails
            # the stressed connection once A is repaired and B has support.
            allowed=set()
            if i!=int(loss):
                allowed.add('C')
            if i>=3 or (i==2 and first=='A'):
                allowed.add('A')
            if i>=3 or (i==2 and first=='B'):
                allowed.add('B')
            active &= allowed
            pool=allowed-active
            if pool:
                if rule=='new_first' and pool-seen:
                    pool-=seen
                active.add(next(k for k in 'CAB' if k in pool))
                seen |= active
            attendance.append(len(active))
            inflow.append(sum(d[k]['offline_tasks'] for k in set(TEAMS)-active))
        # Cumulative inflow minus capacity for every possible busy interval.
        carry=[max([0]+[sum(inflow[a:b])-capacity*(b-a) for a in range(b)]) for b in range(1,6)]
        require([sum(inflow),max(carry),carry[-1],sum(carry)]==[int(row[f]) for f in
                ('manual_tasks','peak','terminal','backlog_sum')],'queue arithmetic')
        levels=[]
        for cap in range(141):
            queue=[]
            for load in inflow:
                queue.append(max(0,(queue[-1] if queue else 0)+load-cap))
            levels.append((queue[-1],max(queue)))
        require([next(i for i,r in enumerate(levels) if r[j]==0) for j in (0,1)]==
                [int(row['min_clear_by_end']),int(row['min_no_carry'])],'integer capacity')
        require(attendance.index(3)+1==int(row['first_all']) and
                max(j+2 for j,v in enumerate(attendance) if v<3)==int(row['final_all']),'launch timing')
    return len(sheets)


def main():
    h,w,d=inputs()
    print('HS-03 profiles across control settings',score_check(h))
    print('HW-04 optimal protected sets',staffing_check(w))
    print('DH-04 waves checked by path',phase_check(d))


if __name__=='__main__':
    main()
