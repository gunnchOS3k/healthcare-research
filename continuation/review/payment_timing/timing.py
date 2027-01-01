"""Fictional batch-priority experiment. Offline, write only to a new explicit output folder."""
import argparse
import csv
from io import StringIO
from itertools import combinations, product
from math import comb
from typing import NamedTuple
from pathlib import Path
from controls import HERE, OPEN, check, flows, reconcile

PRIMARY = (2,100,16,28)
ALL = tuple(range(1,13))
GRID = tuple(product((1,2,3),(100,120),(13,16,24),(5,28)))
POLICIES = {k:list(combinations(ALL,k)) for k in range(13)}


def money(cents):
    return ('-' if cents < 0 else '') + str(abs(cents)//100) + '.' + f'{abs(cents)%100:02d}'


def stamp(day):
    return f'M{(day-1)//30+1:02d}D{(day-1)%30+1:02d}' if day else ''


def label(ids):
    return ' '.join(map(str,ids)) if ids else 'none'


class Score(NamedTuple):
    low: int
    low_day: int
    first: int
    days: int
    depth: int
    hidden: int

    @property
    def extra(self):
        return max(0,-self.low)

    def export(self):
        return dict(earliest_negative=stamp(self.first), first_low=stamp(self.low_day),
                    minimum=money(self.low), extra_opening=money(self.extra),
                    negative_days=self.days, shortfall_unit_days=money(self.depth),
                    hidden_days=self.hidden)


def month_events(m, opening, expense, ordinary, early, adj, adj_day):
    """Compress constant balance runs. Net events on the same date before scoring that day."""
    entries = [(10, -(expense//2)), (25, -(expense-expense//2)),
               (5 if early else 28, ordinary), (adj_day, adj)]
    net = {1:0}
    for d,v in entries:
        check(1<=d<=30,'Day outside model')
        if v:
            net[d] = net.get(d,0)+v
    balance, first, days, depth = opening, 0, 0, 0
    low, low_day = opening, 30*(m-1)+1
    trace = []
    starts = sorted(net)
    for day, next_day in zip(starts, starts[1:]+[31]):
        position = 30*(m-1)+day
        balance += net[day]
        length = next_day-day
        if day == 1 or balance < low:
            low, low_day = balance, position
        if balance < 0:
            first = first or position
            days += length
            depth -= balance*length
        trace.append(dict(month=m, start_day=day, through_day=next_day-1, net_flow=money(net[day]),
                          end_of_day=money(balance), negative_days=length if balance<0 else 0))
    return balance, Score(low, low_day, first, days, depth, days if balance>=0 else 0), trace


def prepare(records, setting, plan='linked'):
    lag,scale,settle,day = setting
    pay,cost,adj = flows(records, plan,50,scale)
    margin = sum(pay) + adj - sum(cost)
    parts, monthly = [], []
    amount = OPEN
    for m in range(1,25):
        i = m-lag if 1<=m-lag<=12 else 0
        expense = cost[m-1] if m<=12 else 0
        ordinary = pay[i-1] if i else 0
        settlement = adj if m==settle else 0
        options = [month_events(m,amount,expense,ordinary,early,settlement,day) for early in (False,True)]
        amount += ordinary+settlement-expense
        check(all(o[0]==amount for o in options), 'Within-month ordering changed monthly close')
        monthly.append(amount)
        parts.append((i,options[0],options[1]))
    check(amount == OPEN + margin, 'End balance mismatch')
    return parts, tuple(monthly), margin, adj


def evaluate(parts, chosen, expected, trace=None):
    low, low_day, first, days, depth, hidden = OPEN, 1, 0, 0, 0, 0
    calendar = []
    for bill, late, early in parts:
        close, r, events = early if bill in chosen else late
        calendar.append(close)
        if r.low < low:
            low, low_day = r.low,r.low_day
        first = first or r.first
        days += r.days
        depth += r.depth
        hidden += r.hidden
        if trace is not None:
            trace.extend(events)
    check(tuple(calendar)==expected,'Monthly trajectory changed')
    return Score(low, low_day, first, days, depth, hidden)


def rank(rows):
    best = min(rows,key=lambda x:(x[1].extra,x[1].depth,x[0]))
    worst = min(rows,key=lambda x:(-x[1].extra,-x[1].depth,x[0]))
    return best, worst


def encode(rows):
    stream = StringIO()
    w = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    records = reconcile()
    front, detail, extremes, note, common = [], [], [], [], []
    margins = {}
    for plan, setting in [('linked',t) for t in GRID]+[('visit',(1,100,16,28))]:
        lag,scale,settle,day = setting
        parts, monthly, margin, adj = prepare(records, setting, plan)
        check(margins.setdefault((plan,scale),margin)==margin,'Timing altered earnings')
        keys = dict(plan=plan, lag=lag, outside_pct=scale, settlement_month=settle if plan=='linked' else '',
                    settlement_day=day if plan=='linked' else '')
        desc = dict(**keys, settlement=money(adj), margin=money(margin), final=money(monthly[-1]),
                    minimum_month_end=money(min(monthly)), negative_ends=sum(v<0 for v in monthly))
        for m,value in enumerate(monthly,1):
            common.append(dict(**keys, month=m, common_close=money(value)))
        if plan=='linked':
            first_clear = None
            for k, choices in POLICIES.items():
                rows = [(ids, evaluate(parts,ids,monthly)) for ids in choices]
                check(len(rows)==comb(12,k),'Subset omission')
                (ids,b), (worst_ids,w) = rank(rows)
                chronological = rows[0][1]
                safe = sum(s.extra==0 for _,s in rows)
                if safe and first_clear is None:
                    first_clear = k
                if first_clear is not None:
                    check(safe>0,'More early releases removed feasible policy')
                front.append(dict(**keys, k=k, subsets=len(rows), nonnegative=safe,
                                  best_ids=label(ids), best_extra=money(b.extra),
                                  best_unit_days=money(b.depth), best_days=b.days,
                                  first_k_extra=money(chronological.extra),
                                  first_k_unit_days=money(chronological.depth),
                                  worst_ids=label(worst_ids), worst_extra=money(w.extra),
                                  worst_unit_days=money(w.depth)))
                if setting==PRIMARY:
                    for subset,s in rows:
                        detail.append(dict(k=k, early_ids=label(subset), **s.export()))
                    if k in (0,12) or k==first_clear:
                        trace=[]
                        evaluate(parts,ids,monthly,trace)
                        note.extend(dict(k=k, early_ids=label(ids), **i) for i in trace)
        else:
            first_clear = ''
        for policy,ids in [('late',()),('early',ALL)]:
            score = evaluate(parts,ids,monthly)
            extremes.append(dict(**desc, policy=policy, **score.export(),
                                 min_k_without_deficit='' if first_clear is None else first_clear))
    return {k+'.csv':encode(v) for k,v in dict(extremes=extremes, frontier=front, primary=detail,
                                            trace=note, month_ends=common).items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new',type=Path,help='Create new local output directory')
    args = parser.parse_args()
    tables = analyze()
    if args.new:
        args.new.mkdir(mode=0o700,exist_ok=False)
    for name, data in tables.items():
        if args.new:
            with (args.new/name).open('xb') as f:
                f.write(data)
        else:
            check((HERE/'tables'/name).read_bytes()==data, 'Result mismatch ' + name)
        print('Created' if args.new else 'Matched',name,data.count(b'\n')-1,'rows')
