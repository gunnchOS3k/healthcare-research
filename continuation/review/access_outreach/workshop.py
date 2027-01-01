"""Shared session budgets for fictional digital tasks. No network requests."""
from fractions import Fraction as F
from itertools import product
from common import data,match,export


def resources(src,speed,version,failure):
    if speed<0:
        raise ValueError('Negative rate')
    for i,(task,standard,compact,alt) in enumerate(src):
        n = int(standard if version=='Standard' else compact)
        if n<0:
            raise ValueError('Negative size')
        failed = (failure=='Every' or (failure=='Schedule' and i==1))
        amount = F(n*3,2) if failed else F(n)
        seconds = (7 if failed else 2)+amount*8/speed if speed else -1
        yield task,amount,seconds,alt


def control():
    src = data('HE-05')
    prior,trace = [],[]
    for kbps,version,limit,fail in product((100,25,800,0),('Standard','Compact'),(35,10,90),('None','Schedule','Every')):
        key = f'{kbps} kbps {version} limit {limit} retry {fail}'
        times = []
        for task,kb,seconds,alt in resources(src,kbps,version,fail):
            times.append(seconds)
            ok = 0<=seconds<=limit
            trace.append((key,task,seconds,int(ok),'' if ok else alt))
        prior.append((key,sum(not 0<=s<=limit for s in times),*times,sum(times) if kbps else -1))
    return [match('HE-05',prior),match('fallback',trace)]


def choose(rows,limit,allowance,priority):
    best = None
    for mask in range(8):
        pick = tuple(i for i in range(3) if mask&(1<<i))
        if any(rows[i][2]<0 for i in pick):
            continue
        seconds = sum((rows[i][2] for i in pick),F())
        kb = sum((rows[i][1] for i in pick),F())
        if seconds>limit or kb>allowance:
            continue
        rank = (-int(priority=='preparation' and 2 in pick),-len(pick),seconds,kb,pick)
        if best is None or rank<best:
            best = rank
    return best[2:]


def run(out):
    src = data('HE-05')
    grid,trace = [],[]
    for key in product((0,25,100,800),('Standard','Compact'),('None','Schedule','Every'),
                       (35,105),(350,1500),('coverage','preparation')):
        speed,version,failure,deadline,cap,rule = key
        rows = list(resources(src,speed,version,failure))
        seconds,kb,pick = choose(rows,deadline,cap,rule)
        flags = [int(i in pick) for i in range(3)]
        grid.append((*key,len(pick),*flags,seconds,kb,3-len(pick),sum(0<=r[2]<=35 for r in rows)))
        for i,(task,volume,t,alt) in enumerate(rows):
            reason = 'selected' if i in pick else 'shared_budget'
            if t<0:
                reason = 'offline'
            elif t>deadline and volume>cap:
                reason = 'time_and_data'
            elif t>deadline:
                reason = 'time'
            elif volume>cap:
                reason = 'data'
            trace.append((*key,task,t,volume,int(i in pick),reason,'' if i in pick else alt))
    prefix = 'kbps version failure seconds kb_limit priority '
    export(out,'HE-05',prefix+'digital locator schedule preparation time_used kb_used alternatives single_35',grid)
    export(out,'checklist',prefix+'task standalone_seconds payload_kb chosen reason fallback',trace)
