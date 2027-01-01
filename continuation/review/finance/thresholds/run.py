"""Offline exact maximum regret audit of the HF-01 extension."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import combinations, product
from functools import lru_cache
import argparse
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parent
HF = ROOT.parents[2]/'finance'
TERMS = json.loads((HF/'HF-01/inputs.json').read_text(),parse_float=Q)
ORDER = ('manual','subscribe','purchase')
B = TERMS['base']
POOL = TERMS['annual_overtime_hours']
RATE = TERMS['overtime_cost_per_hour']
MAX_H = Q(TERMS['annual_coordination_tasks']*TERMS['minutes_released_per_task'],60)
D = 1/(1+TERMS['discount_rate'])
LATER = D**2*(1-D**4)/(1-D)
with (HF/'results/HF-01.csv').open() as f:
    GRID = list(csv.DictReader(f))


def path(row):
    return tuple(Q(row[k]) for k in ('initial','steady','months','downtime'))


def budget(row):
    return int(row['capital']), int(row['annual'])


PATHS = sorted(set(map(path,GRID)))
BUDGETS = sorted(set(map(budget,GRID)))
FLOORS = sorted({Q(r['conversion']) for r in GRID})
TOP = FLOORS[-1]


def allowed(cash,annual):
    if min(cash,annual)<0:
        raise ValueError('Negative authority')
    return tuple(k for k in ORDER if k=='manual' or (
        TERMS['options'][k]['capital']<=cash and
        sum(TERMS['options'][k][a] for a in ['annual_fee','training'])<=annual))


@lru_cache(None)
def hours(option,state):
    if option=='subscribe':
        return MAX_H*B['adoption_y1'],MAX_H*B['adoption_y2_to_y5']
    if option!='purchase':
        raise ValueError(option)
    a,b,delay,down=state
    return MAX_H*a*(1-delay/12)*(1-down),MAX_H*b*(1-down)


@lru_cache(None)
def value(option,state,c):
    if not 0<=c<=TOP:
        raise ValueError('Conversion outside the stress interval')
    if option=='manual':
        return Q(0)
    h1,h2=hours(option,state)
    t=TERMS['options'][option]
    return (RATE*(D*min(POOL,h1*c)+LATER*min(POOL,h2*c))
            -t['capital']-D*t['training']-(D+LATER)*t['annual_fee'])


def verify_grid():
    seen=set()
    for r in GRID:
        b,x,c=budget(r),path(r),Q(r['conversion'])
        seen.add((b,x,c))
        permits=allowed(*b)
        for k in ORDER[1:]:
            if bool(int(r[k+'_permitted']))!=(k in permits):
                raise ValueError('Permission mismatch')
            if abs(value(k,x,c)-Q(r[k+'_usd']))>Q(1,200):
                raise ValueError('Price mismatch')
        if max(permits,key=lambda k:round(value(k,x,c),2))!=r['choice']:
            raise ValueError('Choice mismatch')
    if len(GRID)!=384 or len(seen)!=384 or seen!=set(product(BUDGETS,PATHS,FLOORS)):
        raise ValueError('Unexpected or incomplete HF-01 design')


def breaks(actions):
    caps={Q(POOL,h) for k in actions[1:] for z in PATHS for h in hours(k,z) if h}
    return sorted({Q(0),TOP}|{x for x in caps if 0<x<TOP})


def extreme_states(actions,structure,chosen,remaining):
    # The flag 'floor' denotes the moving lower bound. Constants never vary.
    yield chosen,PATHS[0],'floor','floor'
    for oracle,z in product(actions,PATHS):
        if oracle==chosen:
            continue
        if structure=='shared':
            for c in ['floor',*remaining]:
                yield oracle,z,c,c
        elif structure=='separate':
            yield oracle,z,'floor',TOP
        else:
            raise ValueError('Unknown conversion assumptions')


def evaluate(chosen,witness,x):
    if not 0<=x<=TOP:
        raise ValueError('Invalid floor')
    rival,z,c1,c2=witness
    a=x if c1=='floor' else c1
    b=x if c2=='floor' else c2
    v,w=value(chosen,z,a),value(rival,z,b)
    return w-v,(rival,z,a,b,v,w)


def affine(chosen,witness,lo,hi):
    start=evaluate(chosen,witness,lo)[0]
    end=evaluate(chosen,witness,hi)[0]
    m=(end-start)/(hi-lo)
    return m,start-lo*m


def line_max(lines,x):
    return max(m*x+b for m,b in lines)


def envelope(lines):
    # Higher slopes take over to the right. Remove any line whose entry
    # would precede the start of its predecessor.
    top={}
    for m,b in lines:
        top[m]=max(top.get(m,b),b)
    hull=[]
    for m,b in sorted(top.items()):
        start=None
        while hull:
            slope,intercept,lo=hull[-1]
            start=(intercept-b)/(m-slope)
            if lo is None or start>lo:
                break
            hull.pop()
        hull.append((m,b,start))
    return hull


def cells(actions,structure):
    edges=breaks(actions)
    for i,(u,v) in enumerate(zip(edges,edges[1:])):
        lines={}
        cut={u,v}
        for k in actions:
            ws=extreme_states(actions,structure,k,edges[i+1:])
            hull=envelope(affine(k,w,u,v) for w in ws)
            lines[k]=[(m,b) for m,b,start in hull]
            cut.update(t for m,b,t in hull if t is not None and u<t<v)
        risk=lambda x:{k:line_max(lines[k],x) for k in actions}
        grid=sorted(cut)
        for a,b in zip(grid,grid[1:]):
            left,right=risk(a),risk(b)
            for j,k in combinations(actions,2):
                f=left[j]-left[k]
                g=right[j]-right[k]
                if f*g<0:
                    cut.add(a+(b-a)*f/(f-g))
        complete=sorted(cut)
        for lo,hi in zip(complete,complete[1:]):
            yield lo,hi,risk(lo),risk((lo+hi)/2),risk(hi)


def winner(losses):
    return min(losses,key=losses.get)


def decimal(x,n=2):
    return f'{float(x):.{n}f}'


def exact(x):
    return str(x.numerator)+'/'+str(x.denominator)


def worst(actions,structure,chosen,floor):
    candidates=extreme_states(actions,structure,chosen,[x for x in breaks(actions) if x>floor])
    return max((evaluate(chosen,w,floor) for w in candidates),key=lambda item:item[0])


def tables():
    regions,witnesses,penalties=[],[],[]
    for cash,annual in BUDGETS:
        actions=allowed(cash,annual)
        for structure in ('shared','separate'):
            for lo,hi,L,M,H in cells(actions,structure):
                record=dict(capital=cash,annual=annual,structure=structure,lo=exact(lo),hi=exact(hi),
                            lo_rate=decimal(lo,10),hi_rate=decimal(hi,10),at_lo=winner(L),
                            interior=winner(M),at_hi=winner(H))
                for k in ORDER:
                    for side,risks in [('lo',L),('hi',H)]:
                        record[k+'_'+side+'_usd']=decimal(risks[k]) if k in actions else 'barred'
                regions.append(record)
        for x in FLOORS:
            choices={}
            risks={}
            for structure in ('shared','separate'):
                adverse={k:worst(actions,structure,k,x) for k in actions}
                losses={k:y[0] for k,y in adverse.items()}
                choices[structure]=winner(losses)
                risks[structure]=losses
                for k,(loss,(other,z,a,b,v,w)) in adverse.items():
                    witnesses.append(dict(capital=cash,annual=annual,structure=structure,floor=decimal(x),
                        chosen=k,oracle=other,initial=decimal(z[0]),steady=decimal(z[1]),months=int(z[2]),
                        downtime=decimal(z[3]),chosen_rate=exact(a),oracle_rate=exact(b),
                        chosen_usd=decimal(v),oracle_usd=decimal(w),regret_usd=decimal(loss),
                        minimax=int(k==winner(losses))))
            s,t=choices['shared'],choices['separate']
            penalties.append(dict(capital=cash,annual=annual,floor=decimal(x),shared_action=s,separate_action=t,
                shared_max_usd=decimal(risks['shared'][s]),transferred_max_usd=decimal(risks['separate'][s]),
                separate_max_usd=decimal(risks['separate'][t]),
                excess_usd=decimal(risks['separate'][s]-risks['separate'][t])))
    return dict(regions=regions,witnesses=witnesses,penalties=penalties)


def run(out):
    for row in (ROOT/'freeze.sha256').read_text().splitlines():
        digest,name=row.split()
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Upstream change '+name)
    verify_grid()
    result=tables()
    out.mkdir(exist_ok=True,parents=True)
    for name,rows in result.items():
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
