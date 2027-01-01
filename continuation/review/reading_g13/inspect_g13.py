"""Exact illustrative grants comparison, standard Python. No spreadsheet operations."""
import csv
import hashlib
import json
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import sys

HOME=Path(__file__).resolve().parent
SOURCE=HOME.parents[2]/'projects/RA-02'
PREV=HOME.parent/'grant_calendar/results'
DIV=HOME.parents[1]/'extensions/ops/results/RA-02.csv'

def read(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))

def ensure(test,msg):
    if not test:
        raise ValueError(msg)

def hashes():
    for line in (HOME/'inputs.sha256').read_text().splitlines():
        code,filename=line.split('  ',1)
        ensure(hashlib.sha256((HOME/filename).read_bytes()).hexdigest()==code,filename)

P={r['id']:{k:int(v) for k,v in r.items() if k not in ('id','project')}
   for r in read(SOURCE/'proposals.csv')}
limits=json.loads((SOURCE/'limits.json').read_text())
BUDGETS=limits['budgets_usd']
CAPS=limits['monthly_hours']
KIND=('access','operations','workforce','informatics','methods')
NAMES=''.join(sorted(P))
FUTURES=tuple(product((0,1),'XY'))
OPEN=('','B','C','BC')
CHARGES=(0,100)

@lru_cache(None)
def stats(p):
    flags=sum(any(P[z][f] for z in p) for f in KIND)
    return (flags,*(sum(P[z][f] for z in p) for f in ('award_usd','internal_usd','hours')))

def rank(p):
    flags,aw,cost,_=stats(p)
    return -flags,-aw,cost,p

ALL=tuple(sorted((''.join(t) for k in range(len(P)+1) for t in combinations(NAMES,k)),key=rank))
PLANS=tuple(p for p in ALL if stats(p)[2]<=max(BUDGETS))

@lru_cache(None)
def seats(z,recusal):
    return ''.join(w for w,options in (('X',('access','workforce')),('Y',('operations','informatics','methods')))
                   if not (w=='Y' and recusal and z=='B') and any(P[z][f] for f in options))

@lru_cache(None)
def matching(names,recusal,missing):
    if len(names)>2-bool(missing):
        return ()
    return tuple(''.join(t) for t in product(*(seats(z,recusal) for z in names))
                 if len(set(t))==len(t) and (not missing or missing not in t))

def when(z,late):
    return P[z]['ready']+int(z in late)*P[z]['late_by']

def assignments(p,late):
    for months in product(*(range(when(z,late),P[z]['latest']+1) for z in p)):
        yield tuple(''.join(z for z,i in zip(p,months) if i==m) for m in (1,2,3))

def tag(groups):
    return ' '.join(z+str(i+1) for z in NAMES for i,g in enumerate(groups) if z in g) or 'none'

def whole_controls():
    # Reconstruct prior date-only and reviewer-filtered decisions.
    rules=('control','full','conflict','absence','joint','alternate')
    first={}; winners={}; original=set()
    joint=None
    for delays in [x+y for y in ('','E') for x in OPEN]:
        candidate=[]
        for p in PLANS:
            for groups in assignments(p,delays):
                candidate.append((p,groups,tuple(stats(g)[3] for g in groups)))
        for cap in CAPS:
            valid=[(p,g) for p,g,h in candidate if max(h)<=cap]
            for rule in rules:
                absent={'absence':'X','joint':'X','alternate':'Y'}.get(rule,'')
                recuse=rule in ('conflict','joint','alternate')
                eligible={}
                pool=set()
                for p,groups in valid:
                    if rule=='control':
                        reviewers=('',)
                    else:
                        reviewers=tuple(product(*(matching(g,recuse,absent if i==0 else '')
                                                for i,g in enumerate(groups))))
                    if not reviewers:
                        continue
                    eligible.setdefault(p,[]).append((groups,len(reviewers)))
                    if rule!='control' and cap==84 and stats(p)[2]<=130000:
                        pool.update((p,groups,rs) for rs in reviewers)
                if rule!='control' and cap==84:
                    sets=[{x[:k] for x in pool} for k in (1,2,3)]
                    joint=sets if joint is None else [a&b for a,b in zip(joint,sets)]
                for b in BUDGETS:
                    ok=[p for p in eligible if stats(p)[2]<=b]
                    chosen=min(ok,key=rank)
                    key=(b,cap,delays or 'none',rule)
                    winners[key]=(len(ok),sum(len(eligible[p]) for p in ok),
                                  sum(n for p in ok for _,n in eligible[p]),chosen)
                    if rule=='control' and delays in ('','BCE'):
                        condition='timely' if not delays else 'delayed'
                        first[b,cap,condition]=(len(ok),chosen)
                        for p in ok:
                            original.add((b,cap,condition,p or 'none',tag(eligible[p][0][0])))
    source=read(SOURCE/'results/feasible.csv')
    ensure(len(source)==len(original) and original=={(int(r['budget_usd']),int(r['monthly_hours']),
           r['files'],r['plan'],r['schedule']) for r in source},'original feasible')
    for r in read(SOURCE/'results/decisions.csv'):
        if r['policy']=='calendar':
            k=int(r['budget_usd']),int(r['monthly_hours']),r['files']
            ensure(first.pop(k)==(int(r['eligible']),r['plan']),k)
    ensure(not first,'calendar')
    prior=read(PREV/'decisions.csv')
    for r in prior:
        k=int(r['budget_usd']),int(r['monthly_hours']),r['late'],r['review']
        ensure(winners.pop(k)==(int(r['feasible_plans']),int(r['calendars']),int(r['assignments']),r['plan']),k)
    ensure(not winners,'prior')
    for r in read(PREV/'commitments.csv'):
        pool=joint[('projects','months','reviewers').index(r['fixed'])]
        plans={t[0] for t in pool}
        ensure((len(pool),len(plans),min(plans,key=rank))==
               (int(r['commitments']),int(r['feasible_plans']),r['plan']),r['fixed'])
    return [('original feasible keys and schedules',len(source)),('original calendar counts and choices',24),
            ('earlier review grid counts and choice',len(prior)),('earlier commitment classes',3)]

