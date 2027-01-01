"""Reconcile frozen A05 controls and invert missed-cancellation margins."""
import csv
import hashlib
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HISTORY = ROOT / '../../../projects/HF-01'
EXT = ROOT / '../../finance'
FIN = ROOT / '../finance'
SHIFT = FIN / 'realization/results'
RANK = ('manual', 'subscribe', 'purchase')
OFFERS = RANK[1:]
V = F(20, 21)
YEARS = range(1, 6)
COPIES = 25
PAT = ('aligned', 'crossed')
BASE = 'block_minutes subscribe_pattern purchase_pattern capital annual'.split()
KEY = BASE + 'scope exposure timing'.split()


def require(condition, context):
    if not condition:
        raise ValueError(context)


def verify_inputs():
    for line in (ROOT / 'inputs.sha256').read_text().splitlines():
        expected, path = line.split(maxsplit=1)
        require(hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == expected, path)


def read(source):
    with source.open(newline='') as f:
        return list(csv.DictReader(f))


def write(path, fields, data):
    with path.open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(fields)
        out.writerows(data)


def money(value):
    cents = round(F(value) * 100)
    return ('-' if cents < 0 else '') + str(abs(cents)//100) + f'.{abs(cents)%100:02}'


def equal(row, **expected):
    for name, value in expected.items():
        ok = row[name] == value if isinstance(value, str) else F(row[name]) == value
        require(ok, (name, value, row))


def permitted(terms, cap, annual):
    return ['manual'] + [k for k, term in terms.items() if term['capital'] <= cap
                         and term['annual_fee'] + term['training'] <= annual]


def pick(values, allowed):
    return max(allowed, key=lambda j: (values[j], -RANK.index(j)))


def cost(term):
    return term['capital'] + term['training']*V + term['annual_fee']*sum(V**t for t in YEARS)


def pooled_checks(terms):
    grid = read(HISTORY / 'results/grid.csv')
    ext = read(EXT / 'results/HF-01.csv')
    board = read(FIN / 'results/board.csv')
    require((len(grid), len(ext), len(board)) == (252, 384, 384), 'prior grids')
    for original, rows in ((True, grid), (False, ext)):
        for i, r in enumerate(rows):
            if original:
                cap = int(r['capital_limit'])
                annual = int(r['annual_operating_limit'])
                conv = F(r['conversion_pct'])/100
            else:
                cap, annual, conv = int(r['capital']), int(r['annual']), F(r['conversion'])
            allowed = permitted(terms, cap, annual)
            rounded = {'manual': F(0)}
            for j in OFFERS:
                if original:
                    first, steady = F(r['adoption_y1']), F(r['adoption_y2_to_y5'])
                elif j == 'subscribe':
                    first, steady = F(1, 2), F(4, 5)
                else:
                    first = F(r['initial'])*(1-F(r['months'])/12)*(1-F(r['downtime']))
                    steady = F(r['steady'])*(1-F(r['downtime']))
                savings = sum(50*min(1000, 1800*conv*(first if t == 1 else steady))*V**t
                              for t in YEARS)
                rounded[j] = round(savings-cost(terms[j]), 2)
                if original:
                    equal(r, **{j+'_npv_usd': rounded[j], j+'_feasible': str(j in allowed)})
                else:
                    equal(r, **{j+'_usd': rounded[j], j+'_permitted': int(j in allowed)})
            winner = pick(rounded, allowed)
            if original:
                equal(r, preferred=winner, winner_npv_usd=rounded[winner])
            else:
                equal(r, choice=winner)
                best = max(rounded[j] for j in allowed if j != 'purchase')
                adv = rounded['purchase'] - best
                space = cap - terms['purchase']['capital']
                room = max(0, min(space, adv)) if 'purchase' in allowed else 0
                equal(board[i], case=i+1, choice=winner, capital_space_usd=space,
                      best_other_usd=best, purchase_advantage_usd=adv, upfront_room_usd=room)


def controls():
    verify_inputs()
    require((HISTORY/'inputs.json').read_bytes() == (EXT/'HF-01/inputs.json').read_bytes(), 'terms')
    data = json.loads((HISTORY/'inputs.json').read_text(), parse_float=F)
    require([data[k] for k in ('annual_coordination_tasks', 'minutes_released_per_task',
            'overtime_cost_per_hour', 'annual_overtime_hours', 'discount_rate')] ==
            [18000, 6, 50, 1000, F(1, 20)], 'fixed parameters')
    terms = data['options']
    pooled_checks(terms)
    cal = {}
    for r in read(SHIFT/'calendar.csv'):
        pct, p, i, role = int(r['adoption_pct']), r['pattern'], int(r['shift']), r['role']
        paid = 40 if role == ('A' if i % 2 else 'B') else 0
        n = 360 * pct // 100
        high = n*5//8
        part = high if bool(paid) == (p == 'aligned') else n-high
        k = (i+1)//2
        released = (k*part)//5 - ((k-1)*part)//5
        equal(r, released_units=released, paid_units=paid)
        key = (pct, p, i, role)
        require(key not in cal, key)
        cal[key] = (released, paid)
    require(set(cal) == set(product((30, 50, 80), PAT, range(1, 11), 'AB')), 'coverage')
    mins, hours, values = {}, {}, {}
    for r in read(SHIFT/'annual.csv'):
        if r['rule'] != 'exact':
            continue
        q, j, p = int(r['block_minutes']), r['offer'], r['pattern']
        pct = (50 if j == 'subscribe' else 30) if r['years'] == '1' else 80
        cells = {(i, role): cal[pct, p, i, role] for i in range(1, 11) for role in 'AB'}
        free = sum(F(COPIES*a, 10) for a, b in cells.values())
        matched = sum(F(COPIES*min(a, b), 10) for a, b in cells.values())
        credited = {i: (6*min(a, b)//q)*q for (i, role), (a, b) in cells.items() if b}
        amount = F(sum(credited.values())*COPIES, 60)
        pooled = min(free, 1000)
        equal(r, adoption_pct=pct, freed_h=free, pooled_cap_h=pooled,
              matching_loss_h=pooled-matched, block_loss_h=matched-amount, cancelled_h=amount,
              annual_share=round(amount/free, 10), avoided_usd=50*amount)
        for t in ([1] if r['years']=='1' else range(2, 6)):
            mins[q, j, p, t] = credited
            hours[q, j, p, t] = (free, amount)
    for r in read(SHIFT/'values.csv'):
        if r['rule'] != 'exact':
            continue
        q, j, p = int(r['block_minutes']), r['offer'], r['pattern']
        free, paid = [sum(hours[q, j, p, t][i]*V**t for t in YEARS) for i in (0, 1)]
        outlay = cost(terms[j])
        values[q, j, p] = 50*paid-outlay
        equal(r, discounted_released_h=round(free, 10), discounted_cancelled_h=round(paid, 10),
              effective_share=round(paid/free, 10), break_even_share=round(outlay/(50*free), 10),
              discounted_cost_usd=round(outlay, 2), npv_usd=round(values[q, j, p], 2))
    cases = {}
    for r in read(SHIFT/'choices.csv'):
        if r['rule'] != 'exact':
            continue
        q, ps, pp = int(r['block_minutes']), r['subscribe_pattern'], r['purchase_pattern']
        c, a = int(r['capital']), int(r['annual'])
        allowed = permitted(terms, c, a)
        val = {'manual': F(0), 'subscribe': values[q, 'subscribe', ps],
               'purchase': values[q, 'purchase', pp]}
        w = pick(val, allowed)
        equal(r, choice=w, choice_usd=round(val[w], 2),
              **{j+'_usd': round(val[j], 2) for j in OFFERS},
              **{j+'_permitted': int(j in allowed) for j in OFFERS})
        cases[q, ps, pp, c, a] = (val, allowed, w)
    require(set(cases) == set(product((6, 30, 60, 120), PAT, PAT, (70000, 90000), (30000, 35000))),
            'missing choice')
    benchmarks = read(FIN/'benchmarks/results/blocks.csv')
    for r in benchmarks:
        key = (int(r['block_minutes']), r['subscribe_pattern'], r['purchase_pattern'], 90000, 35000)
        val, _, w = cases[key]
        equal(r, zero_choice=w, subscribe_low=round(val['subscribe'], 2),
              purchase_low=round(val['purchase'], 2))
    require((len(mins), len(values), len(benchmarks)) == (80, 16, 16), 'control counts')
    return cases, mins


def first_flip(gap, steps, ties_win):
    """Find first rival win, or None. steps are (erosion, year, shift), each repeated 25x."""
    n, witness = 0, []
    for erosion, year, shift in sorted(steps, key=lambda x: (-x[0], x[1], x[2])):
        if erosion <= 0:
            break
        k = -(-gap // erosion) if ties_win else gap // erosion + 1
        used = min(COPIES, k)
        witness.append((year, shift, used))
        n += used
        if k <= COPIES:
            return n, witness, gap - erosion*(used-1), gap - erosion*used
        gap -= COPIES*erosion
    return None


def boundary(key, case, mins):
    q, ps, pp, c, a, scope, exposure, timing = key
    val, allowed, w = case
    end = 1 if scope == 'launch' else 5
    total = end*10*COPIES
    prefix = [*key, total, w, money(val[w])]
    stable = prefix + [total] + ['']*8
    if w == 'manual':
        return stable, []
    losses = {}
    for t in range(1, end+1):
        factor = V**t
        if timing == 'deferred' or (timing == 'cutoff' and t < 5):
            factor -= V**(t+1)
        for i in range(1, 11):
            loss = {'manual': F(0)}
            for j, p in zip(OFFERS, (ps, pp)):
                active = j == w or exposure == 'common'
                loss[j] = F(50*mins[q, j, p, t][i], 60)*factor if active else F(0)
            losses[t, i] = loss
    flips = []
    for k in allowed:
        if k == w:
            continue
        steps = [(d[w]-d[k], t, i) for (t, i), d in losses.items()]
        attempt = first_flip(val[w]-val[k], steps, RANK.index(k) < RANK.index(w))
        if attempt:
            count, witness, before, after = attempt
            flips.append((count, RANK.index(k), k, witness, before, after))
    if not flips:
        return stable, []
    count, _, k, witness, before, after = min(flips)
    updated = dict(val)
    trace = []
    for t, i, used in witness:
        for j in OFFERS:
            updated[j] -= used * losses[t, i][j]
        trace.append([*key, t, i, 'A' if i % 2 else 'B', used,
                      *(money(used*losses[t, i][j]) for j in OFFERS)])
    new = pick(updated, allowed)
    require(new != w and updated[w]-updated[k] == after, key)
    return (prefix + [count-1, count, k, money(val[w]-val[k]), money(before), money(after),
                      new, money(updated[w]), money(updated[new])], trace)


def run(out):
    cases, mins = controls()
    rows, traces = [], []
    for case_key, case in cases.items():
        for stress in product(('launch', 'full'), ('specific', 'common'),
                              ('locked', 'deferred', 'cutoff')):
            row, trace = boundary(case_key+stress, case, mins)
            rows.append(row)
            traces.extend(trace)
    require(len(rows) == 768, 'incomplete sweep')
    out.mkdir(parents=True, exist_ok=True)
    write(out/'limits.csv', KEY + ('paid_occurrences initial initial_usd guaranteed_through '
          'first_possible challenger initial_margin_usd previous_margin_usd final_margin_usd '
          'new_choice incumbent_after_usd new_choice_usd').split(), rows)
    write(out/'witnesses.csv', KEY + ('year shift role copies subscribe_loss_usd '
          'purchase_loss_usd').split(), traces)


if __name__ == '__main__':
    run(ROOT/'results')
