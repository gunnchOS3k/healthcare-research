"""Rebuild the B05 private allocation experiment in memory. Offline, read-only by default."""
import argparse
import csv
import io
from collections import defaultdict
from datetime import timedelta
from itertools import product
from pathlib import Path
from model import (AREAS, BUDGETS, DAY1, DEN, GROUPS, POINTS, ROOT, SEEDS, allocate, capacity,
                   check, load, losses, paths, predict, weekday_sums)
from reconcile import verify

ARMS = ('stable', 'shift')
FEEDS = ('final', 'lag7low')
PERIODS = ('all', '01-28', '29-56', '57-84')


def fmt(v, n):
    return f'{v/n:.6f}' if n else ''


def encode(rows):
    f = io.StringIO()
    writer = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue().encode()


class Totals:
    def __init__(self):
        self.areas = [[0]*5 for _ in AREAS]
        self.pooled = self.avoid = self.budget = self.days = 0

    def record(self, columns, budget, pooled, avoid):
        self.budget += budget
        self.pooled += pooled
        self.avoid += avoid
        self.days += 1
        for totals, values in zip(self.areas, columns):
            for j, value in enumerate(values):
                totals[j] += value

    def group(self, group):
        return tuple(map(sum, zip(*(self.areas[i] for i in GROUPS[group]))))


def plan(past, lagged, fixed, t, pct):
    weights, lags = predict(past, lagged, fixed)
    budgets = {p: capacity(fixed, p) for p in pct}
    # Decisions are fixed before receiving today's final observations.
    jobs = [(p, method, w, budgets[p], allocate(w, budgets[p], t))
            for p in pct for method, w in weights.items()]
    return jobs, lags


def analyze():
    source = load()
    verify(source)
    fixed = weekday_sums(source)
    scores, details = defaultdict(Totals), {}
    trace, future = [], []
    for seed in SEEDS:
        pairs = paths(fixed, seed)
        for t, (y, shifted) in enumerate(zip(pairs['stable'], pairs['shift'])):
            check(sum(y) == sum(shifted), 'Unpaired system totals')
            future.append(dict(seed=seed, day=t+1, date=DAY1+timedelta(days=t),
                               **dict(zip(AREAS, y)), to_Meadow=shifted[0]-y[0],
                               to_Harbor=shifted[1]-y[1], tickets100=capacity(fixed[t%7], 100)))
        for arm, feed in product(ARMS, FEEDS):
            history = list(source[-63:])
            for t in range(84):
                jobs, lags = plan(history, feed == 'lag7low', fixed[t % 7], t, BUDGETS)
                y = pairs[arm][t]
                history = history[1:] + [y]
                for p, method, numer, budget, alloc in jobs:
                    short, pooled, avoid = losses(y, alloc)
                    den = DEN[method]
                    fields = [(actual, seats, missed, abs(actual*den-n), int(missed>0))
                              for actual, seats, missed, n in zip(y, alloc, short, numer)]
                    for block in (PERIODS[0], PERIODS[1+t//28]):
                        key = (arm, feed, p, block, method)
                        scores[key].record(fields, budget, pooled, avoid)
                        path_score = details.setdefault((seed, *key), [0,0,0,0,0])
                        path_score[0] += avoid
                        path_score[1] += sum(short[:2])
                        path_score[2] += sum(short[2:])
                        path_score[3] += pooled
                        path_score[4] += sum(row[3] for row in fields)
                    if seed == 4100 and (arm, feed, p) == ('shift', 'lag7low', 100):
                        trace.append(dict(day=t+1, target=DAY1+timedelta(days=t), method=method,
                                          denominator=den, numerators=' '.join(map(str,numer)),
                                          neighbor_lags=' | '.join(' '.join(map(str,s)) for s in lags)
                                              if method == 'neighbors3' else '',
                                          budget=budget, allocations=' '.join(map(str,alloc)),
                                          actual=' '.join(map(str,y)), shortage=' '.join(map(str,short)),
                                          unavoidable=pooled, avoidable=avoid))

    overview, groups, paired, byseed = [], [], [], []
    for arm, feed, p, block in product(ARMS, FEEDS, BUDGETS, PERIODS):
        setting = dict(path=arm, feed=feed, pct=p, block=block)
        n_days = 84 if block == 'all' else 28
        for method, den in DEN.items():
            key = (arm, feed, p, block, method)
            stat = scores[key]
            total, seats, miss, ae, miss_days = stat.group('all')
            check(seats == stat.budget and miss == stat.pooled+stat.avoid and
                  stat.days == n_days*len(SEEDS), 'Aggregate identity')
            if feed == 'lag7low' and method == 'frozen':
                check(vars(stat) == vars(scores[(arm, 'final', p, block, method)]), 'Static policy changed')
            overview.append(dict(**setting, model=method, paths=len(SEEDS), days_per_path=n_days,
                                 actual=total, tickets=seats, shortage=miss, pooled=stat.pooled,
                                 avoidable=stat.avoid, avoidable_per_path=fmt(stat.avoid,len(SEEDS)),
                                 mae=fmt(ae,den*4*stat.days), explanation_points=POINTS[method]))
            for group in GROUPS:
                a, alloc, lack, err, n_short = stat.group(group)
                days = len(GROUPS[group])*stat.days
                groups.append(dict(**setting, model=method, group=group, area_days=days, actual=a,
                                   assigned=alloc, shortage=lack, shortage_pct=fmt(100*lack,a),
                                   short_area_days=n_short, mae=fmt(err,den*days)))
            for seed in SEEDS:
                avoid, low, high, pooled, ae = details[seed, *key]
                check(avoid+pooled == low+high, 'Path identity')
                byseed.append(dict(**setting, model=method, seed=seed, low_short=low, high_short=high,
                                   pooled=pooled, avoidable=avoid, mae=fmt(ae,den*4*n_days)))
        def compare(method):
            return [details[seed, arm, feed, p, block, method] for seed in SEEDS]
        for method in DEN:
            if method == 'weekday4':
                continue
            deltas = []
            for left, right in zip(compare(method), compare('weekday4')):
                check(left[3] == right[3], 'Different pooled shortage')
                deltas.append(tuple(a-b for a, b in zip(left[:3], right[:3])))
            gap, low, high = map(list, zip(*deltas))
            paired.append(dict(**setting, model=method, reference='weekday4', mean_delta=fmt(sum(gap),len(gap)),
                               minimum=min(gap), maximum=max(gap), wins=sum(g<0 for g in gap),
                               ties=gap.count(0), losses=sum(g>0 for g in gap),
                               low_short_delta=fmt(sum(low),len(gap)), high_short_delta=fmt(sum(high),len(gap))))
    return {name+'.csv': encode(rows) for name, rows in dict(
        paths=future, example=trace, totals=overview, group_scores=groups, pairs=paired, seeds=byseed).items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new', type=Path, help='Output to a previously nonexistent folder')
    args = parser.parse_args()
    tables = analyze()
    if args.new:
        args.new.mkdir(mode=0o700, exist_ok=False)
    for name, data in tables.items():
        if args.new:
            with (args.new / name).open('xb') as f:
                f.write(data)
        else:
            check((ROOT/'tables'/name).read_bytes() == data, 'Stale results ' + name)
        print('Created' if args.new else 'Matched',name,data.count(b'\n')-1,'rows')


if __name__ == '__main__':
    main()
