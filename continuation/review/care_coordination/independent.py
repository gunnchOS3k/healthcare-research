"""Separate reference checks for every reported scenario."""
from functools import lru_cache
from itertools import combinations,product
from prior import HERE,load,rows,check


def output(key):
    return rows(HERE/'results'/(key+'.csv'))


def keyed(dataset,n):
    out={}
    for r in dataset:
        out.setdefault(tuple(list(r.values())[:n]),[]).append(r)
    return out


def tick_check(tasks):
    details=keyed(output('transition_map'),4)
    for row in output('handoff'):
        key=tuple(list(row.values())[:4])
        fallback,gap,staff=map(int,key[:3])
        expected={r['task']:r for r in details[key]}
        # Known valid primaries and fallback exceptions independently read from tasks.csv.
        valid={'J1':20,'J5':70,'J6':150,'J10':60}
        early={'J3':10,'J4':20,'J7':15,'J9':20}
        for desk in ('Desk1','Desk2'):
            jobs=[]
            for i,t in enumerate(tasks):
                if t['backup_owner']!=desk:
                    continue
                k=t['task']
                release=early.get(k,fallback)
                if valid.get(k,999)<=fallback:
                    continue
                off=gap*(i//2)
                jobs.append((i,k,off+release,off+int(t['due']),int(t['backup_delay']),off+valid.get(k,999)))
            busy=[0]*staff
            starts={}
            for minute in range(500):
                waiting=[r for r in jobs if r[1] not in starts and r[2]<=minute<r[5]]
                if key[3]=='fifo':
                    waiting.sort(key=lambda r:(r[2],r[0]))
                else:
                    waiting.sort(key=lambda r:(r[3]<minute+r[4],r[3],r[2],r[0]))
                for slot in range(staff):
                    if busy[slot]<=minute and waiting:
                        _,k,_,_,length,_=waiting.pop(0)
                        starts[k]=minute
                        busy[slot]=minute+length
            for _,k,requested,due,length,primary in jobs:
                actual=expected[k]
                start=starts.get(k)
                finish=(start+length) if start is not None else 999
                at=min(finish,primary)
                owner=tasks[int(k[1:])-1]['owner'] if primary<=finish else desk
                check(actual['started']==('' if start is None else str(start)) and int(actual['requested'])==requested,
                      'Queue dispatch '+k)
                check(int(actual['accepted'])==at and actual['owner']==owner and
                      actual['state']==('late' if at>due else 'on time'),'Ownership '+k)
        check(expected['J8']['state']=='open' and expected['J8']['accepted']=='','No implied backup')
        check(expected['J1']['state']=='on time' and int(expected['J1']['accepted'])==20,'Early primary')
        if fallback==60:
            check(expected['J10']['owner']=='H1' and expected['J10']['requested']=='','Primary at deadline')
    return len(details)


def family_check(people,windows):
    table=keyed(output('appointments'),5)
    comparison={tuple(list(r.values())[:5]):r for r in output('scheduling')}
    for pair,duration,cap in product(combinations(windows,2),(45,60),(0,1)):
        names=[w['slot'] for w in pair]+['unplaced']
        pair_id='_'.join(names[:2])

        def solve(delay,base):
            @lru_cache(None)
            def visit(i,left,right,changes):
                if i==len(people):
                    return (0,0,0),[()]
                f=people[i]
                bus=f['mode']=='bus'
                best=None
                paths=[]
                for slot in (0,1,2):
                    move=int(base is not None and slot!=2 and slot!=base[i])
                    if slot!=2:
                        if base is not None and base[i]==2:
                            continue
                        if not (left,right)[slot] or move>changes:
                            continue
                        arrival=int(f['first_arrival'])+delay*bus
                        start=int(pair[slot]['start'])
                        if start<arrival or start+duration+int(f['return_minutes'])>int(f['caregiver_home_by']):
                            continue
                    score,rest=visit(i+1,left-(slot==0),right-(slot==1),changes-move)
                    candidate=(score[0]+(slot==2),score[1]+int(slot==2 and bus),score[2]+move)
                    if best is None or candidate<best:
                        best=candidate
                        paths=[]
                    if candidate==best:
                        paths.extend((slot,)+x for x in rest)
                return best,paths
            return visit(0,3,3,cap)

        initial=solve(0,None)[1]
        outcomes={s:[solve(d,s) for d in (0,20,45)] for s in initial}
        def score(s):
            totals=[r[0][0] for r in outcomes[s]]
            return max(totals),sum(totals),sum(r[0][2] for r in outcomes[s]),s
        for policy,plan in [('historical',min(initial)),('robust',min(initial,key=score))]:
            for index,d in enumerate((0,20,45)):
                key=(pair_id,str(duration),str(d),str(cap),policy)
                detail=table[key]
                row=comparison[key]
                expected,paths=outcomes[plan][index]
                check(tuple(names.index(x['original']) for x in detail)==plan and
                      tuple(names.index(x['final']) for x in detail)==min(paths),'Family-level assignment')
                check((int(row['retained']),int(row['retained_bus']),int(row['moves']),int(row['worst_retained']),
                       int(row['flexible_ceiling']),int(row['eligible_plans']))==
                      (8-expected[0],4-expected[1],expected[2],8-score(plan)[0],8-solve(d,None)[0][0],len(initial)),
                      'Retention or ceiling')
    return len(table)


def support_check():
    # One valid original file per gate at most under the exact required role.
    candidates={'v1':('E1','E7','E8','E4','E5','E6'),'v2':('E9','E10',None,'E11','E5','E12')}
    stage=lambda x:1 if int(x[1:])<=6 else (2 if int(x[1:])<=8 else 3)
    stress=keyed(output('losses'),4)
    records=keyed(output('appraisal'),4)
    for row in output('evidence'):
        key=tuple(list(row.values())[:4])
        version,period,privacy,group=key
        valid={f'G{i}':item for i,item in enumerate(candidates[version],1) if item and
               stage(item)<=int(period) and not (version=='v2' and privacy=='matched' and item=='E5')}
        check(len(valid)==int(row['supported']),'Intact count')
        values=[]
        for removed in stress[key]:
            files=set(removed['records'].split())
            expected={f'E{i}' for i in range(1,13) if stage(f'E{i}')<=int(period) and
                      (f'E{i}'==removed['missing'] if group=='record' else stage(f'E{i}')==int(removed['missing']))}
            check(files==expected,'Wrong removal')
            remain={k:v for k,v in valid.items() if v not in files}
            check(len(remain)==int(removed['supported']),'Support count')
            values.append((len(remain),int(removed['missing'].lstrip('E')),removed['missing'],remain))
        minimum,_,loss,left=min(values)
        check(minimum==int(row['worst_supported']) and loss==row['witness'],'Worst availability loss')
        for r in records[key]:
            check(r['intact']==valid.get(r['gate'],'none') and r['remaining']==left.get(r['gate'],'none'),
                  'Gate-level evidence')
    return len(stress),sum(map(len,stress.values()))


if __name__=='__main__':
    t,p,w,g,f=load()
    print('Minute-by-minute staffing scenarios',tick_check(t))
    print('Independent allocation scenarios',family_check(p,w))
    print('Evidence settings and losses',support_check())
