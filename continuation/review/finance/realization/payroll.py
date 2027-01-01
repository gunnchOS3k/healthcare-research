"""Fictional HF-01 payroll decomposition. Standard library only."""
import argparse
import csv
import hashlib
import itertools
import json
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
SOURCE = HERE / '../../../finance'
OFFERS = ('subscribe', 'purchase')
PATTERNS = ('aligned', 'crossed')
ADOPTION = {'subscribe': (50, 80), 'purchase': (30, 80)}
BUDGETS = list(itertools.product((70000, 90000), (30000, 35000)))
BLOCKS = (1, 5, 10, 20)
BASE_RATES = (0, 35, 55, 75)


def frozen_terms():
    for line in (HERE/'freeze.sha256').read_text().splitlines():
        expected, source = line.split('  ', 1)
        if hashlib.sha256((HERE/source).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Input changed: {source}')
    terms = json.loads((SOURCE/'HF-01/inputs.json').read_text(), parse_float=F)
    if (terms['annual_coordination_tasks'], terms['minutes_released_per_task'],
            terms['annual_overtime_hours']) != (25*10*72, 6, 25*10*4):
        raise ValueError('Incompatible schedule totals')
    return terms


class Cell(NamedTuple):
    shift: int
    role: str
    released: int
    paid: int


def cycle(percent, pattern):
    if percent not in (30, 50, 80) or pattern not in PATTERNS:
        raise ValueError('Unknown schedule')
    n = 360*percent//100
    high = 5*n//8
    rows = []
    for k in range(5):
        for offset, duty in enumerate('AB'):
            for role in 'AB':
                quota = high if (role == duty) == (pattern == 'aligned') else n-high
                released = ((k+1)*quota)//5 - (k*quota)//5
                rows.append(Cell(2*k+1+offset, role, released, 40 if role == duty else 0))
    if any(not 0 <= c.released <= 36 for c in rows):
        raise ArithmeticError('Infeasible task count')
    return rows


def max_cancel(cells, rule, q):
    """Maximum paid units under the selected pooling permission."""
    if rule not in ('exact', 'same_shift', 'same_role_pair') or type(q) is not int or q < 1:
        raise ValueError('Invalid matching rule or cancellation quantum')
    groups = {}
    for c in cells:
        if any(type(x) is not int or x < 0 for x in (c.released, c.paid)):
            raise ValueError('Invalid six-minute units')
        key = ((c.shift, c.role) if rule == 'exact' else
               c.shift if rule == 'same_shift' else ((c.shift-1)//2, c.role))
        r, p = groups.get(key, (0, 0))
        groups[key] = r + c.released, p + c.paid
    return sum(min(r, p)//q*q for r, p in groups.values())


def release(t, offer):
    potential = F(t['annual_coordination_tasks'] * t['minutes_released_per_task'], 60)
    return tuple(potential*pc/100 for pc in ADOPTION[offer])


class Ledger(NamedTuple):
    discounted_released_h: F
    discounted_cancelled_h: F
    effective_share: F
    break_even_share: F
    discounted_cost_usd: F
    npv_usd: F


def value(t, offer, hours):
    potential = release(t, offer)
    if len(hours) != 2 or any(h < 0 or h > min(r, t['annual_overtime_hours'])
                              for h, r in zip(hours, potential)):
        raise ValueError('Infeasible cancellation')
    price = t['overtime_cost_per_hour']
    c = t['options'][offer]
    discount = F(1)/(1+t['discount_rate'])
    later = sum(discount**y for y in range(2, 6))
    released = discount*potential[0] + later*potential[1]
    cancelled = discount*hours[0] + later*hours[1]
    cost = c['capital'] + discount*c['training'] + (discount+later)*c['annual_fee']
    return Ledger(released, cancelled, cancelled/released, cost/(price*released),
                  cost, price*cancelled-cost)


def choose(t, values, cap, annual):
    allowed = {'manual': F(0)}
    for offer in OFFERS:
        c = t['options'][offer]
        if c['capital'] <= cap and c['annual_fee'] + c['training'] <= annual:
            allowed[offer] = values[offer]
    best = max(allowed, key=allowed.get)
    return *(int(a in allowed) for a in OFFERS), best, allowed[best]


def controls(t):
    with (SOURCE/'results/HF-01.csv').open() as f:
        refs = [row for row in csv.DictReader(f) if
                tuple(F(row[x]) for x in ('initial','steady','months','downtime')) ==
                (F(3,10), F(4,5), 0, 0)]
    by_key = {(F(r['conversion'])*100, int(r['capital']), int(r['annual'])): r for r in refs}
    if len(by_key) != 16 or len(refs) != 16:
        raise ValueError('Incomplete or duplicate controls')
    out = []
    for pct, (cap, annual) in itertools.product(BASE_RATES, BUDGETS):
        r = by_key[pct, cap, annual]
        amounts = {}
        for a in OFFERS:
            hours = [min(h*pct/100, t['annual_overtime_hours']) for h in release(t, a)]
            amounts[a] = value(t, a, hours).npv_usd
            if abs(amounts[a]-F(r[a+'_usd'])) > F(1,200):
                raise ArithmeticError('Value control failed')
        s, p, winner, _ = choose(t, amounts, cap, annual)
        if (s,p,winner) != (int(r['subscribe_permitted']), int(r['purchase_permitted']), r['choice']):
            raise ArithmeticError('Authorization or winner control failed')
        out.append((pct, cap, annual, *[money(amounts[a]) for a in OFFERS], s, p, winner))
    return out


def money(amount):
    cents = round(amount*100)
    sign = '-' if cents < 0 else ''
    return f'{sign}{abs(cents)//100}.{abs(cents)%100:02}'


def decimal(x):
    return f'{float(x):.10f}'


def write(path, fields, rows):
    with path.open('x', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def experiment(out):
    t = frozen_terms()
    ref = controls(t)
    cycles = {(p, pattern): cycle(p, pattern)
              for p, pattern in itertools.product((30,50,80), PATTERNS)}
    witnesses = [(p, pattern, *r) for (p, pattern), cells in cycles.items() for r in cells]
    # One six-minute unit per cycle corresponds to 25/10 hours per year.
    unit = F(25,10)
    by_case, annuals, ledgers, board = {}, [], [], []
    scenarios = [('same_shift', 1), ('same_role_pair', 1)] + [('exact',q) for q in BLOCKS]
    for rule, q in scenarios:
        for a, pattern in itertools.product(OFFERS, PATTERNS):
            cancelled = []
            for stage, p, freed in zip(('1','2-5'), ADOPTION[a], release(t, a)):
                cells = cycles[p, pattern]
                limit = min(t['annual_overtime_hours'], freed)
                matched = unit * max_cancel(cells, rule, 1)
                hours = unit * max_cancel(cells, rule, q)
                if sum(c.released for c in cells)*unit != freed or not 0 <= hours <= matched <= limit:
                    raise ArithmeticError('Reconciliation failed')
                annuals.append((rule, q*6, a, pattern, stage, p, freed, limit, limit-matched,
                                matched-hours, hours, decimal(hours/freed), money(hours*t['overtime_cost_per_hour'])))
                cancelled.append(hours)
            ledger = value(t, a, cancelled)
            by_case[rule, q, a, pattern] = ledger.npv_usd
            ledgers.append((rule, q*6, a, pattern, *map(decimal, ledger[:4]),
                            money(ledger.discounted_cost_usd), money(ledger.npv_usd)))
        for s, p, (cap, annual) in itertools.product(PATTERNS, PATTERNS, BUDGETS):
            values = {a: by_case[rule, q, a, pat] for a, pat in zip(OFFERS, (s,p))}
            ok_s, ok_p, best, amount = choose(t, values, cap, annual)
            board.append((rule,q*6,s,p,cap,annual,*[money(values[a]) for a in OFFERS],
                          ok_s,ok_p,best,money(amount)))
    out.mkdir(parents=True, exist_ok=False)
    write(out/'controls.csv', 'conversion_pct capital annual subscribe_usd purchase_usd '
          'subscribe_permitted purchase_permitted choice', ref)
    write(out/'calendar.csv', 'adoption_pct pattern shift role released_units paid_units', witnesses)
    start = 'rule block_minutes offer pattern '
    write(out/'annual.csv', start+'years adoption_pct freed_h pooled_cap_h matching_loss_h '
          'block_loss_h cancelled_h annual_share avoided_usd', annuals)
    write(out/'values.csv', start+' '.join(Ledger._fields), ledgers)
    write(out/'choices.csv', 'rule block_minutes subscribe_pattern purchase_pattern capital annual '
          'subscribe_usd purchase_usd subscribe_permitted purchase_permitted choice choice_usd', board)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_directory', type=Path)
    experiment(parser.parse_args().new_directory)
