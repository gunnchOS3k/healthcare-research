"""Enumerate weekly choices and every physically attainable two-week pair."""
from itertools import product
from typing import NamedTuple
from common import source, put, confirm

BUDGETS = (500, 800, 1400, 2200)
TEACH = (0, 3, 6)


class Week(NamedTuple):
    a: int
    b: int
    c: int
    n: int
    low: int
    usd: int
    hours: int


def choices():
    data = source('HF-05','districts')
    if [r['district'] for r in data] != list('ABC'):
        raise ValueError('District order')
    for x in product(*(range(1+int(r['capacity'])) for r in data)):
        usd = sum(v*int(r['visit_usd']) for v,r in zip(x,data))
        h = sum(v*int(r['staff_h'])+int(r['setup_h']) for v,r in zip(x,data) if v)
        yield Week(*x,sum(x),min(x),usd,h)


def control():
    weeks = list(choices())
    frontier,original = [],[]
    for teach in TEACH:
        for floor in range(4):
            seen = -1
            allowed = sorted((w for w in weeks if w.low>=floor and w.hours<=16-teach),
                             key=lambda w:(w.usd,-w.n,-w.low,-w.a,-w.b))
            for w in allowed:
                if w.n>seen:
                    frontier.append((teach,floor,w.usd,w.n,*w[:3]))
                    seen = w.n
    for cap,teach in product(BUDGETS,TEACH):
        for floor in range(4):
            candidates = [w for w in weeks if w.usd<=cap and w.low>=floor and w.hours<=16-teach]
            label = f'USD {cap} teach {teach} floor {floor}'
            if not candidates:
                original.append((label,0,-1,0,0,0,0,0,-1))
                continue
            w = max(candidates,key=lambda w:(w.n,w.low,-w.usd,w.a,w.b))
            if floor==0:
                ref = w.n
            original.append((label,1,w.n,*w[:3],w.usd,w.hours,ref-w.n))
    return [confirm('allocations',weeks),confirm('frontier',frontier),confirm('HF-05',original)]


def optima(weeks,teach,lost):
    # Exclude an entire row/column only when hours alone rule out its weekly plan.
    first = [w for w in weeks if w.hours<=16-teach]
    second = [w for w in weeks if w.hours<=16-teach-lost]
    bins = {(f,k):{} for f,k in product(range(4),('weekly','fortnight'))}
    for p,q in product(first,second):
        cap = max(p.usd,q.usd)
        smallest = min(p.low,q.low)
        pair_low = min(p.a+q.a,p.b+q.b,p.c+q.c)//2
        rank = (p.n+q.n,smallest,-p.usd-q.usd,-abs(p.n-q.n),*p[:3],*q[:3])
        for window,limit in (('weekly',smallest),('fortnight',pair_low)):
            for floor in range(min(limit,3)+1):
                bucket = bins[floor,window]
                if cap not in bucket or rank>bucket[cap][0]:
                    bucket[cap] = (rank,p,q)
    return bins


def run(out):
    weeks = list(choices())
    frontier,grid = [],[]
    for teach,lost in product(TEACH,(0,3)):
        bins = optima(weeks,teach,lost)
        baseline = {}
        for (f,k),records in bins.items():
            maximum = -1
            for price in sorted(records):
                rank,p,q = records[price]
                if rank[0]>maximum:
                    frontier.append((teach,lost,f,k,price,rank[0],*p[:3],*q[:3]))
                    maximum = rank[0]
            for budget in BUDGETS:
                key = (budget,teach,f,lost,k)
                best = max((v for price,v in records.items() if price<=budget),default=None)
                if not best:
                    grid.append((*key,0,*([None]*15)))
                    continue
                rank,p,q = best
                if f==0:
                    baseline[budget,k] = rank[0]
                missing = [max(0,f-v) for v in (*p[:3],*q[:3])]
                grid.append((*key,1,rank[0],baseline[budget,k]-rank[0],sum(x>0 for x in missing),
                             max(missing),p.usd+q.usd,*p[:3],p.usd,p.hours,*q[:3],q.usd,q.hours))
    put(out,'HF-05','budget_usd teaching_h floor lost_h window feasible visits visits_lost '
        'short_weeks worst_gap spend_usd a1 b1 c1 usd1 hours1 a2 b2 c2 usd2 hours2',sorted(grid))
    put(out,'frontier','teaching_h lost_h floor window min_weekly_usd visits a1 b1 c1 a2 b2 c2',frontier)
