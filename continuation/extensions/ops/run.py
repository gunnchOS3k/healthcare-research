"""Private exploratory extensions. No external packages. Source studies imported read-only."""
from pathlib import Path
from itertools import product
import argparse
import csv
import importlib.util
import math
import random
import statistics as st
import hashlib

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[2]/'projects'


def load(key, name='run'):
    spec = importlib.util.spec_from_file_location(key+name, SOURCE/key/(name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ci(values):
    center = st.mean(values)
    margin = 1.96 * st.stdev(values)/math.sqrt(len(values))
    return center, center-margin, center+margin


def work(demand, staff, cycle, pause, cap):
    # Each role shares a worker-minute budget. Complete tasks in order.
    tasks, serial, deferred, used, overtime = [], 0, 0, 0, 0
    for h in range(12+cap):
        if h < 12:
            available = staff[h]*60-(pause if h == 5 else 0)
            for _ in range(demand[h]):
                tasks.append(cycle[serial % len(cycle)])
                serial += 1
        elif tasks:
            available = 60
            overtime += 1
        else:
            break
        while available and tasks:
            minutes = min(tasks[0], available)
            used += minutes
            tasks[0] -= minutes
            available -= minutes
            if tasks[0] == 0:
                tasks.pop(0)
        deferred += len(tasks)
    assert used+sum(tasks) == sum(cycle[i % len(cycle)] for i in range(sum(demand)))
    return deferred, overtime, len(tasks), sum(tasks)


def staffing():
    h = load('HW-02')
    days = h.read_days(h.ROOT/'arrivals.csv')
    plans = h.read_plans(h.ROOT/'rosters.csv')
    for name, pause, mode, cap in product(plans, [0, 30], ['fixed', 'cycle'], [0, 2]):
        costs, waits, left, mins = 0, 0, 0, 0
        for unit, day, role in product(h.DEPTS, range(1,15), h.RATES):
            arrivals = [days[unit, day, hour][role] for hour in h.HOURS]
            schedule = plans[name][role]
            cycle = [15] if mode == 'fixed' else [10,15,20]
            w, ot, n, m = work(arrivals, schedule, cycle, pause, cap)
            costs += h.RATES[role]*(sum(schedule)+1.5*ot)
            waits += w
            left += n
            mins += m
        yield f'{name}-{pause}-{mode}-{cap}', waits, costs, left, mins


def paths(p, share):
    for i in range(400):
        demand, a, b, copy = [random.Random(9100000+4*i+j) for j in range(4)]
        seq = []
        for _ in range(p['days']):
            x = a.random() < p['delay_probability']
            y = b.random() < p['delay_probability']
            identical = copy.random() < share
            seq.append((demand.randint(p['demand_low'], p['demand_high']), x, x if identical else y))
        yield seq


def stock():
    s = load('SC-01')
    inputs = s.load(s.HERE/'inputs.json')
    for share in [0, .5, 1]:
        seq = list(paths(inputs, share))
        for lot, price in product([20,40,60], [10,11]):
            p = dict(inputs, lot=lot, supplier_b_usd=price)
            a, b = [[s.simulate(p, path, 70, option, 'independent', 12000)
                     for path in seq] for option in ('single', 'split')]
            for row in a+b:
                assert row['committed_usd'] <= 12000
            effect = ci([j['shortage_days']-i['shortage_days'] for i, j in zip(a, b)])
            if share == 1 and price == 10:
                assert a == b
            yield (f'{lot}-{price}-{share}', *effect,
                   *(st.mean(row[field] for row in rows)
                     for field in ('shortage_days', 'committed_usd') for rows in (a,b)))


def overtime(events, config):
    last = {}
    for event in events:
        for role, ident, stop in [('intake', 'desk', 'intake_end'),
                                  ('reset', 'worker', 'ready'), ('bay', 'bay', 'ready')]:
            key = (role, event[ident])
            last[key] = max(last.get(key, 0), event[stop])
    end = config['planned_end_min']
    return sum(max(0, time-end)*1.5*config['roles'][role]['shift_usd']/end
               for (role, _), time in last.items())


def hospital():
    e, source = load('EX-01'), load('EX-01', 'generate')
    config, _ = e.load()
    for rate, plan, reset in product([1,1.25], e.PLANS, config['reset_minutes']):
        gaps, salaries, peaks, over, waits = [], [], 0, [], []
        counts = e.roster(config, plan)
        for d in range(100):
            visits = [dict(visit=i, arrival=t, intake=duration, observation=stay)
                      for i, (t, duration, stay) in enumerate(source.stream(9200000+d, rate), 1)]
            records = {}
            for model in ('split', 'linked'):
                rows = e.simulate(visits, counts, reset, model)
                report = e.reconcile(rows, counts, config, range(1,len(visits)+1), reset, model)
                assert report['visit_gap'] == report['cost_gap_usd'] == 0
                records[model] = report
            assert not report['short_day']
            peaks += records['split']['short_day']
            salaries.append(report['payroll_usd'])
            over.append(overtime(rows, config))
            waits.append(report['wait_min'])
            gaps.append(report['wait_min']-records['split']['wait_min'])
        yield (f'{rate}-{plan}-{reset}', *ci(gaps), st.mean(waits), peaks, st.mean(salaries),
               st.mean(over), sum(s+t > config['payroll_cap_usd'] for s,t in zip(salaries,over)))


def operating_rooms():
    o, gen = load('OR-01'), load('OR-01', 'generate')
    days = {}
    for d, _, a, b in gen.lists(9300000, 400):
        days.setdefault(d, []).append((a,b))
    for beds, carry in product([1,2], [0,1]):
        base = None
        for buffer in o.BUFFERS:
            rows = []
            for d in range(1,400,2):
                x, events = o.simulate(days[d], beds, buffer)
                missed = [case for case,event in zip(days[d],events) if event['status'] != 'done']
                y, _ = o.simulate(missed*carry+days[d+1], beds, buffer)
                scheduled = len(days[d])+len(days[d+1])
                unresolved = (1-carry)*x['cancelled']+y['cancelled']
                assert x['completed']+y['completed']+unresolved == scheduled
                rows.append(dict(scheduled=scheduled, unresolved=unresolved,
                                 cancelled=x['cancelled']+y['cancelled'],
                                 overtime=x['overtime']+y['overtime']))
            if not buffer:
                base = rows
            diff = o.paired(rows, base)
            n, u, m, t = [sum(r[k] for r in rows) for k in
                           ('scheduled','unresolved','cancelled','overtime')]
            yield f'{beds}-{carry}-{buffer}', n, u, m, t, (t+60*m)/n, diff['delta60'], diff['lower60'], diff['upper60']


def flexible(group, hours):
    left = [p['hours'] for p in group]
    for month in (1,2,3):
        available = hours
        for i in sorted(range(len(group)), key=lambda k: group[k]['latest']):
            if group[i]['ready'] <= month <= group[i]['latest']:
                used = min(available, left[i])
                left[i] -= used
                available -= used
    return not any(left)


def grant():
    g = load('RA-02')
    projects, _ = g.load()
    for category, committed, split in product(['base','access','informatics'], [0,16,32], [0,1]):
        portfolio = [dict(p, hours=p['hours']+12*p.get(category,0)) for p in projects]
        annual = []
        h = 84-committed
        for group in g.subsets(portfolio):
            r = g.price(group)
            if r['internal_usd'] > 130000:
                continue
            valid = flexible(group,h) if split else g.schedule(group,0,h) is not None
            if valid:
                annual.append(r)
        best = min(annual, key=g.rank)
        mask = sum(1 << (ord(k)-65) for k in best['plan'])
        yield (f'{category}-{committed}-{split}', len(annual), mask, best['priorities'],
               best['award_usd'], best['internal_usd'], best['hours'])


GRID = {
    'HW-02': (staffing, 'deferred_task_hours payroll_usd tasks_left minutes_left'),
    'SC-01': (stock, 'difference_days lower upper single_days split_days single_usd split_usd'),
    'EX-01': (hospital, 'gap_min lower upper linked_wait_min split_overload_days daily_pay_usd daily_ot_usd over_cap_days'),
    'OR-01': (operating_rooms, 'original_cases unresolved deferrals overtime_min score_min diff_min lower upper'),
    'RA-02': (grant, 'eligible plan_mask priorities award_usd internal_usd hours'),
}


def run(out):
    assert hashlib.sha256((ROOT/'design.md').read_bytes()).hexdigest() == (ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(parents=True, exist_ok=True)
    for key, (generate, cols) in GRID.items():
        data = list(generate())
        assert len({r[0] for r in data}) == len(data)
        with (out/(key+'.csv')).open('w', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(['setting']+cols.split())
            for row in data:
                writer.writerow([f'{v:.6f}' if isinstance(v,float) else v for v in row])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'results')
    run(parser.parse_args().output)
