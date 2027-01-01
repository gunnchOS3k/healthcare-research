"""Fictional service models, Python 3.9+. Run from any directory."""
import argparse
import csv
import hashlib
import heapq
import itertools
import math
import random
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHIFTS = {'standard': (420, 900), 'staggered': (600, 1020)}
POLICIES = {'current': (2, 6), 'desk': (3, 6), 'bay': (2, 7)}


def table(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header.split())
        for row in rows:
            writer.writerow([f'{v:.6f}' if isinstance(v, float) else v for v in row])


def read(file):
    with (ROOT / file).open() as f:
        data = []
        for visit, *rest in list(csv.reader(f))[1:]:
            numbers = tuple(int(x) for x in rest)
            if not visit or min(numbers) < 0:
                raise ValueError('Missing ID or negative time')
            data.append((visit,) + numbers)
        if len({x[0] for x in data}) != len(data):
            raise ValueError('Repeated ID')
        return data


def demands(day, rate, shape, scale):
    rng = random.Random(8600000+day)
    requests = []
    t = 0
    for stop, hourly in [(120, 4), (360, 6), (480, 4)]:
        while True:
            t -= math.log1p(-rng.random())*60/(hourly*rate)
            if t >= stop:
                break
            service = 12+12*rng.random()
            u = rng.random()
            stay = 30+60*u if shape == 'uniform' else (40 if u < .8 else 140)
            requests.append((len(requests)+1, t, service, stay*scale))
        t = stop
    return requests


def queue(requests, desks, bays):
    if min(desks, bays) < 1:
        raise ValueError('Need both resources')
    front = [0]*desks
    back = [0]*bays
    transfer = []
    for vid, arrival, service, stay in requests:
        start = max(arrival, front[0])
        end = start+service
        heapq.heapreplace(front, end)
        transfer.append((end, vid, arrival, start, stay))
    events = []
    for end, vid, arrival, start, stay in sorted(transfer):
        enter = max(end, back[0])
        exit_time = enter+stay
        heapq.heapreplace(back, exit_time+10)
        events.append((vid, arrival, start, end, enter, exit_time, exit_time+10))
    assert sorted(x[0] for x in events) == list(range(1, len(requests)+1))
    return events


def outcomes(events):
    waits = [x[2]-x[1]+(x[4]-x[3]) for x in events]
    n = max(1, len(events))
    done = sum(x[5] <= 600 for x in events)
    active = sum(x[1] <= 600 < x[5] for x in events)
    assert done+active == len(events)
    return [sum(waits)/n, 100*sum(t > 60 for t in waits)/n, done, active,
            max([0]+[x[6]-600 for x in events])]


def interval(pairs):
    diff = st.mean(pairs)
    width = 1.96*st.stdev(pairs)/math.sqrt(len(pairs))
    return [diff, diff-width, diff+width]


def outpatient(out):
    summaries, daily, example = [], [], []
    for key in itertools.product((1, 1.25), ('uniform', 'mixture'), (1, .8, .5)):
        all_days = []
        for day in range(1, 901):
            requests = demands(day, *key)
            row = []
            for policy, resources in POLICIES.items():
                events = queue(requests, *resources)
                row.extend(outcomes(events))
                if day == 1:
                    example.extend([(*key, policy, *event) for event in events])
            all_days.append(row)
            daily.append((*key, day, len(requests), *row))
        means = [st.mean(r[i] for r in all_days) for i in [0, 5, 10]]
        comparisons = [interval([r[i+5]-r[i] for r in all_days]) for i in [5, 6]]
        summaries.append((*key, *means, *comparisons[0], *comparisons[1]))
    prefix = 'rate shape scale '
    fields = ' '.join(k+'_'+v for k in POLICIES for v in 'mean_min long_pct done active overrun_min'.split())
    table(out/'daily.csv', prefix+'day visits '+fields, daily)
    table(out/'day1.csv', prefix+'policy visit arrival intake finished enter exit ready', example)
    table(out/'results.csv', prefix+'current_min desk_min bay_min diff_min lo_min hi_min diff_pp lo_pp hi_pp', summaries)
    return summaries


