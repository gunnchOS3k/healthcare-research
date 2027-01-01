"""Alternative checks. Explicit ID lists are hand-derived fixture checks, not human labels."""
from itertools import combinations_with_replacement
from controls import HERE,PERIODS,load,read,check

DEFECTS={'D01':{'late','rule'},'D03':{'scope'},'D04':{'scheduled'},'D06':{'rule'},
         'D07':{'scope'},'D08':{'late','rule'},'D09':{'scope'},'D11':{'rule'}}
HIGH={'D01','D02','D04','D07','D08','D10','D11'}
FIRST={'D01','D04','D10'}
SEQUENCES={'priority':'D02 D07 D08 D11 D03 D05 D06 D09 D12',
           'visible':'D07 D11 D02 D08 D03 D06 D05 D09 D12'}
ACCEPTED={'D02','D10','D12'}
CORRECTED={'D01','D08'}


def rows(name):
    return read(HERE/'results'/(name+'.csv'))


def enumerate_changes():
    # Repeated single positive or negative exchanges, cancel opposite moves,
    # then deduplicate equivalent signed allocations.
    changes=set()
    for choices in combinations_with_replacement(range(13),6):
        changes.add(tuple(choices.count(i)-choices.count(i+6) for i in range(6)))
    return changes


def audit_scores(briefs,sources):
    actual={(r['brief'],r['field']) for r in rows('factual_log')}
    check(actual=={(k,f) for k in DEFECTS for f in DEFECTS[k]},'Field log')
    changes=enumerate_changes()
    def misses(choice):
        wrong=set()
        for i,s in sources.items():
            offset=choice[PERIODS.index(s['period'])]*(1 if s['area']=='East' else -1)
            observed=int(s['late'])+offset
            check(0<=observed<=int(s['scheduled']),'Invalid allocation')
            if (observed*5>=int(s['scheduled']))!=(briefs[i]['recommendation']=='review'):
                wrong.add(i)
        return wrong
    records={x:misses(x) for x in changes}
    paths=rows('allocations')
    for r in rows('brief_audit'):
        budget=int(r['swap_budget'])
        group={i for i,s in sources.items() if r['area'] in ('all',s['area'])}
        outcomes=[bad & group for x,bad in records.items() if sum(map(abs,x))<=budget]
        all_bad=set.intersection(*outcomes)
        possible=set.union(*outcomes)
        check([len(all_bad),len(possible-all_bad),len(possible),min(map(len,outcomes)),max(map(len,outcomes))]
              ==[int(r[k]) for k in ('always_wrong','uncertain','possible_individually','min_wrong','max_wrong')],
              'Envelope mismatch')
        for endpoint in ('min','max'):
            row=next(p for p in paths if p['bound']==endpoint and p['area']==r['area'] and int(p['swap_budget'])==budget)
            x=tuple(int(row[k]) for k in PERIODS)
            check(sum(map(abs,x))==int(row['spent'])<=budget and
                  len(records[x] & group)==int(row['wrong'])==int(r[endpoint+'_wrong']),'Witness failed')
    return len(changes)


def audit_routes(cards):
    cases=rows('routing')+rows('source_cost')
    for r in cases:
        line=SEQUENCES[r['order']].split()
        cost,cap=int(r['check_cost']),int(r['minutes'])
        holds={i for i in line if cards[i][r['role']]=='hold'}
        # Evaluate every affordable prefix under worst-case reservation before the last read.
        eligible=[0]
        for n in range(1,len(line)+1):
            required=4*n+cost*(1+len(set(line[:n-1])-holds))
            if required<=cap:
                eligible.append(n)
        length=max(eligible)
        selected=set(line[:length])
        disputes=selected & holds
        verified=(selected-holds) if cost else set()
        catches=verified & DEFECTS.keys()
        held=FIRST|disputes|catches
        misses=DEFECTS.keys()-held
        expected=[4*length+cost*len(verified),length,len(line)-length,len(disputes),len(verified),
                  len(catches),len(misses & HIGH),len(misses),len(held-DEFECTS.keys())]
        check(expected==list(map(int,list(r.values())[4:])),'Panel summary')
    return len(cases)


def matched(log,missing,mode):
    valid={i for i in ACCEPTED|CORRECTED if log[i]['period']!=missing}
    unresolved=valid & CORRECTED
    residual=unresolved if mode=='reason_only' else set()
    return len(valid),len(valid & ACCEPTED),len(unresolved),len(residual),len(valid-residual)


def audit_ledger(log):
    scenarios=rows('ledger')
    for r in scenarios:
        expected=matched(log,r['history_gap'],r['repair'])
        check(expected==tuple(map(int,list(r.values())[2:])),'Ledger summary')
    pairs=rows('recovery')
    for r in pairs:
        a,b=r['missing_first'],r['missing_second']
        choose={a:matched(log,b,r['repair']),b:matched(log,a,r['repair'])}
        index={'oldest':None,'documented':0,'conditional_matches':4}[r['policy']]
        result=a if index is None or choose[a][index]>=choose[b][index] else b
        x,y,_,_,z=choose[result]
        check(r['recovered']==result and {r['still_missing'],result}=={a,b} and
              [x,y,z]==list(map(int,list(r.values())[-3:])),'History restoration')
    return len(scenarios),len(pairs)


if __name__=='__main__':
    b,s,c,h,l=load()
    print('Distinct feasible exchange vectors checked',audit_scores(b,s))
    print('Card and cost scenarios checked',audit_routes(c))
    print('History states and restoration comparisons checked',audit_ledger(l))
