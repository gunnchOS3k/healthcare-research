"""Private B05 decision sensitivity from frozen fictional calendars. No scoring code imported."""
from collections import defaultdict
import csv
from datetime import date, timedelta
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
AI = HERE.parents[2] / 'projects/AI-01'
PAST = HERE.parent / 'forecast_holdout/tables'
AREAS = ('Meadow', 'Harbor', 'Central', 'Market')
DEN = {'frozen': 8, 'lag7': 1, 'mean7': 7, 'weekday4': 4, 'neighbors3': 3}
POINTS = dict(zip(DEN, (1, 0, 1, 1, 3)))
GROUPS = {'all': range(4), 'low': (0, 1), 'high': (2, 3), **{v: (k,) for k, v in enumerate(AREAS)}}
PERIODS = ('01-28', '29-56', '57-84')
SEEDS = range(4100, 4132)
MAIN = ('shift', 'lag7low', 100)
WEIGHTS = (F(1), F(3, 2), F(2), F(4))


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        it = csv.DictReader(f)
        if len(set(it.fieldnames)) != len(it.fieldnames):
            raise ValueError('Duplicate header')
        return list(it)


def freeze():
    for record in (HERE / 'inputs.sha256').read_text().splitlines():
        h, file = record.split('  ')
        if sha256((HERE / file).read_bytes()).hexdigest() != h:
            raise ValueError(file)


def save(out, name, fields, records):
    with (out / (name + '.csv')).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        names = fields.split()
        w.writerow(names)
        for r in records:
            if len(names) != len(r):
                raise ValueError(name)
            w.writerow(r)


def fmt(x):
    return f'{x:.6f}'


def compare(file, rows):
    given = read(file)
    if len(rows) != len(given):
        raise ValueError(file)
    for i, (old, new) in enumerate(zip(given, rows), 2):
        if list(old.values()) != list(map(str, new)):
            raise ValueError((file, i, old, new))
    return file.name, len(given), len(given[0])


