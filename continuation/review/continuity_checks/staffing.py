"""HW-03 only. Fictional administrative replacement costs."""
import csv
import itertools
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
OLD = HERE/'../../growth'
PRICE = (16000,24000)
ACTIONS = {'avoid':None,'defer_4':4,'defer_13':13,'defer_26':26,'defer_52':52}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def openings():
    cases = read(OLD/'HW-03/inputs/openings.csv')
    posts = {r['post']:(int(r['exit_week']),r['reason'],int(r['recruit_usd'])) for r in cases}
    if len(cases)!=8 or set(posts)!=set('ABCDEFGH'):
        raise ValueError('Missing or duplicate opening')
    return posts


def changed(posts,pair,action):
    if len(set(pair))!=len(pair) or not set(pair)<=posts.keys() or action not in ACTIONS:
        raise ValueError('Bad action')
    n = ACTIONS[action]
    return {k:(week+(n if k in pair else 0),why,fee)
            for k,(week,why,fee) in posts.items() if k not in pair or n is not None}


class Cost(NamedTuple):
    recruitment: int
    training: int
    relief: int
    agency: int
    total: int


def calendar(posts,weeks,pool,end,train=40):
    """Make a difference array of changes in the open-post count at each boundary."""
    if min(weeks,end)<=0 or min(pool,train)<0 or pool%40:
        raise ValueError('Incompatible staffing input')
    active = [0]*(end+1)
    recruit = [0]*(end+1)
    backfill = [0]*(end+1)
    for week,_,cost in posts.values():
        if week<=end:
            active[week] += 1
            recruit[week] += cost
        if week+weeks<=end:
            active[week+weeks] -= 1
            backfill[week+weeks] += train*45
    head = rec = training = internal = extra = 0
    series = [Cost(0,0,0,0,0)]
    for i in range(1,end+1):
        head += active[i]
        rec += recruit[i]
        training += backfill[i]
        assigned = min(40*head,pool)
        internal += assigned
        extra += 40*head-assigned
        series.append(Cost(rec,training,internal,extra,rec+training+25*internal//2+30*extra))
    return series


def crossing(net):
    first = next((i for i,x in enumerate(net) if x>=0),-1)
    if first<0:
        return -1,-1,0
    last_bad = max((i for i,x in enumerate(net) if x<0),default=-1)
    return first,(last_bad+1 if last_bad<len(net)-1 else -1),int(last_bad>first)


def controls(posts):
    prior = read(OLD/'results/HW-03.csv')
    checked = []
    for x in prior:
        w,p,t,h,scope,price = x['setting'].split('-')
        w,p,t,price = map(int,(w,p,t,price))
        end = 52 if h=='year' else 51+w
        cost = calendar(posts,w,p,end,t)[end]
        keys = sorted(k for k,v in posts.items() if scope=='all' or v[1]=='voluntary')
        bounds = []
        for i in range(len(keys)+1):
            nets = [cost.total-calendar(changed(posts,group,'avoid'),w,p,end,t)[end].total-price
                    for group in itertools.combinations(keys,i)]
            bounds.append((min(nets),max(nets)))
        possible,guaranteed = [next((n for n,b in enumerate(bounds) if b[j]>=0),-1) for j in (1,0)]
        row = (*cost,possible,guaranteed,*bounds[2])
        if row!=tuple(int(v) for k,v in x.items() if k!='setting'):
            raise ArithmeticError(x['setting'])
        checked.append((x['setting'],*row))
    old = read(HERE/'../workforce/results/pairs.csv')
    for x in old:
        pair = x['posts']
        price = int(x['price_usd'])
        b,a,left,right = [calendar(changed(posts,keys,'avoid'),6,40,57)
                          for keys in ['',pair,pair[0],pair[1]]]
        net = [y.total-z.total-price for y,z in zip(b,a)]
        discrepancy = [b[i].total+a[i].total-left[i].total-right[i].total for i in (52,57)]
        if (net[52],net[57],crossing(net)[0],*discrepancy)!=tuple(-1 if x[k]=="unrecovered" else int(x[k]) for k in
                ['net52_usd','net_final_usd','first_week','excess_sum52_usd','excess_sum_final_usd']):
            raise ArithmeticError(x)
    if len(checked)!=64 or len(old)!=30:
        raise ValueError('Reference count')
    return checked


def experiment(posts):
    cases,trace = [],[]
    pairs = [''.join(x) for x in itertools.combinations(sorted(k for k,v in posts.items()
                                                               if v[1]=='voluntary'),2)]
    for pair,action,w,p,price in itertools.product(pairs,ACTIONS,(6,12),(40,120),PRICE):
        after = changed(posts,pair,action)
        end = max(v[0] for v in list(posts.values())+list(after.values()))+w
        base,x = [calendar(pop,w,p,end) for pop in (posts,after)]
        net = [a.total-b.total-price for a,b in zip(base,x)]
        if action!='avoid':
            if (base[-1][:2]!=x[-1][:2] or sum(base[-1][2:4])!=sum(x[-1][2:4]) or
                    2*(net[-1]+price)!=35*(base[-1].agency-x[-1].agency)):
                raise ArithmeticError('Final premiums failed')
        key = pair,action,w,p,price
        cases.append((*key,end,base[52].total,x[52].total,base[-1].total,x[-1].total,
                      base[-1].agency,x[-1].agency,net[52],net[-1],*crossing(net),
                      int(net[52]>=0),int(net[-1]>=0),int(net[52]>=0>net[-1])))
        if (w,p,price)==(6,40,16000):
            trace.extend((*key,i,a.total,b.total,n) for i,(a,b,n) in enumerate(zip(base,x,net)))
    return cases,trace
