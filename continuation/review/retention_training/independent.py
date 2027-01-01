"""Separate finite enumerations of feasible histories and instructor activities."""
from collections import defaultdict
from itertools import product
from controls import HERE,read,check,load


def table(name,fields,n):
    rows=read(HERE/'results'/(name+'.csv'))
    index={tuple(r[k] for k in fields):r for r in rows}
    check(len(rows)==len(index)==n,'Invalid table size or duplicate key '+name)
    return index


def equal(row,**kwargs):
    for field,correct in kwargs.items():
        check(row[field]==str(correct),f'{row}, {field} should be {correct}')


def workforce():
    fields=['cohort','transfer_cap','verified_x']
    results=table('retention',fields,204)
    witnesses=table('witnesses',fields,204)
    alignment=table('alignment',['cohort'],5)
    for group,miss in zip('yzqrs',('none','event','role','months','none')):
        equal(alignment[group,],reference='x',mismatch=miss,action='compare' if miss=='none' else 'hold')
    completions=0
    # Explicit literal counts from the six-row input. No bound formulas or rounding for decisions.
    for group,n,job_stays,job_exits,missing in [('y',120,104,12,4),('s',80,53,20,7)]:
        for cap in range(job_exits+1):
            rows=[]
            for resolved in range(6):
                key=group,str(cap),str(resolved)
                diffs=set()
                w=witnesses[key]
                obtained=set()
                for tx,tc in product(range(9),range(job_exits+1)):
                    if tx+tc>cap:
                        continue
                    for mx,mc in product(range(resolved,6),range(missing+1)):
                        a=87+tx+mx
                        b=job_stays+tc+mc
                        diffs.add(100*b-n*a)
                        obtained.add((a,b,tx,tc))
                        completions+=1
                equal(w,cohort_n=n,x_n=100)
                for tag,expected in [('low',min(diffs)),('high',max(diffs))]:
                    values=tuple(int(w[tag+'_'+f]) for f in ('x','cohort','x_transfers','cohort_transfers'))
                    check(values in obtained and values[1]*100-n*values[0]==expected, 'Witness not attainable')
                row=results[key]
                status='lower' if all(q<0 for q in diffs) else 'higher' if all(q>0 for q in diffs) else 'unresolved'
                equal(row,order=status,gap_low_pp=f'{min(diffs)/n:.4f}',gap_high_pp=f'{max(diffs)/n:.4f}',
                      equal_possible=int(0 in diffs),x_min_pct=f'{min(q[0] for q in obtained):.4f}',
                      cohort_max_pct=f'{100*max(q[1] for q in obtained)/n:.4f}')
                rows.append((row,status))
            needed=next((i for i,(_,s) in enumerate(rows) if s=='lower'),'impossible')
            for row,_ in rows:
                equal(row,min_x_verified=needed)
    return len(results),completions


def teaching():
    matrix=table('coverage',['shared','plan','card'],192)
    plans=table('plans',['shared','plan'],32)
    decisions=table('training',['shared','budget','priority'],156)
    ties=table('ties',['shared','budget','priority','plan'],210)
    cards={'D1':('desk','book'),'D2':('desk','amend'),'D3':('desk','export'),
           'A1':('analyst','filter'),'A2':('analyst','audit'),'A3':('analyst','export')}
    names={'D2':'Correction','D3':'DeskExport','A2':'Assurance','A3':'AnalystExport'}
    minutes={'D2':12,'A2':10,'A3':8,'D3':8}
    tested_ties=0
    for overlap in ('0','1'):
        # Session knapsack. A joint session delivers two activities at once.
        sessions=[((k,),v) for k,v in minutes.items()]
        if overlap=='1':
            sessions.append((('D3','A3'),8))
        cost={frozenset():0}
        for bundle,duration in sessions:
            for done,previous in list(cost.items()):
                augmented=done.union(bundle)
                cost[augmented]=min(cost.get(augmented,10**6),previous+duration)
        check(len(cost)==16,'Missing subsets')
        scores={}
        for delivered,time in cost.items():
            title='+'.join(sorted(names[k] for k in delivered)) or 'Baseline'
            minutes_used=sum(minutes[k] for k in delivered)
            unfilled=minutes.keys()-delivered
            both=len(unfilled.intersection({'D2','A2'}))
            d=len(unfilled.intersection({'D2','D3'}))
            a=len(unfilled.intersection({'A2','A3'}))
            metrics=dict(incomplete=d+a,exam_only=both,desk=d,analyst=a,worst=max(d,a),
                         instructor=time,participants=minutes_used)
            equal(plans[overlap,title],**metrics)
            scores[title]=metrics
            for key,(role,skill) in cards.items():
                no_practice=key in unfilled
                no_lesson=no_practice and key in ('D2','A2')
                equal(matrix[overlap,title,key],role=role,skill=skill,assessment=1,
                      lesson=int(not no_lesson),drill=int(not no_practice),
                      additional_minutes=minutes[key] if key in delivered else 0,
                      incomplete=int(no_practice),exam_only=int(no_lesson))
        for budget,mode in product(range(39),('coverage','exam')):
            groups=defaultdict(list)
            for title,r in scores.items():
                if r['instructor']>budget:
                    continue
                # Encode lexicographic priority as a single integer. Every component is below ten.
                rank=10*r['worst']+r['incomplete']
                rank=10*rank+r['exam_only'] if mode=='coverage' else 100*r['exam_only']+rank
                groups[rank].append((r['instructor'],title))
            options=groups[min(groups)]
            _,winner=min(options)
            key=overlap,str(budget),mode
            equal(decisions[key],**scores[winner],plan=winner,tied=len(options))
            for t,name in options:
                equal(ties[(*key,name)],instructor=t,selected=int(name==winner))
                tested_ties+=1
    check(tested_ties==len(ties),'Bad tie count')
    return len(matrix),len(decisions),tested_ties


def resolve(pack):
    source=[r for r in read(HERE/'cards/visits.csv') if r['pack']==pack]
    final={}
    for r in source:
        v=int(r['revision'])
        key=r['item']
        if key not in final or final[key][0]<v:
            final[key]=(v,set())
        if final[key][0]==v:
            final[key][1].add((r['status'],r['slot'],r['zone']))
    attended=[]
    conflict=[]
    for k,(_,values) in final.items():
        if len(values)!=1:
            conflict.append(k)
        else:
            state,slot,zone=next(iter(values))
            if state=='attended':
                attended.append((k,slot,zone))
    slots={int(r['slot']) for r in read(HERE/'cards/slots.csv') if r['pack']==pack and r['state']=='open'}
    allocations=[]
    for r in read(HERE/'cards/requests.csv'):
        if r['pack']==pack:
            slot=min(n for n in slots if n>=int(r['earliest']))
            slots.remove(slot)
            allocations.append((r['item'],slot))
    return attended,conflict,allocations


if __name__=='__main__':
    load()
    print('Retention rows and evaluated count combinations',workforce())
    print('Skills, decisions and tied alternatives',teaching())
