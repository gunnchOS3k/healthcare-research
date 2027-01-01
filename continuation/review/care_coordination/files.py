"""Availability stress on a fictional evidence index only."""
from itertools import product
from prior import check


def inspect(gate,subset,target,privacy):
    entries=[r for r in subset if r['gate']==gate['gate']]
    if not entries:
        return [],'absent'
    right=[r for r in entries if r['role']==gate['required_role']]
    if not right:
        return [],'role'
    checked=[r for r in right if r['verified']=='yes']
    if not checked:
        return [],'unverified'
    reuse=privacy=='reuse' and gate['version_bound']=='no'
    valid=[r['record'] for r in checked if r['version']==target or reuse]
    return valid,'none' if valid else 'version'


def study(gates,files):
    check({r['gate'] for r in files}<={g['gate'] for g in gates},'Unrecognized gate')
    check(all(r['verified'] in ('yes','no') and int(r['stage'])>=1 for r in files),'Invalid record')
    summary,appraisal,losses=[],[],[]
    for target,stage,privacy,unit in product(('v1','v2'),(1,2,3),('reuse','matched'),('record','stage')):
        key=dict(target=target,stage=stage,privacy=privacy,loss_unit=unit)
        present=[r for r in files if int(r['stage'])<=stage]
        before={g['gate']:inspect(g,present,target,privacy) for g in gates}
        supported=sum(bool(x[0]) for x in before.values())
        states=[]
        choices=sorted({r[unit] for r in present},key=lambda k:int(k.lstrip('E')))
        for missing in choices:
            after=[r for r in present if r[unit]!=missing]
            left={g['gate']:inspect(g,after,target,privacy) for g in gates}
            count=sum(bool(x[0]) for x in left.values())
            removed=[r['record'] for r in present if r[unit]==missing]
            lost=[k for k,v in left.items() if not v[0] and before[k][0]]
            losses.append(dict(**key,missing=missing,records=' '.join(removed),supported=count,
                               lost_gates=' '.join(lost) or 'none',lost_count=len(lost)))
            states.append((count,missing,left))
        count,missing,left=min(states,key=lambda v:v[0])
        summary.append(dict(**key,supported=supported,intact_missing=len(gates)-supported,
                            worst_supported=count,worst_lost=supported-count,witness=missing,
                            replacement_floor=len(gates)-count,
                            intact_complete=int(supported==len(gates)),survives_all=int(count==len(gates))))
        for gate in gates:
            k=gate['gate']
            ids,why=before[k]
            remain,gap=left[k]
            appraisal.append(dict(**key,gate=k,topic=gate['evidence'],role=gate['required_role'],
                                  intact=' '.join(ids) or 'none',initial_gap=why,missing=missing,
                                  remaining=' '.join(remain) or 'none',gap_after=gap,
                                  newly_missing=int(bool(ids) and not remain)))
    return dict(evidence=summary,appraisal=appraisal,losses=losses)