def divisible_controls():
    # For free preemptive hours, test demand whose entire window is contained in each month subset.
    old=read(DIV)
    for r in old:
        stress,lost,split=r['setting'].split('-')
        cap=84-int(lost)
        needs={z:P[z]['hours']+12*P[z].get(stress,0) for z in P}
        windows={z:set(range(P[z]['ready'],P[z]['latest']+1)) for z in P}
        subsets=[set(a) for i in range(1,4) for a in combinations(range(1,4),i)]
        ok=[]
        for p in PLANS:
            if stats(p)[2]>130000:
                continue
            if int(split):
                feasible=all(sum(needs[z] for z in p if windows[z]<=s)<=len(s)*cap for s in subsets)
            else:
                feasible=any(all(sum(needs[z] for z in g)<=cap for g in groups) for groups in assignments(p,''))
            if feasible:
                ok.append(p)
        winner=ok[0]
        ensure((len(ok),sum(1<<NAMES.index(z) for z in winner),sum(needs[z] for z in winner))==
               (int(r['eligible']),int(r['plan_mask']),int(r['hours'])),r['setting'])
    return [('earlier staffed hours controls',len(old))]

def calendar(groups,cap,h):
    # Each month first finishes prior work. If new work overflows, a single job suffices.
    carry=0
    plan=[]
    for i,names in enumerate(groups,1):
        load=carry+(h if carry else 0)
        spare=cap-load
        if spare<0:
            return None
        excess=max(0,stats(names)[3]-spare)
        left=''
        if excess:
            left=next((z for z in names if P[z]['latest']>i and P[z]['hours']>excess),'')
            if not left:
                return None
        done=tuple((z,P[z]['hours']-excess*(z==left)) for z in names)
        plan.append((carry,h if carry else 0,done,left,excess,load+sum(n for _,n in done)))
        carry=excess
    return tuple(plan)

def last(groups,cap):
    if calendar(groups,cap,0) is None:
        return -1
    if calendar(groups,cap,100):
        return 100
    low,high=0,100
    while high-low>1:
        k=(low+high)//2
        if calendar(groups,cap,k):
            low=k
        else:
            high=k
    return low

@lru_cache(None)
def calendars(groups,cap):
    return last(groups,cap)

@lru_cache(None)
def options(p,cap,known,recusal,future):
    e,missing=future
    result={}
    for groups in assignments(p,known+('E' if e else '')):
        seats_by_month=[matching(g,recusal,missing if j==1 else '') for j,g in enumerate(groups)]
        if not all(seats_by_month):
            continue
        limit=calendars(groups,cap)
        if limit<0:
            continue
        choice=(limit,groups,tuple(v[0] for v in seats_by_month))
        start=groups[0]
        if start not in result or limit>result[start][0]:
            result[start]=choice
    return result

