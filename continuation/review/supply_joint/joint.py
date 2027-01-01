"""SC-01 comparison on fictional request-based calendars. Standard library only."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import random
import statistics as st
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE/'../../../projects/SC-01'
PREVIOUS = HERE/'../../extensions/ops/results/SC-01.csv'
N = 1200
Z = st.NormalDist().inv_cdf(1-.05/(2*45))
COPY = (0,.5,1)
PERSIST = (0,.5,.9)


def inputs():
    for line in (HERE/'freeze.sha256').read_text().splitlines():
        digest,name = line.split('  ',1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(f'Frozen input changed: {name}')
    return json.loads((ORIGINAL/'inputs.json').read_text())


class Result(NamedTuple):
    demand: int
    lost: int
    shortage_days: int
    holding_cents: int
    committed_usd: int
    blocked_days: int
    end_stock: int
    end_pipeline: int


def original(demand, flags, lot, b_price, split):
    """Legacy control only. Position uses actual closing inventory plus open orders."""
    price = lot*10 + (lot//2)*(b_price-10)*split
    stock = 100
    outstanding = [0]*(len(demand)+7)
    shortage = lost = holding = paid = blocked = pipe = 0
    for day,qty in enumerate(demand,1):
        pipe -= outstanding[day]
        stock += outstanding[day] - qty
        if stock<0:
            shortage += 1
            lost -= stock
            stock = 0
        holding += stock*4
        if day+2<=len(demand) and stock+pipe<=70:
            if paid+price>12000:
                blocked += 1
            else:
                x,y = flags[day-1]
                outstanding[day+2+4*x] += lot//2
                outstanding[day+2+4*(y if split else x)] += lot//2
                paid += price
                pipe += lot
    return Result(sum(demand),lost,shortage,holding,paid,blocked,stock,pipe)


def reference_controls(p):
    checked = set()
    with (ORIGINAL/'results/trials.csv').open() as f:
        for row in csv.DictReader(f):
            if (row['budget_usd'],row['point'])!=('12000','70'):
                continue
            key = row['source'],row['shock'],int(row['run'])
            if key in checked:
                raise ValueError('Repeated reference row')
            checked.add(key)
            rng = random.Random(p['seed'] + key[2]-1)
            demand,flags = [],[]
            for _ in range(60):
                demand.append(12+int(rng.random()*17))
                a,b = rng.random()<.25,rng.random()<.25
                flags.append((a,a if key[1]=='shared' else b))
            result = original(demand,flags,40,11,key[0]=='split')
            for field,val in result._asdict().items():
                target = (round(float(row['holding_usd'])*100) if field=='holding_cents'
                          else int(row[field]))
                if val!=target:
                    raise ArithmeticError((key,field,val,target))
    if checked!=set(itertools.product(('single','split'),('shared','independent'),range(1,101))):
        raise ValueError('Incomplete reference grid')


def extension_controls():
    controls = []
    for c in COPY:
        draws = []
        for r in range(400):
            u,a,b,v = [random.Random(9100000+4*r+j) for j in range(4)]
            demand = [u.randint(12,28) for _ in range(60)]
            flags = []
            for _ in demand:
                x,y = a.random()<.25,b.random()<.25
                flags.append((x, x if v.random()<c else y))
            draws.append((demand,flags))
        for lot,price in itertools.product((20,40,60),(10,11)):
            single,split = [[original(d,f,lot,price,mode) for d,f in draws]
                            for mode in (False,True)]
            delta = [v.shortage_days-u.shortage_days for u,v in zip(single,split)]
            avg,hw = st.mean(delta),1.96*st.stdev(delta)/20
            controls.append((f'{lot}-{price}-{c}',avg,avg-hw,avg+hw,
                            *(st.mean(x[i] for x in arm) for i in (2,4) for arm in (single,split))))
    with PREVIOUS.open() as f:
        old = list(csv.reader(f))[1:]
    if len(old)!=len(controls):
        raise ValueError('Grid length')
    for x,y in zip(controls,old):
        if x[0]!=y[0] or len(x)!=len(y) or any(not abs(a-float(b))<=.00000051
                                               for a,b in zip(x[1:],y[1:])):
            raise ArithmeticError((x,y))
    return controls


def calendar(demand):
    """End-of-day common trigger. No observation of future demand or actual receipts."""
    if not demand or any(type(d) is not int or d<0 for d in demand):
        raise ValueError('Expected daily whole requests')
    balance = 100
    days = []
    blocked = 0
    for i,req in enumerate(demand,1):
        balance -= req
        if balance<=70 and i+2<=len(demand):
            if len(days)<30:
                days.append(i)
                balance += 40
            else:
                blocked += 1
    return days,blocked


def draws(r):
    u,a,b,c,h = [random.Random(12100000+5*r+i) for i in range(5)]
    demand = [u.randint(12,28) for _ in range(60)]
    orders,blocked = calendar(demand)
    innovations = [(a.random(),b.random(),c.random(),h.random()) for _ in orders]
    return demand,orders,blocked,innovations


def shocks(innovations,c,h):
    if not (0<=c<=1 and 0<=h<=1):
        raise ValueError('Invalid probability')
    out = []
    copied = 0
    for a,b,v,z in innovations:
        if out and z<h:
            out.append(out[-1])
            copied += 1
        else:
            first = a<.25
            out.append((first, first if v<c else b<.25))
    return out,copied


def ledger(demand, orders, blocked, flags, split, trace=None):
    """Apply the same precomputed order dates in both arms. Lost requests never return."""
    if len(orders)!=len(flags) or len(orders)>30 or sorted(set(orders))!=orders or any(
            d<1 or d>len(demand)-2 for d in orders):
        raise ValueError('Invalid order calendar')
    arrivals = [0]*(len(demand)+7)
    stock = 100
    lost = shortage = holding = served = ordered = pipe = plan = 0
    daily = dict(zip(orders,flags))
    for i,need in enumerate(demand,1):
        receipt = arrivals[i]
        pipe -= receipt
        stock += receipt
        issue = min(need,stock)
        served += issue
        stock -= issue
        lost += need-issue
        shortage += issue<need
        holding += 4*stock
        plan += need
        before = 100+40*ordered-plan
        if i in daily:
            x,y = daily[i]
            arrivals[i+2+4*x] += 20
            arrivals[i+2+4*(y if split else x)] += 20
            ordered += 1
            pipe += 40
        if (stock+pipe+served != 100+40*ordered or served+lost!=plan or pipe<0 or
                400*ordered>12000):
            raise ArithmeticError('Daily reconciliation')
        if trace is not None:
            a,b = daily.get(i,('',''))
            trace.append((i,need,receipt,issue,need-issue,stock,before,40*int(i in daily),
                          int(a) if a!='' else '',int(b) if b!='' else '',pipe,400*ordered))
    if sum(arrivals[len(demand)+1:])!=pipe or ordered!=len(orders):
        raise ArithmeticError('Outstanding quantity')
    return Result(plan,lost,shortage,holding,ordered*400,blocked,stock,pipe)


def below(x):
    return 100*x.lost > 2*x.demand


def interval(data):
    mu = st.fmean(data)
    se = st.stdev(data)/math.sqrt(len(data))
    return mu,se,mu-Z*se,mu+Z*se


def csv_out(out, file, fields, rows):
    with (out/file).open('x',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def arm_summary(xs):
    return [100*(1-sum(x.lost for x in xs)/sum(x.demand for x in xs)),
            100*st.fmean(below(x) for x in xs),st.fmean(x.shortage_days for x in xs),
            st.fmean(x.lost for x in xs),st.fmean(x.holding_cents for x in xs)/100,
            st.fmean(x.end_stock for x in xs),st.fmean(x.end_pipeline for x in xs)]


def run(out):
    reference_controls(inputs())
    checks = extension_controls()
    paths = [draws(r) for r in range(N)]
    reports,summary,shifts,flows,clocks = [],[],[],[],[]
    for c,h in itertools.product(COPY,PERSIST):
        single,split = [],[]
        all_orders = retained = a_late = b_late = both = 0
        for r,(demand,orders,blocked,innovations) in enumerate(paths):
            flags,k = shocks(innovations,c,h)
            all_orders += len(orders)
            retained += k
            a_late += sum(a for a,b in flags)
            b_late += sum(b for a,b in flags)
            both += sum(a and b for a,b in flags)
            for dst,mode in ((single,False),(split,True)):
                trace = [] if r==0 else None
                dst.append(ledger(demand,orders,blocked,flags,mode,trace))
                if trace:
                    flows.extend((c,h,'split' if mode else 'single',*row) for row in trace)
            x,y = single[-1],split[-1]
            if x.committed_usd != y.committed_usd or (c==1 and x!=y):
                raise ArithmeticError('Matching failed')
            reports.append((c,h,r,len(orders),len(orders)*420,int(len(orders)*420>12000),*x,*y))
        clocks.append((c,h,all_orders,all_orders-N,a_late,b_late,both,retained,
                       a_late/all_orders,b_late/all_orders,both/all_orders,.0625+.1875*c,
                       retained/(all_orders-N)))
        diffs = [(y.shortage_days-x.shortage_days,y.lost-x.lost,100*(below(y)-below(x)))
                 for x,y in zip(single,split)]
        if h==0:
            baseline = diffs
        else:
            change = [[d[i]-b[i] for d,b in zip(diffs,baseline)] for i in range(3)]
            shifts.append((c,h,*(v for column in change for v in interval(column))))
        premium_blocked = sum(x.committed_usd*21>12000*20 for x in single)
        summary.append((c,h,N,st.fmean(x.committed_usd for x in single),premium_blocked,
                        *arm_summary(single),*arm_summary(split),
                        *(v for column in zip(*diffs) for v in interval(column))))
    out.mkdir(parents=True,exist_ok=False)
    key = 'copy retain '
    names = lambda columns:' '.join(arm+'_'+x for arm in ['single','split'] for x in columns)
    stats = ' '.join(outcome+'_'+field for outcome in ('days','lost','failure_pp')
                     for field in ('mean','se','lo','hi'))
    profile = names('fill_pct below_pct shortage_days lost holding_usd end_stock pipeline'.split())
    csv_out(out,'controls.csv','setting difference_days lower upper single_days split_days '
            'single_usd split_usd',checks)
    csv_out(out,'pairs.csv',key+'rep orders repriced_usd over_cap '+names(Result._fields),reports)
    csv_out(out,'summary.csv',key+'pairs committed_usd repriced_over_cap_count '+profile+' '+stats,summary)
    csv_out(out,'change.csv',key+stats,shifts)
    csv_out(out,'delays.csv',key+'orders transitions late_a late_b both retained share_a share_b '
            'joint target_joint retention_share',clocks)
    csv_out(out,'first.csv',key+'arm day demand receipts served lost close balance_before order_units '
            'late_a late_b end_pipeline commitment_usd',flows)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_directory',type=Path)
    run(parser.parse_args().new_directory)
