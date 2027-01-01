"""Two independent synthetic tests. Inputs and decisions use exact rational values."""
import argparse
import csv
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / 'realization' / 'results'
INPUT = HERE.parents[2] / 'finance'


def verify():
    for line in (HERE / 'freeze.sha256').read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Source changed: ' + name)


def read(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def save(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def usd(n):
    c = round(n * 100)
    return ('-' if c < 0 else '') + f'{abs(c)//100}.{abs(c)%100:02}'


def policy(s, p):
    values = {'manual': F(0), 'subscribe': s, 'purchase': p}
    return max(values, key=values.get)


def reduction(released, q, slack):
    if q not in (1, 5, 10, 20) or slack not in range(q) or released not in range(37):
        raise ValueError('Invalid paid block, slack or number of eligible tasks')
    remaining = max(0, 40 - slack - released)
    return 40 - q * ((remaining + q - 1) // q)


def compare():
    terms = json.loads((INPUT / 'HF-01/inputs.json').read_text(), parse_float=F)
    factor = 1 + terms['discount_rate']
    costs = []
    capital, annual = 90000, 35000
    for name in ('subscribe', 'purchase'):
        t = terms['options'][name]
        if t['capital'] > capital or t['annual_fee'] + t['training'] > annual:
            raise ValueError('Benchmark requires both contracts to qualify')
        costs.append(t['capital'] + t['training'] / factor +
                     sum(t['annual_fee'] / factor**y for y in range(1, 6)))
    per_unit = F(terms['overtime_cost_per_hour'], 10)
    data = {(int(r['adoption_pct']), r['pattern'], int(r['shift'])): int(r['released_units'])
            for r in read(PREV / 'calendar.csv') if r['paid_units'] == '40'}
    if len(data) != 60:
        raise ValueError('Incomplete paid cell set')
    checks = [r for r in read(PREV / 'choices.csv') if r['rule'] == 'exact'
              and int(r['capital']) == capital and int(r['annual']) == annual]
    scenarios, witnesses = [], []
    for row in checks:
        minutes = int(row['block_minutes'])
        q = minutes // 6
        sp, pp = row['subscribe_pattern'], row['purchase_pattern']
        keys = dict(block_minutes=minutes, subscribe_pattern=sp, purchase_pattern=pp)
        low_s = high_s = -costs[0]
        low_p = high_p = -costs[1]
        joint = {'min': [-costs[0], -costs[1]], 'max': [-costs[0], -costs[1]]}
        for first, last, sa, pa in [(1, 1, 50, 30), (2, 5, 80, 80)]:
            multiplier = per_unit * 25 * sum(1 / factor**y for y in range(first, last+1))
            for shift in range(1, 11):
                rs, rp = data[sa, sp, shift], data[pa, pp, shift]
                points = [(reduction(rs, q, g), reduction(rp, q, g), g) for g in range(q)]
                low_s += points[0][0] * multiplier
                low_p += points[0][1] * multiplier
                high_s += points[-1][0] * multiplier
                high_p += points[-1][1] * multiplier
                for endpoint, fn in [('min', min), ('max', max)]:
                    s, p, gap = fn(points, key=lambda v: v[1]-v[0])
                    joint[endpoint][0] += s * multiplier
                    joint[endpoint][1] += p * multiplier
                    witnesses.append(dict(**keys, endpoint=endpoint, year_start=first,
                                          year_end=last, shift=shift,
                                          role='A' if shift % 2 else 'B', repeats_per_year=25,
                                          worked_minutes=6*(40-gap), paid_minutes=240,
                                          subscribe_released=6*rs, purchase_released=6*rp,
                                          subscribe_paid_after=6*(40-s), purchase_paid_after=6*(40-p)))
        if (usd(low_s), usd(low_p), policy(low_s, low_p)) != (
                row['subscribe_usd'], row['purchase_usd'], row['choice']):
            raise ValueError('Zero-gap control failed')
        s1, p1 = joint['min']
        s2, p2 = joint['max']
        dlo, dhi = p1 - s1, p2 - s2
        winner = 'depends'
        if high_s <= 0 and high_p <= 0:
            winner = 'manual'
        elif low_s > 0 and dhi <= 0:
            winner = 'subscribe'
        elif low_p > 0 and dlo > 0:
            winner = 'purchase'
        scenarios.append(dict(**keys, zero_choice=policy(low_s,low_p), max_gap_choice=policy(high_s,high_p),
                              subscribe_low=usd(low_s), subscribe_high=usd(high_s),
                              purchase_low=usd(low_p), purchase_high=usd(high_p),
                              paired_low=usd(dlo), paired_high=usd(dhi),
                              unpaired_low=usd(low_p-high_s), unpaired_high=usd(high_p-low_s),
                              min_witness_choice=policy(s1,p1), max_witness_choice=policy(s2,p2),
                              universal_choice=winner))
    return scenarios, witnesses


def interrupted():
    t = json.loads((INPUT / 'HF-02/terms.json').read_text(), parse_float=F)
    factor = 1 + t['rate']
    eligible = (t['startup_usd'] <= t['capital_limit_usd'] and
                t['annual_fee_usd'] + t['training_usd'] <= t['operating_limit_usd'])
    scenarios = []
    for r in read(INPUT / 'results/HF-02.csv'):
        a, m, d, c, h = (F(r[k]) for k in ('uptake', 'months', 'downtime', 'conversion', 'overtime_h'))
        positions = (1, 2, 3) if m else (0,)
        for pos in positions:
            bal = -t['startup_usd']
            balances = []
            released = avoided = F(0)
            for y in range(1, t['years'] + 1):
                available = 1 - m/12 if y == pos else 1
                hours = t['yearly_released_hours'] * a * (1-d) * available
                saving = min(h, hours*c)
                released += hours
                avoided += saving
                flow = t['wage_usd']*saving - t['annual_fee_usd'] - (t['training_usd'] if y == 1 else 0)
                bal += flow / factor**y
                balances.append(bal)
            first = next((i+1 for i,b in enumerate(balances) if b>=0), 'none')
            lasting = next((i+1 for i in range(len(balances)) if min(balances[i:])>=0), 'none')
            decision = 'invest' if eligible and bal > 0 else 'retain'
            if released != F(r['released_h']) or avoided != F(r['avoided_h']):
                raise ValueError('Hours changed across interruption positions')
            if pos in (0,1) and (F(usd(bal)) != F(r['npv_usd']) or str(first) != r['payback_year']
                                or decision != r['decision'] or int(eligible) != int(r['permitted'])):
                raise ValueError('HF-02 control failed')
            scenarios.append(dict(**{k:r[k] for k in ('uptake','months','downtime','conversion','overtime_h')},
                                  loss_year=pos, released_h=r['released_h'], avoided_h=r['avoided_h'],
                                  balance_y1=usd(balances[0]), balance_y2=usd(balances[1]),
                                  npv_usd=usd(bal), first=first, sustained=lasting,
                                  transient=int(first!=lasting), decision=decision,
                                  changed=int(decision!=r['decision'])))
    return scenarios


def build(folder):
    verify()
    paired, witness = compare()
    paths = interrupted()
    folder.mkdir(exist_ok=True)
    for name, rows in [('blocks',paired), ('witness',witness), ('timing',paths)]:
        save(folder/(name+'.csv'),rows)
    print('HF-01',len(paired),'controls,',len(witness),'endpoint cells')
    print('HF-02',sum(r['loss_year'] in (0,1) for r in paths),'controls,',len(paths),
          'paths,',sum(r['transient'] for r in paths),'transient,',sum(r['changed'] for r in paths),'changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--new',type=Path)
    args = parser.parse_args()
    if args.new and args.new.exists():
        parser.error('--new requires a fresh directory')
    build(args.new or HERE/'results')