def bounds(p,cap,known,recusal):
    outcomes=[options(p,cap,known,recusal,f) for f in FUTURES]
    upper=min(max((x[0] for x in branch.values()),default=-1) for branch in outcomes)
    shared=set.intersection(*(set(d) for d in outcomes))
    limits={k:min(d[k][0] for d in outcomes) for k in sorted(shared)}
    common=max(limits.values(),default=-1)
    ensure(common<=upper,(p,cap))
    return upper,common,limits

def instance(p,cap,known,recusal,h,mode):
    u,c,limits=bounds(p,cap,known,recusal)
    ensure(h<=(c if mode=='common' else u),'infeasible choice')
    rows=[]
    for future in FUTURES:
        by_start=options(p,cap,known,recusal,future)
        start=min(k for k,v in (limits if mode=='common' else {s:a[0] for s,a in by_start.items()}).items() if v>=h)
        _,groups,staff=by_start[start]
        trace=calendar(groups,cap,h)
        previous=''
        for i,(names,workers,(carry,cost,done,left,excess,total)) in enumerate(zip(groups,staff,trace),1):
            rows.append(dict(plan=p or 'none',charge=h,mode=mode,late_e=future[0],absent=future[1],month=i,
                  starts=names or '-',reviewers=workers or '-',work=' '.join(z+str(v) for z,v in done) or '-',
                  prior=previous or '-',prior_hours=carry,handoff=cost,carry=left or '-',carry_hours=excess,total=total))
            previous=left
    return rows

def build():
    hashes()
    controls=[dict(test=name,checked=n,differences=0) for name,n in whole_controls()+divisible_controls()]
    thresholds=[]; choices=[]; windows=[]; examples=[]; certificate=[]
    for cap,known,recusal in product(CAPS,OPEN,(0,1)):
        ends={p:bounds(p,cap,known,recusal)[:2] for p in PLANS}
        for p,(u,c) in ends.items():
            scores=stats(p)
            thresholds.append(dict(cap=cap,late_bc=known or 'none',recusal=recusal,plan=p or 'none',
                      cost=scores[2],priorities=scores[0],nominal=scores[1],advance_max=u,common_max=c))
        for budget in BUDGETS:
            prefix=dict(budget=budget,cap=cap,late_bc=known or 'none',recusal=recusal)
            valid=[p for p in PLANS if stats(p)[2]<=budget]
            cuts=sorted({0,100,101}|{v+1 for p in valid for v in ends[p]})
            for a,b in zip(cuts,cuts[1:]):
                left,right=([p for p in valid if ends[p][i]>=a] for i in (0,1))
                x,y=left[0],right[0]
                ax,ay=stats(x),stats(y)
                row=dict(**prefix,charge=a,advance=x or 'none',common=y or 'none',advance_count=len(left),
                         common_count=len(right),lost=len(left)-len(right),advance_priorities=ax[0],
                         common_priorities=ay[0],advance_nominal=ax[1],common_nominal=ay[1],
                         common_cost=ay[2],change=int(x!=y))
                windows.append(dict(**row,through=b-1))
                if a in CHARGES:
                    choices.append(row)
                if (budget,cap,known,recusal)==(130000,84,'',0) and a in CHARGES:
                    for mode,p in (('advance',x),('common',y)):
                        examples+=instance(p,cap,known,recusal,a,mode)
    focus='ACG'
    edge=bounds(focus,84,'',0)[0]
    ensure(0<=edge<100,'inspect the changed counterexample')
    for h in sorted({0,edge,edge+1,100}):
        # Only the openings that include A, respect seats and are possible in month one.
        for first in ('A','AC','AG'):
            for f in FUTURES:
                v=options(focus,84,'',0,f).get(first)
                certificate.append(dict(charge=h,opening=first,late_e=f[0],absent=f[1],feasible=int(bool(v and v[0]>=h)),
                        last_charge=v[0] if v else -1))
    for h in sorted({0,edge}):
        if bounds(focus,84,'',0)[0]>=h:
            examples+=instance(focus,84,'',0,h,'advance')
    return dict(controls=controls,comparison=choices,intervals=windows,limits=thresholds,
                acg=certificate,witness=examples)

def save(where):
    results=build()
    where.mkdir(exist_ok=True,parents=True)
    for name,lines in results.items():
        with (where/(name+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(lines[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(lines)
    return {k:len(v) for k,v in results.items()}

if __name__=='__main__':
    print(save(Path(sys.argv[1]) if len(sys.argv)>1 else HOME/'results'))