def provisional(y):
    return (3 * y[0] // 4, 3 * y[1] // 4, *y[2:])


def predict(history, lag):
    if len(history) != 63:
        raise ValueError('Need exactly 63 historical days')
    observed = list(history)
    if lag:
        observed[-7:] = list(map(provisional, history[-7:]))
    values = defaultdict(list)
    lags = []
    for y in zip(*observed):
        total = sum(y[-7:])
        prior = range(7, 57, 7)
        candidates = [(abs(total - sum(y[56 - d:63 - d])), d) for d in prior]
        days = [d for _, d in sorted(candidates)[:3]]
        values['lag7'].append(y[-7])
        values['mean7'].append(total)
        values['weekday4'].append(sum(y[-k] for k in (7, 14, 21, 28)))
        values['neighbors3'].append(sum(y[-k] for k in days))
        lags.append(' '.join(map(str, days)))
    return values, lags


def original():
    source = read(AI / 'demand.csv')
    dates = [date(2025, 1, 6) + timedelta(days=i) for i in range(175)]
    if list(map(str, dates)) != [r['date'] for r in source]:
        raise ValueError('Original dates')
    obs = [tuple(int(r[k]) for k in AREAS) for r in source]
    forecasts = [predict(obs[t-63:t], False) for t in range(63, 175)]
    output = []
    for a, name in enumerate(AREAS):
        for day, (models, lags) in enumerate(forecasts):
            t = 63 + day
            y = obs[t][a]
            for m, values in models.items():
                delta = y * DEN[m] - values[a]
                output.append((name, 'low' if a < 2 else 'high', dates[t-1], dates[t], day // 28 + 1,
                               y, m, fmt(values[a] / DEN[m]), fmt(abs(delta) / DEN[m]),
                               fmt(delta / DEN[m]) if delta > 0 else '0',
                               lags[a] if m == 'neighbors3' else ''))
    return obs, compare(AI / 'results/predictions.csv', output)


def apportion(forecast, tickets, day):
    if not sum(forecast):
        forecast = (1, 1, 1, 1)
    denom = sum(forecast)
    grants = [x * tickets // denom for x in forecast]
    # Stable sort from the day's rotating first area.
    order = [(day + j) % 4 for j in range(4)]
    order.sort(key=lambda j: tickets * forecast[j] % denom, reverse=True)
    for i in order[:tickets - sum(grants)]:
        grants[i] += 1
    return tuple(grants)


def lower(y, tickets, w):
    if w < 1:
        raise ValueError('Weight outside scope')
    return max(0, sum(y) - tickets) + (w - 1) * max(0, sum(y[:2]) - tickets)


class Account:
    def __init__(self):
        self.days = self.unavoidable = self.low_floor = 0
        self.byarea = [[0] * 5 for _ in AREAS]

    def record(self, items, unavoidable, low_floor):
        self.days += 1
        self.unavoidable += unavoidable
        self.low_floor += low_floor
        for row, part in zip(self.byarea, items):
            for j, x in enumerate(part):
                row[j] += x

    def group(self, g):
        return tuple(map(sum, zip(*(self.byarea[i] for i in GROUPS[g]))))

    def line(self):
        return self.group('low')[2], self.group('high')[2]


def reconstruct():
    history, check = original()
    fixed = [tuple(map(sum, zip(*history[112 + j:168:7]))) for j in range(7)]
    goals = defaultdict(list)
    for row in read(PAST / 'paths.csv'):
        s, t = int(row['seed']), int(row['day']) - 1
        if (s not in SEEDS or t != len(goals[s]) or
                row['date'] != str(date(2025, 6, 30) + timedelta(days=t)) or
                int(row['tickets100']) != (sum(fixed[t % 7]) + 4) // 8):
            raise ValueError('Path chronology')
        a, b, c, d = (int(row[n]) for n in AREAS)
        x, z = int(row['to_Meadow']), int(row['to_Harbor'])
        if (x, z) != ((min(c, 6), min(d, 4)) if 28 <= t < 56 else (0, 0)):
            raise ValueError('Shift amounts')
        goals[s].append({'stable': (a, b, c, d), 'shift': (a + x, b + z, c - x, d - z)})
    summary = defaultdict(Account)
    detail = defaultdict(Account)
    daily = defaultdict(list)
    for s, path, feed in product(SEEDS, ('stable', 'shift'), ('final', 'lag7low')):
        if len(goals[s]) != 84:
            raise ValueError('Path length')
        past = list(history[-63:])
        for t, target in enumerate(goals[s]):
            forecasts, _ = predict(past[-63:], feed == 'lag7low')
            forecasts['frozen'] = fixed[t % 7]
            y = target[path]
            past.append(y)
            for pct in (90, 100, 110):
                n = (pct * sum(fixed[t % 7]) + 400) // 800
                pool = lower(y, n, 1)
                forced_low = lower(y, n, 2) - pool
                for m, den in DEN.items():
                    x = apportion(forecasts[m], n, t)
                    if sum(x) != n:
                        raise ValueError('Budget')
                    cells = [(a, b, max(0, a - b), abs(a * den - v), int(a > b))
                             for a, b, v in zip(y, x, forecasts[m])]
                    for period in ('all', PERIODS[t // 28]):
                        key = path, feed, pct, period, m
                        summary[key].record(cells, pool, forced_low)
                        detail[key, s].record(cells, pool, forced_low)
                    if (path, feed, pct) == MAIN:
                        daily[s, m].append((y, x))
    seeds, groups, overall = [], [], []
    for key in product(('stable', 'shift'), ('final', 'lag7low'), (90, 100, 110),
                       ('all', *PERIODS), DEN):
        m, account = key[-1], summary[key]
        for s in SEEDS:
            v = detail[key, s]
            l, h = v.line()
            seeds.append((*key, s, l, h, v.unavoidable, l + h - v.unavoidable,
                          fmt(v.group('all')[3] / (DEN[m] * 4 * v.days))))
        for g, indices in GROUPS.items():
            n = len(indices) * account.days
            a, b, short, err, under = account.group(g)
            groups.append((*key, g, n, a, b, short, fmt(100 * short / a), under, fmt(err / (DEN[m] * n))))
        a, b, short, err, _ = account.group('all')
        extra = short - account.unavoidable
        overall.append((*key, 32, account.days // 32, a, b, short, account.unavoidable, extra,
                        fmt(extra / 32), fmt(err / (DEN[m] * 4 * account.days)), POINTS[m]))
    checks = [check, compare(PAST / 'seeds.csv', seeds), compare(PAST / 'group_scores.csv', groups),
              compare(PAST / 'totals.csv', overall)]
    return summary, detail, daily, checks


def winners(values):
    minimum = min(values.values())
    return '|'.join(m for m in DEN if values.get(m) == minimum)


def score(lines, w):
    return {m: w * l + h for m, (l, h) in lines.items()}


def envelope(lines):
    """Intersect the half-lines on which each rule is no more expensive than every rival."""
    for m, (l, h) in lines.items():
        lo, hi = F(1), None
        for x, y in lines.values():
            if x == l and h > y:
                hi = F(0)
            elif x > l:
                lo = max(lo, F(h - y, x - l))
            elif x < l:
                v = F(y - h, l - x)
                hi = v if hi is None else min(hi, v)
        if hi is None or hi >= lo:
            yield m, lo, hi


def sensitivity(summary, detail, out):
    segments, rank, paths, robust = [], [], [], []
    for key in product(('stable', 'shift'), ('final', 'lag7low'), (90, 100, 110), ('all', *PERIODS)):
        ref = summary[key + ('frozen',)]
        lines = {m: summary[key + (m,)].line() for m in DEN}
        byseed = [{m: detail[key + (m,), s].line() for m in DEN} for s in SEEDS]
        for m, lo, hi in envelope(lines):
            segments.append((*key, m, lo, hi, *lines[m], fmt(float(lo)), '' if hi is None else fmt(float(hi)),
                             winners(score(lines, lo)), '' if hi is None else winners(score(lines, hi))))
        endpoints = [score(lines, i) for i in (1, 2)]
        costs = {m: [v[m] - min(v.values()) for v in endpoints] for m in DEN}
        maxregret = {m: max(c) for m, c in costs.items()}
        for m in DEN:
            robust.append((*key, m, *costs[m], maxregret[m], int(m in winners(maxregret).split('|'))))
        equal_rates = F(ref.group('high')[0], ref.group('low')[0])
        for label, w in zip(('one', 'one_and_a_half', 'two', 'four', 'equal_rates'), (*WEIGHTS, equal_rates)):
            costs = score(lines, w)
            pick = winners(costs)
            limited = winners({m: costs[m] for m in DEN if POINTS[m] <= 1})
            floor = ref.unavoidable + (w - 1) * ref.low_floor
            samples = [score(x, w) for x in byseed]
            gaps = [v['neighbors3'] - v['weekday4'] for v in samples]
            omitted = [winners({m: costs[m] - v[m] for m in DEN}) for v in samples]
            for m in DEN:
                rank.append((*key, label, m, w, *lines[m], fmt(float(costs[m])), fmt(float(floor)),
                             fmt(float(costs[m] - floor)), fmt(float(costs[m] - min(costs.values()))),
                             POINTS[m], sum(v[m] == min(v.values()) for v in samples),
                             sum(m in s.split('|') for s in omitted)))
            paths.append((*key, label, w, pick, limited, sum(pick != r for r in omitted),
                          min(gaps), max(gaps), sum(gaps), sum(v < 0 for v in gaps), gaps.count(0),
                          sum(v > 0 for v in gaps)))
    root = 'path feed pct block '
    save(out, 'envelope', root + 'model lower_inclusive upper_inclusive low_short high_short '
         'lower_decimal upper_decimal best_at_lower best_at_upper', segments)
    save(out, 'regret', root + 'model regret_at_1 regret_at_2 worst_regret minimax', robust)
    save(out, 'ranking', root + 'score model low_weight low_short high_short loss lower_bound '
         'above_bound regret explanation_points paths_best omissions_best', rank)
    save(out, 'choices', root + 'score low_weight best best_simple omissions_changed delta_min '
         'delta_max delta_total wins ties losses', paths)


def choose_block(previous, w, reports):
    """Input includes only the preceding 28 days, using corresponding allocations as issued."""
    costs = {}
    for m in DEN:
        days = previous[m]
        if len(days) != 28 or reports not in ('mature', 'visible', 'leaked'):
            raise ValueError('One preceding block required')
        total = 0
        for i, (actual, issued) in enumerate(days):
            if i >= 21 and reports == 'mature':
                continue
            y = provisional(actual) if i >= 21 and reports == 'visible' else actual
            total += sum((w if j < 2 else 1) * max(a - b, 0) for j, (a, b) in enumerate(zip(y, issued)))
        costs[m] = total
    return min(costs, key=costs.get)


def forward(detail, daily, out):
    log, totals = [], []
    for w in (1, 2):
        accum = defaultdict(int)
        for s, block in product(SEEDS, (1, 2)):
            past = {m: daily[s, m][(block - 1)*28:block*28] for m in DEN}
            known = {name: choose_block(past, w, name) for name in ('mature', 'visible', 'leaked')}
            actual = score({m: detail[MAIN + (PERIODS[block], m), s].line() for m in DEN}, w)
            ref = min(actual.values())
            for name, m in {**known, **{m: m for m in DEN}}.items():
                log.append((w, s, PERIODS[block], name, m, actual[m], ref, actual[m] - ref,
                            int(m != known['leaked']), actual[m] - actual[known['leaked']]))
                for key in (PERIODS[block], 'both'):
                    accum[key, name, 'score'] += actual[m]
                    accum[key, name, 'best'] += ref
                    accum[key, name, 'changes'] += m != known['leaked']
                    accum[key, name, 'leak'] += actual[known['leaked']]
        for k, name in product((*PERIODS[1:], 'both'), ('mature', 'visible', 'leaked', *DEN)):
            a = accum[k, name, 'score']
            totals.append((w, k, name, 64 if k == 'both' else 32, a, a - accum[k, name, 'best'],
                           accum[k, name, 'changes'], a - accum[k, name, 'leak']))
    save(out, 'timing', 'weight seed block selector assigned loss next_best regret changed_vs_leaked '
         'loss_vs_leaked', log)
    save(out, 'next_block', 'weight block selector decisions loss regret changed_vs_leaked loss_vs_leaked', totals)


def build(out):
    freeze()
    summary, detail, daily, control = reconstruct()
    out.mkdir(exist_ok=True)
    save(out, 'controls', 'source rows fields', control)
    sensitivity(summary, detail, out)
    forward(detail, daily, out)


if __name__ == '__main__':
    build(HERE / 'results')
