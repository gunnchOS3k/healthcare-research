"""Scripted human review. Routing cannot access outcome labels or unread cards."""
from itertools import product
from controls import check,compare,decision

BUDGETS=(0,12,20,28,40,72)


def queue(briefs,priority,first,order):
    check(order in ('priority','visible'),'Unknown queue rule')
    cue={i:bool(not b['scope'] or b['recommendation']!=decision(b)) for i,b in briefs.items()}
    return sorted((i for i in briefs if first[i]=='pass'),
                  key=lambda i:(priority[i]!='high',order=='visible' and not cue[i],i)),cue


def plan(briefs,sources,cards,role,order,minutes,cost):
    check(minutes>=0 and role in ('peer','specialist') and cost in (0,2,4,8),'Invalid panel')
    priority={i:s['priority'] for i,s in sources.items()}
    first={i:t['first'] for i,t in cards.items()}
    line,cue=queue(briefs,priority,first,order)
    keys=dict(role=role,order=order,minutes=minutes,check_cost=cost)
    used=0
    actions={}
    for i in line:
        if minutes-used<4+cost:
            break
        second=cards[i][role]
        audit=cost>0 and second=='pass'
        used+=4+audit*cost
        actions[i]=second,audit,used
    trace=[]
    for i in sorted(briefs):
        errors=compare(briefs[i],sources[i])
        second,audit,spent=actions.get(i,('unread',False,''))
        held=first[i]=='hold' or second=='hold' or (audit and bool(errors))
        reason=('original hold' if first[i]=='hold' else 'unread' if second=='unread'
                else 'disagreement' if second=='hold' else 'source mismatch' if audit and errors
                else 'reference matches' if audit else 'unchecked agreement')
        trace.append(dict(**keys,brief=i,priority=priority[i],cue=int(cue[i]),
                          position=line.index(i)+1 if i in line else 0,first=first[i],second=second,
                          source_checked=int(audit),minutes_after=spent,reason=reason,held=int(held),
                          faulty=int(bool(errors)),miss=int(bool(errors) and not held),
                          clean_hold=int(held and not errors)))
    summary=dict(**keys,spent=used,reads=len(actions),unread_passes=len(line)-len(actions),
                 disagreements=sum(r['reason']=='disagreement' for r in trace),
                 source_checks=sum(r['source_checked'] for r in trace),
                 agreement_catches=sum(r['reason']=='source mismatch' for r in trace),
                 high_missed=sum(r['miss'] for r in trace if r['priority']=='high'),
                 all_missed=sum(r['miss'] for r in trace),clean_holds=sum(r['clean_hold'] for r in trace))
    return summary,trace


def study(briefs,sources,cards):
    main,details,sensitivity=[],[],[]
    for controls in product(('peer','specialist'),('priority','visible'),BUDGETS,(0,4,2,8)):
        summary,trace=plan(briefs,sources,cards,*controls)
        if controls[-1] in (0,4):
            main.append(summary)
            details.extend(trace)
        else:
            sensitivity.append(summary)
    return dict(routing=main,tabletop=details,source_cost=sensitivity)
