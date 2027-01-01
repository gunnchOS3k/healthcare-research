"""WR-01 scalar sample bounds, independent of the message exercise."""
import csv
import math
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent / '../../../projects/WR-01'


def read(name):
    with (BASE/name).open() as f:
        return list(csv.DictReader(f))


def traces():
    data = defaultdict(list)
    for row in read('traces.csv'):
        a = data[row['motion']]
        value = math.hypot(*(float(row[c]) for c in ('wx','wy','wz')))
        if (len(a)!=int(row['sample']) or int(row['ms'])!=len(a)*20 or
                not math.isfinite(value)):
            raise ValueError('Invalid sample')
        a.append(value)
    if set(data)!={'cycle','pulse','mixed'} or any(len(a)!=200 for a in data.values()):
        raise ValueError('Incomplete traces')
    return data


def controls(data):
    prior = {(r['motion'],r['loss'],r['seed']):r for r in read('results/features.csv')
             if r['channel']=='gyro' and r['frame']=='native'}
    rows = []
    for motion,values in data.items():
        for mask in read('masks.csv'):
            omitted = set(map(int,mask['missing'].split()))
            positions = [i for i in range(200) if i not in omitted]
            kept = [values[i] for i in positions]
            peak = max(kept)
            rms = math.sqrt(math.fsum(x*x for x in kept)/len(kept))
            neighbors = sum(y-x==1 for x,y in zip(positions,positions[1:]))
            k = motion,mask['loss'],mask['seed']
            old = prior.pop(k)
            if (len(kept)!=int(old['samples']) or neighbors!=int(old['pairs']) or
                    abs(peak-float(old['peak']))>5.1e-8 or abs(rms-float(old['vector_rms']))>5.1e-8):
                raise ArithmeticError(k)
            rows.append((*k,len(kept),neighbors,peak,rms))
    if prior or len(rows)!=123:
        raise ValueError('Incomplete native controls')
    return rows


def slope(observed):
    keys = sorted(observed)
    return max(abs(observed[b]-observed[a])/(b-a) for a,b in zip(keys,keys[1:]))


def envelopes(n,observed,cap):
    if (not observed or not math.isfinite(cap) or cap<0 or
            any(i not in range(n) or not math.isfinite(v) or v<0 for i,v in observed.items())):
        raise ValueError('Invalid speed or cap')
    low = [observed.get(i,0.) for i in range(n)]
    high = [observed.get(i,math.inf) for i in range(n)]
    # Propagate one-sided cones from both sides.
    for order,step in [(range(1,n),1),(range(n-2,-1,-1),-1)]:
        for i in order:
            low[i] = max(low[i],low[i-step]-cap)
            high[i] = min(high[i],high[i-step]+cap)
    for path in (low,high):
        if (any(abs(path[i]-v)>1e-8 for i,v in observed.items()) or
                any(abs(a-b)>cap+1e-8 for a,b in zip(path,path[1:]))):
            raise ValueError('Observations contradict cap')
    if any(a>b+1e-8 for a,b in zip(low,high)):
        raise ValueError('Empty feasible set')
    return low,high


def decide(lo,hi):
    return 'above' if lo>200 else 'at_most' if hi<=200 else 'unresolved'


def experiment(data):
    cases,summary,example = [],[],[]
    for name,truth in data.items():
        peak = max(truth)
        for pattern,n in [('burst',161),('spread',5)]:
            for method in ['generator','visible']:
                group = []
                for k in range(n):
                    drop = set(range(k,k+40) if pattern=='burst' else range(k,200,5))
                    obs = {i:v for i,v in enumerate(truth) if i not in drop}
                    cap = 45. if method=='generator' else slope(obs)
                    lower,upper = envelopes(200,obs,cap)
                    lo,hi = max(lower),max(upper)
                    if len(obs)!=160 or abs(lo-max(obs.values()))>1e-8:
                        raise ArithmeticError('Peak bound')
                    label = decide(lo,hi)
                    violation = any(abs(v-w)>cap+1e-8 for v,w in zip(truth,truth[1:]))
                    miss = not lo-1e-8<=peak<=hi+1e-8
                    wrong = (label=='above' and peak<=200) or (label=='at_most' and peak>200)
                    group.append((k,cap,lo,hi,peak,label,int(violation),int(miss),int(wrong)))
                    if name=='pulse' and pattern=='burst' and k==80:
                        example.extend((method,i,obs.get(i,''),lower[i],upper[i],truth[i])
                                       for i in range(200))
                summary.append((name,pattern,method,n,peak,min(x[2] for x in group),
                                max(x[3] for x in group),*(sum(x[5]==s for x in group)
                                for s in ('above','at_most','unresolved')),
                                *(sum(x[j] for x in group) for j in (6,7,8))))
                cases.extend((name,pattern,method,*x) for x in group)
    return cases,summary,example
