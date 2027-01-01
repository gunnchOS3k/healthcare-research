"""A02 opening conditions. Standard library only. No imports of earlier simulation code."""
import argparse
import csv
import hashlib
import heapq
import math
import random
import statistics
from collections import deque
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
HISTORY = HERE / '../../../operations/HA-01/daily.csv'
BLOCKS = [(0, 120, 4), (120, 360, 6), (360, 480, 4)]
CELLS = [(1, 'uniform', 1), (1, 'uniform', .8),
         (1.25, 'uniform', .8), (1.25, 'mixture', .8)]
DAYS = range(1, 901)
ARMS = {'desk': (3, 6), 'bay': (2, 7)}
Z = statistics.NormalDist().inv_cdf(1 - .05 / (2 * 88))


def verify_inputs():
    for record in (HERE / 'inputs.sha256').read_text().splitlines():
        digest, name = record.split('  ', 1)
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Frozen input changed: {name}')


def request(t, u, v, shape, scale):
    duration = 30 + 60*v if shape == 'uniform' else (40 if v < .8 else 140)
    return t, 12 + 12*u, duration * scale


def historical(day, rate, shape, scale):
    stream = random.Random(8600000 + day).random
    rows = []
    for t, stop, hourly in BLOCKS:
        while True:
            t -= math.log1p(-stream())*60 / (hourly*rate)
            if t >= stop:
                break
            rows.append(request(t, stream(), stream(), shape, scale))
    return rows


def holdout(day, rate, shape, scale):
    counts, times, intake, stay = [random.Random(2027010100 + 4*day + s).random
                                   for s in range(4)]
    rows = []
    for start, stop, hourly in BLOCKS:
        cutoff = math.exp(-hourly * rate * (stop-start) / 60)
        product = counts()
        arrivals = []
        while product > cutoff:
            arrivals.append(start + (stop-start)*times())
            product *= counts()
        rows.extend(request(t, intake(), stay(), shape, scale) for t in sorted(arrivals))
    return rows


def compress(rows, rush):
    return [(0 if i < rush else t, u, v) for i, (t, u, v) in enumerate(rows)]


def calendar(rows, desks, bays, occupied=0, *, release=60):
    """Events at a single global clock. Position in rows is the immutable request ID."""
    if not 10 <= release <= 60:
        raise ValueError('Opening release outside benchmark range')
    if min(desks, bays) < 1 or not 0 <= occupied <= bays:
        raise ValueError('Infeasible capacity')
    if any(not (0 <= t < 480 and 0 < u < math.inf and 0 < v < math.inf)
           for t, u, v in rows):
        raise ValueError('Invalid arrival or duration')
    arrival, transfer, reset = range(3)
    events = [(t, arrival, i) for i, (t, _, _) in enumerate(rows)]
    events += [(release, reset, -i-1) for i in range(occupied)]
    heapq.heapify(events)
    at_desk, at_bay = deque(), deque()
    free_d, free_b = desks, bays - occupied
    intake = [None] * len(rows)
    result = [None] * len(rows)
    while events:
        now, kind, i = heapq.heappop(events)
        if kind == arrival:
            at_desk.append(i)
        elif kind == transfer:
            free_d += 1
            at_bay.append((i, now))
        else:
            free_b += 1
        while at_desk and free_d:
            j = at_desk.popleft()
            free_d -= 1
            intake[j] = now
            heapq.heappush(events, (now + rows[j][1], transfer, j))
        while at_bay and free_b:
            j, finish = at_bay.popleft()
            free_b -= 1
            leave = now + rows[j][2]
            result[j] = (rows[j][0], intake[j], finish, now, leave, leave+10)
            heapq.heappush(events, (leave+10, reset, j))
    if (at_desk or at_bay or free_d != desks or free_b != bays or
            any(r is None or tuple(sorted(r)) != r for r in result)):
        raise ArithmeticError('Clock or drain failed')
    return result


class Day(NamedTuple):
    mean_min: float
    long_pct: float
    done: int
    active: int
    overrun_min: float


