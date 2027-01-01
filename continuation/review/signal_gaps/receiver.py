"""HI-03 receiver views and fictional source histories, separate from motion."""
import csv
import itertools
import math
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

BASE = Path(__file__).resolve().parent / '../../../projects/HI-03'
RULES = ['rows','strict','reconcile']
DEPTHS = [0,1,2,4,8]


class Message(NamedTuple):
    seq: int
    ms: int
    value: float
    unit: str


def read(name):
    with (BASE/name).open() as f:
        return list(csv.DictReader(f))


def windows():
    groups = defaultdict(list)
    for x in read('clean.csv'):
        m = Message(int(x['seq']),int(x['time_ms']),float(x['value']),x['unit'])
        if (not math.isfinite(m.value) or m.value<0 or m.unit not in ['rad/s','deg/s']
                or abs(m.ms-3000-6000*m.seq)>250):
            raise ValueError('Invalid clean row')
        groups[x['device'],1+m.seq//10].append(m)
    if set(groups)!=set(itertools.product('ABCD',range(1,13))):
        raise ValueError('Incomplete windows')
    for (_,minute),messages in groups.items():
        messages.sort()
        if [m.seq for m in messages]!=list(range(10*(minute-1),10*minute)):
            raise ValueError('Invalid slots')
    return groups


def credit(delivered,rule):
    # Domain restricted to unique, approved, scheduled packets and omission only.
    if len({m.seq for m in delivered})!=len(delivered):
        raise ValueError('Duplicate beyond omission design')
    if rule=='rows':
        return len(delivered)
    if rule not in RULES:
        raise ValueError('Invalid rule')
    return sum(abs(m.ms-(3000+6000*m.seq)) <= (50 if rule=='strict' else 250)
               and (m.unit=='deg/s' or (rule=='reconcile' and m.unit=='rad/s'))
               for m in delivered)


def controls(groups):
    gaps = {(x['device'],int(x['minute'])):int(x['gap']) for x in read('faults.csv')}
    checked = []
    for x in read('results/quality.csv'):
        if x['scenario'] not in ('clean','gap'):
            continue
        q = int(x['minimum'])
        pairs = []
        for key,seq in groups.items():
            observed = seq[gaps[key]:] if x['scenario']=='gap' else seq
            pairs.append((len(observed)>=q,credit(observed,x['rule'])>=q))
        cells = [pairs.count(c) for c in [(True,True),(False,True),(True,False),(False,False)]]
        old = [int(x[c]) for c in ('correct_release','false_release','false_hold','correct_hold')]
        if cells!=old or len(pairs)!=int(x['windows']):
            raise ArithmeticError(x)
        checked.append((x['scenario'],x['rule'],q,*cells))
    if len(checked)!=18:
        raise ValueError('Missing quality rows')
    return checked


def dps(m):
    return math.degrees(m.value) if m.unit=='rad/s' else m.value


def changed_source(delivered,j):
    if j not in range(len(delivered)):
        raise ValueError('Source index')
    context = list(delivered)
    m = context[j]
    delta = math.radians(1) if m.unit=='rad/s' else 1.
    context[j] = m._replace(value=m.value+delta)
    return context


def verify(delivered,source,k):
    if k not in range(len(delivered)+1) or len(source)!=len(delivered):
        raise ValueError('Verification size')
    # No access to source values outside the first k retained positions.
    return (credit(delivered,'reconcile')>=8 and
            all(a.seq==b.seq and abs(dps(a)-dps(b))<=1e-6
                for a,b in zip(delivered[:k],source[:k])))


def experiment(groups):
    rows,example = [],[]
    policies = RULES + [f'verify_{k}' for k in DEPTHS]
    clean = dict.fromkeys(policies,0)
    missed = {p:[0]*8 for p in policies}
    for (device,minute),messages in groups.items():
        for i,j in itertools.combinations(range(10),2):
            observed = [m for t,m in enumerate(messages) if t not in (i,j)]
            decisions = [credit(observed,r)>=8 for r in RULES]
            clean_decisions = decisions+[verify(observed,observed,k) for k in DEPTHS]
            for p,ok in zip(policies,clean_decisions):
                clean[p] += ok
            rows.append((device,minute,i,j,'|'.join(str(x.seq) for x in observed),
                         *(int(x) for x in decisions)))
            for pos in range(8):
                source = changed_source(observed,pos)
                outcomes = decisions+[verify(observed,source,k) for k in DEPTHS]
                for policy,ok in zip(policies,outcomes):
                    missed[policy][pos] += ok
                if (device,minute,i,j,pos)==('A',1,2,4,5):
                    example.extend((k,m.seq,m.ms,m.unit,m.value,source[k].value,
                                    int(abs(dps(m)-dps(source[k]))<=1e-6))
                                   for k,m in enumerate(observed))
    summary = []
    n = len(rows)
    for p in policies:
        cnt = sum(missed[p])
        k = int(p.split('_')[1]) if p.startswith('verify') else 0
        summary.append((p,k,n,clean[p],n-clean[p],8*n,cnt,8*n-cnt,int(cnt>0),*missed[p]))
    return rows,summary,example
