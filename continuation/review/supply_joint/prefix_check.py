"""Post-run analytical check under the common exogenous order calendar."""
import argparse
import csv
import itertools
from pathlib import Path
import joint


def prefixes(requests, receipts, initial=100):
    """Lost requests equal increases in the positive running maximum shortfall."""
    if len(requests)!=len(receipts):
        raise ValueError('Mismatched calendar')
    need = itertools.accumulate(requests)
    deliveries = itertools.accumulate(receipts)
    gaps = [d-initial-r for d,r in zip(need,deliveries)]
    maxima = list(itertools.accumulate([0]+gaps, max))
    losses = [y-x for x,y in zip(maxima,maxima[1:])]
    close = [n-g for n,g in zip(maxima[1:],gaps)]
    return losses,close


def compare(requests, orders, flags):
    # Reconstruct calendar via cumulative threshold crossings, ignoring stocks.
    expected = []
    for day, total in enumerate(itertools.accumulate(requests),1):
        if total>=30+40*len(expected) and day<=len(requests)-2 and len(expected)<30:
            expected.append(day)
    if expected!=orders:
        raise ArithmeticError('Calendar mismatch')
    a,b = [0]*len(requests),[0]*len(requests)
    for day,(x,y) in zip(orders,flags):
        for arr,late in ((a,x),(b,y)):
            idx = day+(6 if late else 2)-1
            if idx<len(arr):
                arr[idx] += 40
    half = [(x+y)//2 for x,y in zip(a,b)]
    return [prefixes(requests,arr) for arr in (a,b,half)]


def run(out):
    joint.inputs()
    rows = []
    with (joint.HERE/'results/pairs.csv').open() as f:
        for row in csv.DictReader(f):
            c,h,r = float(row['copy']),float(row['retain']),int(row['rep'])
            demand,days,_,innovations = joint.draws(r)
            flags,_ = joint.shocks(innovations,c,h)
            options = compare(demand,days,flags)
            (a,_),(b,_),(s,_) = options
            for k,(lost,closing) in zip(('single','B','split'),options):
                if k=='B':
                    continue
                metrics = (sum(lost),sum(x>0 for x in lost),sum(closing)*4,closing[-1])
                actual = tuple(int(row[k+'_'+field]) for field in
                               ['lost','shortage_days','holding_cents','end_stock'])
                if metrics!=actual:
                    raise ArithmeticError((k,c,h,r))
            margin = sum(a)+sum(b)-2*sum(s)
            if margin<0:
                raise ArithmeticError('Convexity violated')
            na,nb,ns = [sum(z>0 for z in x) for x in (a,b,s)]
            rows.append((c,h,r,sum(a),sum(b),sum(s),margin/2,na,nb,ns,int(ns>max(na,nb))))
    if len(rows)!=9*joint.N:
        raise ValueError('Incomplete path grid')
    joint.csv_out(out.parent,out.name,'copy retain rep lost_a lost_b lost_split '
                  'average_lost_minus_split days_a days_b days_split more_days_than_both',rows)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_file',type=Path)
    run(parser.parse_args().new_file)
