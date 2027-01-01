"""EX-05 | deterministic equal-inventory comparison. Empty data cells have no assigned value."""
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'energy'
PREV = HERE.parent / 'continuity_costs' / 'results'
CASES = tuple(product((0, 12), ('usual', 'delay', 'half-B')))
RULES = ('throughput', 'protect')
CONTROL = 'opening stress policy transfer_cap report_lag travel_lag'
MEASURES = ('peak_gap kit_hours final_A final_B idle_A idle_B moved cohort2_clear_hour '
            'sent_1 sent_2 sent_3')
TRACE = ('hour reported_A reported_B visible_A visible_B before_A before_B sent_A_to_B '
         'in_transit issued_A issued_B queue_A queue_B idle_A idle_B')


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def save(path, header, table):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        names = header.split()
        w.writerow(names)
        for r in table:
            if len(names) != len(r):
                raise ValueError((path, r))
            w.writerow(r)


def frozen():
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        h, p = line.split('  ')
        if sha256((HERE / p).read_bytes()).hexdigest() != h:
            raise ValueError(p)


class Hour(NamedTuple):
    orders: tuple
    total: tuple
    supply: tuple
    limits: tuple


def plus(a, b):
    return a[0] + b[0], a[1] + b[1]


def minus(a, b):
    return a[0] - b[0], a[1] - b[1]


