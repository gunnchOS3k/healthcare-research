"""Offline finite decision exercise for HC-01. Positions, counts and artificial clocks only."""
import csv
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import comb
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'transport'
PREV = HERE.parent / 'service_recovery/results'
GROUP = tuple(frozenset(range(i, i + 4)) for i in (0, 4, 8))
SHAPES = ('Burst', 'Spread')
RULES = ('oldest', 'certified', 'provisional', 'fallback')
FAIL = {'none': (), 'first': (12,), 'last': (13,), 'both': (12, 13)}
TRIALS = ('none', 'first', 'last')
EMPTY = frozenset()


def read(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def verify():
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        h, f = line.split('  ')
        if sha256((HERE / f).read_bytes()).hexdigest() != h:
            raise ValueError('Changed input ' + f)
    groups = read(OLD / 'HC-01/inputs/report.csv')
    if groups != [dict(report='R' + str(i + 1), packets=' '.join(map(str, sorted(g))))
                  for i, g in enumerate(GROUP)]:
        raise ValueError('Frame does not match defined positions')


def save(path, columns, data):
    names = columns.split()
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(names)
        for row in data:
            if len(names) != len(row):
                raise ValueError((path, row))
            w.writerow(row)


def compare(path, data):
    rows = read(path)
    if len(data) != len(rows):
        raise ValueError(path)
    for line, (r, row) in enumerate(zip(rows, data), 2):
        if list(r.values()) != list(map(str, row)):
            raise ValueError((path, line, r, row))
    return str(path.relative_to(OLD.parent)), len(rows), len(rows[0])


def sets(shape, count=4):
    if shape == 'Census':
        return list(map(frozenset, combinations(range(12), count)))
    stride = {'Burst': 1, 'Spread': 2}[shape]
    return [frozenset((start + stride * k) % 12 for k in range(count)) for start in range(12)]


def complete(mask, need=4):
    return sum(len(g - mask) >= need for g in GROUP)


def show(s):
    return '|'.join(map(str, sorted(s)))


def due(p, grace):
    return p // 4 * 4 + 3 + grace


@lru_cache(None)
def choose(visible, hidden, tick, grace, rule, keep=12):
    """No true status or failure schedule is available here."""
    candidates = tuple(p for p in visible if p >= 12 - keep and due(p, grace) >= tick)
    if rule == 'oldest':
        return min(candidates, default=-1)
    if rule not in RULES:
        raise ValueError(rule)
    options = []
    for g in GROUP:
        if rule != 'provisional' and g & hidden:
            continue
        known = g & visible
        if not known or min(known) < 12 - keep:
            continue
        p = min(known)
        if len(known) <= 1 + min(13, due(p, grace)) - tick:
            options.append((len(known), due(p, grace), p))
    if options:
        return min(options)[2]
    return min(candidates, default=-1) if rule == 'fallback' else -1


class Result(NamedTuple):
    first: int
    last: int
    rescued: tuple
    tries: int
    failures: int
    unfinished: int
    delay: int

    @property
    def gain(self):
        return len(self.rescued)


def replay(mask, withheld, grace, rule, failure, keep=12):
    missing = mask
    rescued, sent = [], []
    delay = failed = 0
    for tick, pending in [(12, withheld), (13, EMPTY)]:
        p = choose(missing - pending, pending, tick, grace, rule, keep)
        sent.append(p)
        if p < 0:
            continue
        if tick in FAIL[failure]:
            failed += 1
            continue
        missing = missing - {p}
        if not (missing & GROUP[p // 4]):
            rescued.append('R' + str(p // 4 + 1))
            delay += tick - due(p, 0)
    unused = sent.count(-1)
    unfinished = sum(1 for p in sent if p >= 0 and GROUP[p // 4] & missing)
    return Result(*sent, tuple(sorted(rescued)), 2 - unused, failed, unfinished, delay)


def originals():
    baseline, curve, counts, details = [], [], [], []
    for k, need in product(range(7), (4, 3, 2)):
        # Hypergeometric per report, then linearity across the three reports.
        uniform = 3 * sum(comb(4, i) * comb(8, k - i) for i in range(min(k, 4 - need) + 1)) / comb(12, k)
        for style in SHAPES:
            success = []
            for i, mask in enumerate(sets(style, k)):
                n = complete(mask, need)
                baseline.append((f'{style} lost {k} start {i} need {need}', n, complete(mask), k, 12 - k))
                success.append(n)
            curve.append((k, need, style, min(success), max(success), sum(success) / 12, uniform))
    for key in product(range(7), SHAPES, (4, 8, 12), (8, 12), ('oldest', 'finish')):
        k, style, keep, grace, old = key
        a, b, attempts = [], [], []
        for i, mask in enumerate(sets(style, k)):
            rule = 'certified' if old == 'finish' else old
            r = replay(mask, EMPTY, grace, rule, 'none', keep)
            a.append(complete(mask))
            b.append(a[-1] + r.gain)
            attempts.append(r)
            details.append((*key, i, show(mask), a[-1], r.first, r.last, b[-1], show(r.rescued),
                            r.tries, r.unfinished, r.delay))
        counts.append((*key, 12, round(sum(a) / 12, 8), round(sum(b) / 12, 8), min(b), sum(b) - sum(a),
                       sum(r.tries for r in attempts), sum(r.unfinished for r in attempts),
                       sum(r.delay for r in attempts)))
    return [compare(OLD / 'results/HC-01.csv', baseline), compare(OLD / 'results/curves.csv', curve),
            compare(PREV / 'HC-01.csv', counts), compare(PREV / 'frames.csv', details)]


@lru_cache(None)
def achievable(mask, grace, failure, action):
    """Best count given a first action. At 13 only one outstanding singleton can finish."""
    landed = action >= 0 and 12 not in FAIL[failure]
    left = mask - {action} if landed else mask
    gain = complete(left) - complete(mask)
    if 13 not in FAIL[failure] and any(len(g & left) == 1 and max(g) + grace >= 13 for g in GROUP):
        gain += 1
    return gain


def report(rows):
    return (len(rows), sum(i for i, _ in rows), sum(r.gain for _, r in rows),
            min(i + r.gain for i, r in rows),
            round(sum(i + r.gain for i, r in rows) / len(rows), 6),
            sum(r.tries for _, r in rows), sum(2 - r.tries for _, r in rows),
            sum(r.failures for _, r in rows), sum(r.unfinished for _, r in rows),
            sum(r.delay for _, r in rows))


def paired(rows):
    control = [r.gain for _, r in rows['oldest']]
    finish = [r.gain for _, r in rows['certified']]
    diff = [b - a for a, b in zip(control, finish)]
    return (len(diff), sum(control), sum(finish),
            *(sum(r.gain for _, r in rows[s]) for s in RULES[2:]), sum(diff),
            sum(x > 0 for x in diff), diff.count(0), sum(x < 0 for x in diff))


def build(out):
    verify()
    controls = originals()
    summary, pairs, detail, strata, bounds, actions = [], [], [], [], [], []
    for design in product((*SHAPES, 'Census'), (12, 9), (0, 4)):
        shape, grace, width = design
        masks = sets(shape)
        blocks = sets('Burst') if width else [EMPTY]
        grouped = defaultdict(Counter)
        counts, hindsight = Counter(), Counter()
        achieved = Counter()
        for failure in TRIALS:
            key = (*design, failure)
            rows = defaultdict(list)
            stratum = defaultdict(lambda: defaultdict(list))
            for i, mask in enumerate(masks):
                initial = complete(mask)
                for j, block in enumerate(blocks):
                    h = len(mask & block)
                    visible = mask - block
                    info = block, visible
                    choices = [-1] + [p for p in sorted(visible) if due(p, grace) >= 12]
                    payoff = {p: achievable(mask, grace, failure, p) for p in choices}
                    grouped[info].update(payoff)
                    counts[info] += 1
                    hindsight[info] += max(payoff.values())
                    for rule in RULES:
                        r = replay(mask, block, grace, rule, failure)
                        achieved[rule] += r.gain
                        rows[rule].append((initial, r))
                        stratum[h][rule].append((initial, r))
                        if shape != 'Census':
                            detail.append((*key, i, j if width else -1, rule, show(mask), show(visible),
                                           h, r.first, r.last, initial, r.gain, show(r.rescued),
                                           r.tries, r.failures, r.unfinished, r.delay))
            pairs.append((*key, *paired(rows)))
            for rule in RULES:
                summary.append((*key, rule, *report(rows[rule])))
            for h, data in sorted(stratum.items()):
                strata.append((*key, h, *paired(data)))
        attainable = sum(max(v.values()) for v in grouped.values())
        upper = sum(hindsight.values())
        bounds.append((*design, sum(counts.values()), len(grouped), *(achieved[s] for s in RULES),
                       attainable, upper, upper - attainable))
        for info, totals in grouped.items():
            blocked, known = info
            choice = min(totals, key=lambda p: (-totals[p], p))
            actions.append((*design, show(blocked), show(known), counts[info], choice,
                            totals[choice], hindsight[info]))
    out.mkdir(exist_ok=True)
    save(out / 'controls.csv', 'source rows fields', controls)
    design_header = 'shape grace hidden_notices '
    key = design_header + 'failed_slot '
    pair_cols = ('frames oldest certified provisional fallback delta_certified wins ties losses')
    save(out / 'pairs.csv', key + pair_cols, pairs)
    save(out / 'by_hidden.csv', key + 'actual_hidden_losses ' + pair_cols, strata)
    save(out / 'metrics.csv', key + 'rule frames initial_total rescues worst_complete mean_complete '
         'attempts idle failed_attempts unresolved_attempts rescue_delay_ticks', summary)
    save(out / 'examples.csv', key + 'loss_start notice_start rule loss confirmed_at_12 hidden_losses '
         'tick12 tick13 original_complete rescues recovered attempts failed_attempts unresolved_attempts '
         'rescue_delay_ticks', detail)
    save(out / 'limits.csv', design_header + 'frames information_sets oldest certified provisional fallback '
         'same_information hindsight gap', bounds)
    save(out / 'choices.csv', design_header + 'withheld visible_losses frames action12 possible hindsight',
         actions)


if __name__ == '__main__':
    build(HERE / 'results')
