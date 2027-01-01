"""Separate primary calculation using dated report availability and rational quotas.

No imports of the study implementation. Uses only the original file and retained result tables.
This is a computational check by the same assistant. Independent human validation stays open.
"""
import csv
from collections import defaultdict
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = ('Meadow', 'Harbor', 'Central', 'Market')
DAY = timedelta(days=1)


def rows(path):
    with path.open() as src:
        return list(csv.DictReader(src))


def validation():
    history = {date.fromisoformat(r['date']): tuple(int(r[n]) for n in NAMES)
               for r in rows(HERE.parents[2] / 'projects' / 'AI-01' / 'demand.csv')}
    synthetic = defaultdict(list)
    for row in rows(HERE / 'tables' / 'paths.csv'):
        synthetic[int(row['seed'])].append(row)
    target = {(int(r['seed']), r['model']): r for r in rows(HERE / 'tables' / 'seeds.csv')
              if (r['path'], r['feed'], r['pct'], r['block']) == ('shift', 'lag7low', '100', 'all')}
    comparisons = days = 0
    for seed, path in synthetic.items():
        seen = dict(history)
        totals = defaultdict(lambda: [0, 0, 0, 0, F()])
        for row in path:
            when = date.fromisoformat(row['date'])
            origin = when - DAY
            if max(seen) != origin:
                raise ValueError('History skips target origin')
            levels = [F(sum(history[k][a] for k in history
                            if k.weekday() == when.weekday() and 8 <= (max(history)+DAY-k).days <= 63), 8)
                      for a in range(4)]
            seats = int(sum(levels) + F(1, 2))
            if seats != int(row['tickets100']):
                raise ValueError('Frozen budget mismatch')
            forecasts = defaultdict(list)
            for i in range(4):
                def asof(lag):
                    stamp = when - lag*DAY
                    observed = seen[stamp][i]
                    revision_due = stamp + 7*DAY
                    if i < 2 and revision_due > origin:
                        return int(F(3 * observed, 4))
                    return observed
                def last_week(offset):
                    return sum(asof(day + offset) for day in range(1, 8))
                recent = last_week(0)
                nearest = sorted(range(7, 57, 7), key=lambda j: abs(last_week(j)-recent))[:3]
                forecasts['frozen'].append(levels[i])
                forecasts['lag7'].append(F(asof(7)))
                forecasts['mean7'].append(F(recent, 7))
                forecasts['weekday4'].append(F(sum(asof(j) for j in range(7, 29, 7)), 4))
                forecasts['neighbors3'].append(F(sum(asof(j) for j in nearest), 3))
            a, b, c, d = [int(row[s]) for s in NAMES]
            x, z = int(row['to_Meadow']), int(row['to_Harbor'])
            actual = a+x, b+z, c-x, d-z
            seen[when] = actual
            for name, values in forecasts.items():
                quotas = [f * seats / sum(values) for f in values]
                allocation = [int(q) for q in quotas]
                roll = (int(row['day'])-1) % 4
                priority = list(range(roll, 4)) + list(range(roll))
                while sum(allocation) < seats:
                    give = max(priority, key=lambda i: quotas[i]-allocation[i])
                    allocation[give] += 1
                served = [min(a, b) for a, b in zip(actual, allocation)]
                low = sum(actual[:2]) - sum(served[:2])
                high = sum(actual[2:]) - sum(served[2:])
                attainable = min(sum(actual), seats)
                measures = (low, high, sum(actual)-attainable, attainable-sum(served),
                            sum(abs(y-v) for y, v in zip(actual, values)))
                for j, value in enumerate(measures):
                    totals[name][j] += value
                days += 1
        for name, stats in totals.items():
            r = target[seed, name]
            if stats[:4] != [int(r[k]) for k in ('low_short', 'high_short', 'pooled', 'avoidable')]:
                raise ValueError(f'Failed score {seed}, {name}')
            if r['mae'] != f'{float(stats[4]/336):.6f}':
                raise ValueError('Forecast MAE disagreement')
            comparisons += 1
    return days, comparisons


if __name__ == '__main__':
    print('Checked primary policy-days and matched path summaries', *validation())