def source(stress):
    rows = read(OLD / 'EX-05/inputs/shocks.csv')
    receipts = [int(r['delivery']) for r in rows]
    if stress == 'delay':
        receipts[2] += receipts[1]
        receipts[1] = 0
    total = (0, 0)
    a_preferred = True
    series = []
    for r, q in zip(rows, receipts):
        orders = (int(r['a']), int(r['b']))
        total = plus(total, orders)
        first = q // 2 + (q % 2 if a_preferred else 0)
        if q % 2:
            a_preferred = not a_preferred
        limits = (int(r['a_limit']), int(r['b_limit']) // (2 if stress == 'half-B' else 1))
        series.append(Hour(orders, total, (first, q - first), limits))
    return series


def original(series, opening, mode, reserve):
    """Reconstruct FIFO cohorts by cumulative issue ranks rather than tracked queues."""
    issued, stock = [0, 0], opening
    trace, cohorts = [], []
    for t, h in enumerate(series, 1):
        stock += sum(h.supply)
        current = [0, 0]
        # For each site, candidate units are in fixed priority order. Merge the lists.
        ranking = []
        for i in (0, 1):
            need = h.total[i] - issued[i]
            for j in range(min(h.limits[i], need)):
                reached = next(k for k in range(t) if series[k].total[i] > issued[i] + j)
                key = {'equal': j, 'gap': j - need, 'oldest': reached}[mode]
                ranking.append((key, i, j))
        available = max(0, stock - (reserve if t < 4 else 0))
        for _, site, _ in sorted(ranking)[:available]:
            current[site] += 1
        stock -= sum(current)
        issued = plus(issued, current)
        missed = age = 0
        for i in (0, 1):
            for k in range(t):
                count = max(0, min(series[k].orders[i], series[k].total[i] - issued[i]))
                cohorts.append((t, 'AB'[i], k + 1, count))
                if count:
                    age = max(age, t - k - 1)
                    if t == k + 2:
                        missed += count
        trace.append((t, *current, *minus(h.total, issued), stock, age, missed))
    summary = (max(max(r[3:5]) for r in trace), sum(sum(r[3:5]) for r in trace),
               *trace[-1][3:6], sum(r[-1] for r in trace), sum(series[2].total),
               trace[-1][-2], max(r[-2] for r in trace))
    return summary, trace, cohorts


def replay():
    summaries, log, totals, events, pending = [], [], [], [], []
    for mode, (opening, stress), reserve in product(('equal', 'gap', 'oldest'), CASES, (0, 4, 8)):
        m, records, cohorts = original(source(stress), opening, mode, reserve)
        key = opening, stress, mode, reserve
        totals.append((*key, *m))
        events.extend((*key, *r) for r in records)
        pending.extend((*key, *r) for r in cohorts)
        if mode != 'oldest' and reserve == 0:
            label = f'{mode} {opening} {stress}'
            summaries.append((label, *m[:5]))
            log.extend((label, *r[:6]) for r in records)
    passed = []
    for p, table in [(OLD / 'results/EX-05.csv', summaries), (OLD / 'results/EX-05-trace.csv', log),
                     (PREV / 'EX-05.csv', totals), (PREV / 'issues.csv', events),
                     (PREV / 'cohorts.csv', pending)]:
        existing = read(p)
        if len(existing) != len(table):
            raise ValueError(p)
        for line, (old, row) in enumerate(zip(existing, table), 2):
            if list(old.values()) != list(map(str, row)):
                raise ValueError((p, line, old, row))
        passed.append((str(p.relative_to(OLD.parent)), len(table), len(table[0])))
    return passed


def possible(balance, cap):
    return range(-min(cap, balance[1]), min(cap, balance[0]) + 1)


def allocate(balance, x, travel):
    """Transit debits source now, credits receiving site at the next opening."""
    immediate = (balance[0] - x, balance[1] + x)
    pending = (max(-x, 0), max(x, 0)) if travel else (0, 0)
    return minus(immediate, pending), pending


def serve(balance, need, limits):
    return min(balance[0], need[0], limits[0]), min(balance[1], need[1], limits[1])


def choose(balance, visible, limits, cap, policy):
    def score(x):
        hands, _ = allocate(balance, x, 0)
        remaining = minus(visible, serve(hands, visible, limits))
        return (max(remaining) if policy == 'protect' else 0, sum(remaining), abs(x), x)
    return min(possible(balance, cap), key=score)


def run_policy(series, opening, policy, cap, lag, travel):
    stock = opening // 2, opening // 2
    filled = transit = (0, 0)
    clear = '>4'
    trace = []
    for i, h in enumerate(series):
        balance = plus(plus(stock, transit), h.supply)
        if policy == 'local':
            reported = h.total
            visible = minus(h.total, filled)
            x = 0
        else:
            reported = series[i - lag].total if i >= lag else (0, 0)
            visible = tuple(max(0, v) for v in minus(reported, filled))
            x = choose(balance, visible, h.limits, cap, policy) if i < 3 else 0
        hands, transit = allocate(balance, x, travel)
        issues = serve(hands, minus(h.total, filled), h.limits)
        stock = minus(hands, issues)
        filled = plus(filled, issues)
        unmet = minus(h.total, filled)
        if i >= 1 and clear == '>4' and min(minus(filled, series[1].total)) >= 0:
            clear = i + 1
        trace.append((i + 1, *reported, *visible, *balance, x, sum(transit), *issues, *unmet, *stock))
    queues = slice(TRACE.split().index('queue_A'), TRACE.split().index('idle_A'))
    peak = max(max(r[queues]) for r in trace)
    kit_hours = sum(sum(r[queues]) for r in trace)
    path = tuple(r[7] for r in trace[:3])
    return (peak, kit_hours, *unmet, *stock, sum(map(abs, path)), clear, *path), trace


def frontier(series, opening, cap, travel):
    """Exhaustive planner with foresight. Horizon 4 only, movement allowed at 1, 2, 3."""
    def visit(i, balances, demand, peak, burden, moves, path):
        if i == 4:
            yield peak, burden, moves, path
            return
        h = series[i]
        balances = plus(balances, h.supply)
        demand = plus(demand, h.orders)
        for x in possible(balances, cap if i < 3 else 0):
            stock, pending = allocate(balances, x, travel)
            issues = serve(stock, demand, h.limits)
            after = minus(demand, issues)
            next_balance = plus(minus(stock, issues), pending)
            yield from visit(i + 1, next_balance, after, max(peak, *after), burden + sum(after),
                             moves + abs(x), path + (x,))

    plans = list(visit(0, (opening // 2,) * 2, (0, 0), 0, 0, 0, ()))
    by_peak = min(plans)
    by_sum = min(plans, key=lambda r: (r[1], r[0], *r[2:]))
    return len(plans), by_peak, by_sum


def public_arithmetic():
    # Wiley DOI 10.1002/nav.22117, section 4.3 Table 3. Rounded printed means only.
    ref = 1904
    for name, additional in [('limited', 1633), ('full', 714)]:
        numerator = (ref - additional) * 100
        yield (name, ref, additional, ref - additional, round(numerator / ref, 6),
               (2 * numerator + ref) // (2 * ref))


def build(out):
    frozen()
    history = replay()
    plans, trace, limits, changes = [], [], [], []
    for opening, stress in CASES:
        series = source(stress)
        key = opening, stress
        local, steps = run_policy(series, opening, 'local', 0, 0, 0)
        lk = *key, 'local', 0, '', ''
        plans.append((*lk, *local))
        trace.extend((*lk, *r) for r in steps)
        for cap, travel in product((4, 8), (0, 1)):
            count, by_peak, by_sum = frontier(series, opening, cap, travel)
            for label, optimum in [('peak', by_peak), ('hours', by_sum)]:
                limits.append((*key, cap, travel, label, count, *optimum[:3], *optimum[3][:3]))
            for policy in RULES:
                pair = []
                for lag in (0, 1):
                    settings = *key, policy, cap, lag, travel
                    m, steps = run_policy(series, opening, policy, cap, lag, travel)
                    plans.append((*settings, *m))
                    trace.extend((*settings, *r) for r in steps)
                    pair.append(m)
                a, b = pair
                changes.append((*key, policy, cap, travel, *local[:2], *a[:2], *b[:2],
                                b[0] - a[0], b[1] - a[1], b[0] - local[0], b[1] - local[1],
                                by_peak[0], by_sum[1]))
    out.mkdir(exist_ok=True)
    save(out / 'controls.csv', 'source rows fields', history)
    save(out / 'plans.csv', CONTROL + ' ' + MEASURES, plans)
    save(out / 'hours.csv', CONTROL + ' ' + TRACE, trace)
    save(out / 'bounds.csv', 'opening stress transfer_cap travel_lag target feasible_paths '
         'peak_gap kit_hours moved sent_1 sent_2 sent_3', limits)
    save(out / 'changes.csv', 'opening stress policy transfer_cap travel_lag local_peak local_hours '
         'fresh_peak fresh_hours stale_peak stale_hours stale_minus_fresh_peak stale_minus_fresh_hours '
         'stale_minus_local_peak stale_minus_local_hours best_peak best_hours', changes)
    save(out / 'printed.csv', 'sharing no_sharing_mean additional_mean difference '
         'reduction_pct nearest_whole_half_up', public_arithmetic())


if __name__ == '__main__':
    build(HERE / 'results')