def summarize(trace):
    waits = [start-t + (enter-finish) for t, start, finish, enter, _, _ in trace]
    n = len(waits) or 1
    return Day(math.fsum(waits)/n, 100*sum(w > 60 for w in waits)/n,
               sum(r[4] <= 600 for r in trace), sum(r[4] > 600 for r in trace),
               max(0, max((r[5] for r in trace), default=0)-600))


def replay(path=HISTORY):
    seen = set()
    audit = {(c, a): [0, 0, 0., 0., 0.] for c in CELLS for a in ARMS}
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            c = (float(row['rate']), row['shape'], float(row['scale']))
            if c not in CELLS:
                continue
            d = int(row['day'])
            if d not in DAYS or (c, d) in seen:
                raise ValueError('Invalid or repeated day')
            seen.add((c, d))
            rows = historical(d, *c)
            if len(rows) != int(row['visits']):
                raise ValueError('Request count mismatch')
            for arm, capacity in ARMS.items():
                actual = summarize(calendar(rows, *capacity))
                record = audit[c, arm]
                record[0] += 1
                record[1] += len(rows)
                for i, field in enumerate(Day._fields):
                    ref = float(row[f'{arm}_{field}'])
                    error = abs(actual[i] - ref)
                    if not error <= (0 if i in (2, 3) else .00000051):
                        raise ArithmeticError((c, d, arm, field, actual[i], ref))
                    if i in (0, 1, 4):
                        j = {0: 2, 1: 3, 4: 4}[i]
                        record[j] = max(record[j], error)
    if len(seen) != len(CELLS)*len(DAYS):
        raise ValueError('Incomplete historical grid')
    return [(*c, a, *v) for (c, a), v in audit.items()]


def interval(diffs):
    mean = statistics.fmean(diffs)
    se = statistics.stdev(diffs) / math.sqrt(len(diffs))
    return mean, se, mean-Z*se, mean+Z*se


def screen(minutes, tail):
    lo, hi = minutes[-2:]
    label = ('bay' if hi < -3 else 'desk' if lo > 3 else
             'within' if -3 <= lo and hi <= 3 else 'unresolved')
    warning = (label == 'bay' and tail[-2] > 2) or (label == 'desk' and tail[-1] < -2)
    return label, int(warning)


def save(path, header, data):
    with path.open('x', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        w.writerows(data)


def experiment(out):
    verify_inputs()
    checks = replay()
    out.mkdir(parents=True, exist_ok=False)
    common = 'rate shape scale '
    save(out/'replay.csv', common + 'arm days visits max_abs_mean_min max_abs_long_pp max_abs_overrun_min', checks)
    daily, levels, changes = [], [], []
    for c in CELLS:
        requests = [holdout(d, *c) for d in DAYS]
        for rush in (0, 6):
            for occupied in (0, 3, 6):
                key = (*c, rush, occupied)
                pairs = []
                for d, rows in zip(DAYS, requests):
                    day = compress(rows, rush)
                    desk, bay = [summarize(calendar(day, *capacity, occupied))
                                 for capacity in ARMS.values()]
                    pairs.append((bay.mean_min-desk.mean_min, bay.long_pct-desk.long_pct,
                                  desk.overrun_min, bay.overrun_min))
                    daily.append((*key, d, len(day), *pairs[-1]))
                minutes, tail, desk_over, bay_over = zip(*pairs)
                m, t = interval(minutes), interval(tail)
                levels.append((*key, *m, *t, *screen(m, t),
                               statistics.fmean(desk_over), statistics.fmean(bay_over)))
                if (rush, occupied) == (0, 0):
                    baseline = pairs
                else:
                    delta = [interval([x[i]-y[i] for x, y in zip(pairs, baseline)])
                             for i in (0, 1)]
                    changes.append((*key, *delta[0], *delta[1]))
    common += 'rush occupied '
    stats = 'mean_min se_min lo_min hi_min mean_pp se_pp lo_pp hi_pp '
    save(out/'daily.csv', common+'day visits diff_min diff_pp desk_over_min bay_over_min', daily)
    save(out/'levels.csv', common+stats+'decision tail_warning desk_over_min bay_over_min', levels)
    save(out/'changes.csv', common+stats, changes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_directory', type=Path)
    experiment(parser.parse_args().new_directory)