def depart(clear, forms, transport, metres=300, f=0, t=0):
    if min(clear, forms, transport, f, t) < 0 or max(f, t) > 100 or metres not in (300, 900):
        raise ValueError('Invalid timeline')
    return clear+max(math.ceil(forms*(100-f)/100), math.ceil((transport+(metres-300)//50)*(100-t)/100))


def clean(events, roster, duration, closed=0):
    if roster not in SHIFTS or not 0 < duration <= 480:
        raise ValueError('No full shift can take this job')
    busy = [closed, closed]
    for departure, visit, room in sorted(events):
        slots = []
        for crew, offset in enumerate(SHIFTS[roster]):
            candidate = max(departure, busy[crew])
            day = max(0, (candidate-offset)//1440)
            start = max(candidate, 1440*day+offset)
            if start+duration > 1440*day+offset+480:
                day += 1
                start = 1440*day+offset
            slots.append((start, crew, day))
        start, crew, day = min(slots)
        ready = start+duration
        busy[crew] = ready
        yield visit, room, departure, crew, day, start, ready


def initial_tests(out, initial):
    starts = [(depart(clear, f, t), v, room) for v, room, clear, f, t in initial]
    effects, changes = [], []
    for a, b in itertools.product((0, 50, 100), repeat=2):
        moved = 0
        remaining = 0
        for v, room, c, f, t in initial:
            after = depart(c, f, t, f=a, t=b)
            before = depart(c, f, t)
            effects.append([a, b, v, c, c+f, c+t, before, after, before-after])
            moved += before-after
            remaining += after-c
        changes.append([a, b, moved, moved/60, remaining])
    hdr = 'forms_cut_pct transport_cut_pct '
    table(out/'HA-04/timeline.csv', hdr+'visit clear forms_done transport_done before after saved_min', effects)
    table(out/'HA-04/results.csv', hdr+'saved_min saved_hours remaining_min', changes)
    check = [(v, room, depart(c, f, t), depart(c, f, t, 900)) for v, room, c, f, t in initial]
    assert check == read('FS-02/releases.csv')
    rows, comparisons = [], []
    for key in itertools.product(SHIFTS, [300, 900], [45, 30, 60]):
        roster, metres, duration = key
        releases = starts if metres == 300 else [(d, v, r) for v, r, _, d in check]
        assigned = list(clean(releases, roster, duration))
        gaps = [r[6]-r[2] for r in assigned]
        rows.extend([(*key, *r, r[6]-r[2]) for r in assigned])
        comparisons.append((*key, sum(gaps)/len(gaps), max(gaps),
                            sum(r[6] <= 1080 for r in assigned), len(gaps)*duration))
    hdr = 'roster metres clean_min '
    table(out/'FS-02/rooms.csv', hdr+'visit room depart crew shift_day start ready gap', rows)
    table(out/'FS-02/results.csv', hdr+'avg_min max_min ready_by_1800 busy_min', comparisons)
    return changes, comparisons


def ward(initial, requests, roster, metres, reserve, closed=0):
    """Minute events. Replan future work after placements, preserving every past allocation."""
    if not initial or len({i[1] for i in initial}) != len(initial):
        raise ValueError('Missing room or duplicate room')
    n = len(initial)
    episodes = {v: (room, 0, 0, c, depart(c, f, t, metres)) for v, room, c, f, t in initial}
    pending = sorted((a, v, stay, f, t) for v, a, stay, f, t in requests)
    if len(set(episodes).union(x[1] for x in pending)) != n+len(pending):
        raise ValueError('Duplicate visit')
    rooms = {row[1] for row in initial}
    history = []
    clock = 0
    while True:
        jobs = list(clean([(r[-1], v, r[0]) for v, r in episodes.items()], roster, 45, closed))
        released = {x[0]: x[6] for x in jobs}
        vacant = sorted(rooms - {r[0] for v, r in episodes.items() if released[v] > clock})
        waiting = [r for r in pending if r[0] <= clock]
        if clock < 1140:
            vacant = vacant[:max(0, len(vacant)-reserve)]
        if clock == 1140:
            priority = [r for r in waiting if r[0] == 1140][:reserve]
            waiting = priority+[r for r in waiting if r not in priority]
        for room, row in zip(vacant, waiting):
            a, v, stay, f, t = row
            c = clock+stay
            episodes[v] = (room, a, clock, c, depart(c, f, t, metres))
            pending.remove(row)
        occupied = sum(x[-1] > clock for x in episodes.values())
        dirty = sum(row[2] <= clock < row[5] for row in jobs)
        cleaning = sum(row[5] <= clock < row[6] for row in jobs)
        available = n-occupied-dirty-cleaning
        assert available >= 0
        board = sum(x[0] <= clock for x in pending)
        history.append((clock, occupied, dirty, cleaning, available, board))
        future = [x for row in jobs for x in (row[2], row[5], row[6]) if x > clock]
        future += [r[0] for r in pending if r[0] > clock]
        future += [r[-1] for r in episodes.values() if r[-1] > clock]
        future += [t for t in (1140, 1440) if t > clock]
        if not future:
            assert not pending and available == n
            break
        clock = min(future)
    ledger = [(v, *episodes[v], *job[3:]) for job in jobs for v in [job[0]]]
    days = 1+max(r[7] for r in ledger)
    cost = [days*16, days*480, days*2, days*40, 5*len(episodes)]
    wait = [sum(r[3]-r[2] for r in ledger if r[0].startswith(k)) for k in ('E', 'L')]
    summary = [sum(r[2] <= 1440 < r[3] for r in ledger),
               sum(max(0, r[3]-max(1440, r[2])) for r in ledger),
               *wait, cost[1]+cost[3]+cost[4]]
    assert summary[0] == next(row[-1] for row in history if row[0] == 1440)
    return ledger, history, cost, summary


def coupled(out, initial, requests):
    result, bills, records, events = [], [], [], []
    for key in itertools.product(range(17), SHIFTS, (300, 900)):
        early, roster, metres = key
        policies = []
        for reserve in (0, 2):
            group = requests[:early]+requests[16:]
            ledger, census, costs, values = ward(initial, group, roster, metres, reserve)
            details = (*key, reserve)
            records.extend([(*details, *row) for row in ledger])
            events.extend([(*details, *row) for row in census])
            bills.append((*details, *costs, values[-1]))
            policies.append(values)
        result.append((*key, *(v for pair in zip(*policies) for v in pair)))
    hdr = 'early roster metres '
    table(out/'results.csv', hdr+'pool_board hold_board pool_night_min hold_night_min pool_early_min hold_early_min pool_late_min hold_late_min pool_usd hold_usd', result)
    hdr += 'reserve '
    table(out/'episodes.csv', hdr+'visit room arrival placed clear departure crew shift_day start ready', records)
    table(out/'census.csv', hdr+'minute occupied dirty cleaning vacant waiting', events)
    table(out/'accounts.csv', hdr+'staff_hr payroll_usd cart_shifts rental_usd supplies_usd total_usd', bills)
    return result


def plot(out, series, heading, unit):
    m = max(1, max(abs(v) for name, v in series))
    data = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 {90+29*len(series)}" font-family="sans-serif" fill="#103644"><title>{heading} ({unit})</title>',
            f'<text x="14" y="28" font-size="18">{heading}</text><text x="14" y="52">{unit}</text>']
    for i, (label, value) in enumerate(series):
        width = 186*abs(value)/m
        y = 78+i*29
        data.extend([f'<text x="14" y="{y}">{label}</text>', f'<rect x="{443-width if value<0 else 443}" y="{y-13}" width="{width}" height="13" fill="{"#ab4526" if value<0 else "#007568"}"/>',
                     f'<text x="637" y="{y}">{value:.2f}</text>'])
    (out/'plot.svg').write_text('\n'.join(data+['</svg>\n']))


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest() == (ROOT/'protocol.sha256').read_text().split()[0]
    initial = read('HA-04/discharges.csv')
    admissions = read('HA-03/requests.csv')
    changes, comparisons = initial_tests(out, initial)
    result = coupled(out/'HA-03', initial, admissions)
    day = outpatient(out/'HA-01')
    plot(out/'HA-01', [(f'{r[0]} / {r[1]} / {r[2]}', r[6]) for r in day], 'Bay minus desk · mean waiting minutes', 'Demand factor / shape / stay factor')
    plot(out/'HA-03', [(str(r[0]), r[4]-r[3]) for r in result if r[1:3] == ('standard', 300)], 'Additional midnight boarders with two reserved beds', 'Early requests · four late arrivals · standard shifts · 300 m')
    plot(out/'HA-04', [(f'{a}% / {b}%', h) for a, b, _, h, _ in changes], 'Bed-hours recovered', 'Cuts to paperwork / transport')
    plot(out/'FS-02', [(f'{a} / {b} / {c}', d) for a, b, c, d, *_ in comparisons], 'Mean minutes from departure to room readiness', 'Shifts / route in metres / service minutes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT)
    run(parser.parse_args().output)
