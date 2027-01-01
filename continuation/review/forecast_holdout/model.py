"""Fixed-budget four-service forecasts. All data synthetic, standard library only."""
import csv
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent
ORIGINAL = ROOT.parents[2] / 'projects' / 'AI-01'
TECH = ROOT.parents[1] / 'extensions' / 'tech'
AREAS = ('Meadow', 'Harbor', 'Central', 'Market')
GROUPS = {'all': (0, 1, 2, 3), 'low': (0, 1), 'high': (2, 3),
          **{name: (i,) for i, name in enumerate(AREAS)}}
DEN = {'frozen': 8, 'lag7': 1, 'mean7': 7, 'weekday4': 4, 'neighbors3': 3}
POINTS = {'frozen': 1, 'lag7': 0, 'mean7': 1, 'weekday4': 1, 'neighbors3': 3}
DAY1 = date(2025, 6, 30)
SEEDS = range(4100, 4132)
BUDGETS = (90, 100, 110)


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def calendar(raw):
    check(len(raw) == 175, 'Need 175 rows')
    observed = []
    for i, row in enumerate(raw):
        check(list(row) == ['date', *AREAS], 'Schema')
        check(row['date'] == (DAY1 + timedelta(days=i-175)).isoformat(), 'Non-contiguous date')
        check(all(row[k] and row[k].isdigit() for k in AREAS), 'Invalid count')
        observed.append(tuple(int(row[k]) for k in AREAS))
    return observed


def load():
    for line in (ROOT / 'design.sha256').read_text().splitlines():
        digest, path = line.split()
        check(sha256((ROOT / path).read_bytes()).hexdigest() == digest, 'Source drift ' + path)
    return calendar(read(ORIGINAL / 'demand.csv'))


def weekday_sums(observed):
    check(len(observed) == 175, 'Wrong warm start')
    return [tuple(map(sum, zip(*observed[112+d:168:7]))) for d in range(7)]


def capacity(weights, percent):
    # The frozen weights are eight-count sums. Divide by 8*100 and round once.
    return (sum(weights) * percent + 400) // 800


def paths(levels, seed):
    rng = Random(seed)
    stable, shift = [], []
    for t in range(84):
        y = tuple(max(0, (m+4)//8 + int((2*r+1)*rng.random()) - r)
                  for m, r in zip(levels[t % 7], (2, 3, 8, 6)))
        a, b, c, d = y
        x, z = (min(6, c), min(4, d)) if 28 <= t < 56 else (0, 0)
        stable.append(y)
        shift.append((a+x, b+z, c-x, d-z))
    return {'stable': stable, 'shift': shift}


def snapshot(past, lagged):
    """Only the 63 preceding dates are accepted. The caller withholds the target."""
    check(len(past) == 63 and all(len(r) == 4 for r in past), 'History dimensions')
    visible = list(past)
    if lagged:
        visible[56:] = [(3*a//4, 3*b//4, c, d) for a, b, c, d in visible[56:]]
    return tuple(zip(*visible))


def profile(series):
    check(len(series) == 63, 'Require 63 previous values')
    block_sums = [sum(series[i:i+7]) for i in range(0, 63, 7)]
    # A candidate is the first day after one of the eight completed earlier blocks.
    distances = [(abs(block_sums[8] - block_sums[i]), 56-7*i) for i in range(8)]
    lags = tuple(lag for _, lag in sorted(distances)[:3])
    return dict(lag7=series[56], mean7=block_sums[8], weekday4=sum(series[35::7]),
                neighbors3=sum(series[-lag] for lag in lags)), lags


def predict(past, lagged, frozen):
    area_outputs = [profile(series) for series in snapshot(past, lagged)]
    weights = {key: tuple(output[0][key] for output in area_outputs) for key in DEN if key != 'frozen'}
    return {'frozen': frozen, **weights}, tuple(item[1] for item in area_outputs)


def allocate(weights, budget, t):
    check(len(weights) == 4 and min(weights) >= 0 and budget >= 0, 'Invalid allocation inputs')
    if not any(weights):
        weights = (1, 1, 1, 1)
    total = sum(weights)
    alloc, remainders = map(list, zip(*(divmod(w*budget, total) for w in weights)))
    order = sorted(range(4), key=lambda i: (-remainders[i], (i-t) % 4))
    for i in order[:budget - sum(alloc)]:
        alloc[i] += 1
    check(sum(alloc) == budget and min(alloc) >= 0, 'Conservation')
    return tuple(alloc)


def losses(y, allocation):
    short = tuple(max(0, a-b) for a, b in zip(y, allocation))
    pooled = max(0, sum(y)-sum(allocation))
    avoid = sum(short) - pooled
    idle = sum(max(0, b-a) for a, b in zip(y, allocation))
    check(avoid == min(idle, sum(short)), 'Placement identity')
    return short, pooled, avoid
