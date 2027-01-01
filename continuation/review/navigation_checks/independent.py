"""Check the saved tables without importing the follow-on models."""
from functools import lru_cache
from itertools import product
from controls import HERE,BASE,MORE,read,load,require


def table(key):
    return read(HERE/'results'/(key+'.csv'))


def schedules(steps):
    hours={r['step']:int(r['repair_h']) for r in steps}
    individual={'keyboard':set('24'),'reader':set('13'),'zoom':set('23')}
    for profile,modes in [('four',BASE),('seven',MORE)]:
        blockers={m:set().union(*(individual[k] for k in m.split('+'))) for m in modes}
        @lru_cache(None)
        def bound(left):
            if not left:
                return 0
            blocked=sum(bool(s & left) for s in blockers.values())
            return min(hours[i]*blocked+bound(left-{i}) for i in left)
        optimum=bound(frozenset(hours))
        scores={}
        for r in table('orders'):
            if r['profile']!=profile:
                continue
            sequence=r['sequence']
            require(sorted(sequence)==list('1234'),'Invalid schedule')
            remaining=set(sequence)
            cost=clock=delay=0
            for i in sequence:
                cost+=hours[i]*sum(bool(s & remaining) for s in blockers.values())
                clock+=hours[i]
                remaining.remove(i)
                for s in blockers.values():
                    if i in s and not s & remaining:
                        delay=max(delay,clock-sum(hours[k] for k in s))
            require([cost,delay]==[int(r['route_hours']),int(r['worst_delay'])],'Schedule arithmetic')
            scores[sequence]=(cost,delay)
        require(len(scores)==24 and min(scores.values())[0]==optimum,'Optimal repair order')
        picked={r['rule']:r for r in table('repairs') if r['profile']==profile}
        require(picked['minimum_wait']['sequence']==min(scores,key=lambda k:(scores[k],k)),'Waiting tie break')
        require(picked['minimum_delay']['sequence']==min(scores,key=lambda k:(scores[k][::-1],k)),'Delay tie break')
        for rule,row in picked.items():
            checks=[s for s in table('milestones') if s['profile']==profile and s['rule']==rule]
            require(sum(len(modes)-int(r['complete']) for r in checks)==int(row['route_hours']),'Wait by milestone')
            sets=[set(r['repaired']) if r['repaired']!='none' else set() for r in checks]
            require(all(a<=b for a,b in zip(sets,sets[1:])),'Repair undone')
            for tick,done in zip(checks,sets):
                require(sum(s<=done for s in blockers.values())==int(tick['complete']),'Wrong completed routes')
                require(sum(hours[i] for i in done)<=int(tick['hour']),'Effort cap')
                require(max(sum(s<=set(seq[:j]) for s in blockers.values()) for seq in scores for j in range(5)
                            if sum(hours[i] for i in seq[:j])<=int(tick['hour']))==int(tick['independent_ceiling']),'Ceiling')
    return len(table('orders'))


def language():
    current={'english':set(),'spanish':{2,4},'arabic':{1,2,3,5}}
    records=table('language_audit')
    detail={}
    for r in records:
        key=(r['language'],r['repair'],int(r['contacts']),r['policy'])
        detail.setdefault(key,[]).append(r)
    for r in table('guide'):
        repair=r['repair']
        fixed={'Original':set(),'Scheduling':{2,3},'All':set(range(1,6))}.get(repair)
        if fixed is None:
            fixed={int(repair[-1])}
        missing=current[r['language']]-fixed
        budget=int(r['contacts'])
        for policy,max_clear in [('single',-1),('run',0),('bridge',1)]:
            used=0
            skipped=5
            completed=0
            stopped=False
            for step,a in enumerate(detail[r['language'],repair,budget,policy],1):
                gap=step in missing
                if gap:
                    used+=int(skipped>max_clear)
                    skipped=0
                else:
                    skipped+=1
                tag='unreached' if stopped else ('stop' if used>budget else ('assisted' if gap else 'local'))
                require(a['status']==tag and int(a['gap'])==int(gap) and int(a['session'])==(used if gap else 0),
                        'Gap trace')
                stopped|=tag=='stop'
                completed+=int(not stopped)
            require([used,completed,int(completed==5)]==[int(r[policy+'_'+k]) for k in ('needed','completed','finished')],
                    'Contact total')
    return len(detail)


def portal():
    records=table('portal')
    for r in records:
        lost=r['loss'] in ('chosen','both')
        stale=lost and r['rule']=='blind'
        swapped=r['loss']=='chosen' and r['rule']=='substitute'
        fresh=r['loss']=='chosen' and r['rule']=='recheck' and r['retry']=='1'
        valid=not lost or fresh
        submit=valid or stale or swapped
        reviewed=(int(not lost or fresh or swapped or stale) if r['moment']=='review' else 1+int(fresh))
        require(list(map(int,[r[k] for k in ('reviews','reselections','attempted','stale','substituted','valid')]))
                ==[reviewed,int(fresh),int(submit),int(stale),int(swapped),int(valid)],'Time decision')
        require(r['result']==('stopped' if not submit else 'Friday 10:00' if swapped or fresh else 'Thursday 14:00'),
                'Time displayed')
    return len(records)


def combined():
    linked=table('linked')
    for row in linked:
        cases=[r for r in table('test_cases') if r['profile']=='four' and r['rule']==row['rule']]
        matched=0
        for case,lang in product(cases,['english','spanish','arabic']):
            ready=int(case['first_complete'])<=int(row['hour'])
            language_pass=lang!='arabic' or row['repair']=='Original'
            matched+=int(ready and language_pass and row['retry']=='1')
        require(matched==int(row['combinations']),'Linked task mismatch')
    return len(linked)


if __name__=='__main__':
    print('Repair schedules',schedules(load()[0]))
    print('Guide paths',language())
    print('Portal controls',portal())
    print('Combined comparisons',combined())
