"""Exploratory timetable arithmetic only. No network or real route recommendations."""
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HIST = ROOT.parents[1] / 'extensions' / 'people'
OPEN = 540
CLOSE = {'Tue': 840, 'Wed': 1020}
CHECKIN, BOARD = 10, 10
GRIDS = (1, 5, 15, 30)
CAPS = (60, 90, 120, 180, None)
DRIFTS = (0, 5, 15, 30)


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def read(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def timetable(rows):
    trips = {}
    for r in rows:
        require(list(r) == ['trip', 'mall_depart', 'stop_out', 'stop_back'] and
                all(x and x.isdigit() for x in r.values()), 'Timetable schema')
        key, depart, outward, back = map(int, r.values())
        require(key not in trips and 0 <= depart <= outward < back < 1440, 'Duplicate or invalid time')
        trips[key] = (depart, outward, back)
    require(list(trips) == [1, 2, 3, 4] and all(
            all(a < b for a, b in zip(trips[i], trips[i+1])) for i in (1, 2, 3)), 'Unexpected order')
    return trips


def reconcile():
    for row in (ROOT / 'design.sha256').read_text().splitlines():
        digest, path = row.split()
        require(sha256((ROOT / path).read_bytes()).hexdigest() == digest, 'Input differs ' + path)
    trips = timetable(read(HIST/'itinerary.csv'))
    areas = read(ROOT.parents[2]/'projects'/'PH-01'/'households.csv')
    expected = read(HIST/'results'/'areas.csv')
    require(len(areas) == len(expected) == 4, 'Missing areas')
    for a, b in zip(areas, expected):
        n,m,x,y = (int(a['B08201_'+k]) for k in ('E001','M001','E002','M002'))
        require(a['NAME'] == b['geography'] and (n,m,x,y) == tuple(int(b[k]) for k in
                ('households','moe','no_vehicle','moe_no_vehicle')) and
                round(x*100/n, 6) == float(b['no_vehicle_pct']), 'Area mismatch')
    ref = read(HIST/'results'/'PH-01.csv')
    require(len(ref) == 24 and ref == read(ROOT.parents[1]/'labs'/'PH-01'/'comparison.csv'),
            'Prior exercise mismatch')
    for saved, (day, walk, delay, duration) in zip(ref, product(CLOSE, (5,15,30), (0,30), (120,180))):
        label = f'{day} walk {walk} delay {delay} visit {duration}'
        cutoff = min(CLOSE[day], max(t[2] for t in trips.values()) - walk)
        matches = [int(max(OPEN, t[1]+delay+walk) + duration <= cutoff) for t in trips.values()]
        require(label == saved['setting'] and sum(matches) == int(saved['compatible_departures']) and
                saved['verified_routes'] == '0' and
                matches == [int(saved[f'trip{i}']) for i in trips], 'Historical mismatch ' + label)
    return trips


@dataclass(frozen=True)
class Rule:
    earliest_arrival: int
    latest_arrival: int
    shortest_visit: int
    longest_visit: int
    shortest_return: int
    longest_return: int


FULL = Rule(5, 60, 120, 180, 5, 30)
FAST = Rule(5, 5, 120, 120, 5, 5)


def bounds(out, back, close, drift, cap, rule=FULL):
    """Nominal start interval inclusive for a fixed pair. Negative width means impossible."""
    limits_low = dict(opening=OPEN + CHECKIN, arrival=out + rule.latest_arrival + CHECKIN)
    limits_high = dict(closing=close - drift - rule.longest_visit,
                       boarding=back - drift - rule.longest_visit - rule.longest_return - BOARD)
    if cap is not None:
        limits_low['post_wait'] = back - rule.shortest_visit - rule.shortest_return - BOARD - cap
        limits_high['pre_wait'] = out + rule.earliest_arrival + CHECKIN + cap - drift
    lower, upper = max(limits_low.values()), min(limits_high.values())
    return (lower, upper, '+'.join(k for k,x in limits_low.items() if x == lower),
            '+'.join(k for k,x in limits_high.items() if x == upper))


def need(out, back, start, drift, rule=FULL):
    return max(start + drift - out - rule.earliest_arrival - CHECKIN,
               back - start - rule.shortest_visit - rule.shortest_return - BOARD)


def windows(trips, close, drift, cap, rule=FULL, removed=0, connected=True):
    """Key is an ordered pair of timetable rows. Values are inclusive nominal start ranges."""
    if not connected:
        return {}
    return {(i,j): bounds(a[1], b[2], close, drift, cap, rule)
            for i, a in trips.items() for j, b in trips.items() if j != removed}


def options(wins, grid):
    require(grid > 0, 'Grid must be positive')
    return [(s,i,j) for (i,j),(lo,hi,*_) in wins.items()
            for s in range(((lo + grid - 1)//grid)*grid, hi+1, grid)]


def minimum(trips, close, drift, grid):
    choices = options(windows(trips, close, drift, None), grid)
    return min(((need(trips[i][1], trips[j][2], s, drift), s,i,j)
               for s,i,j in choices), default=('', '', '', ''))


def as_csv(rows):
    out = StringIO()
    w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def setting_rows(trips, model, drift, cap, grid, rule=FULL, removed=0, connected=True):
    sets = []
    base = dict(case=model, max_drift=drift, max_idle='none' if cap is None else cap,
                grid=grid, omitted_return=removed)
    for day, end in CLOSE.items():
        action = options(windows(trips, end, drift, cap, rule, removed, connected), grid)
        sets.append(set(action))
        starts = sorted({s for s,i,j in action})
        yield dict(**base, day=day, distinct_starts=len(starts), plans=len(action),
                   first=min(starts, default=''), last=max(starts, default=''), verified_routes=0)
    common_actions = sets[0] & sets[1]
    shared_starts = {s for s,i,j in sets[0]} & {s for s,i,j in sets[1]}
    yield dict(**base, day='both', distinct_starts=len(shared_starts), plans=len(common_actions),
               first=min(shared_starts, default=''), last=max(shared_starts, default=''), verified_routes=0)


def analyze():
    trips = reconcile()
    summary, endpoints, lowest = [], [], []
    for day, close in CLOSE.items():
        for drift in DRIFTS:
            for grid in GRIDS:
                wait, s, i, j = minimum(trips, close, drift, grid)
                lowest.append(dict(day=day, max_drift=drift, grid=grid, minimum_idle_cap=wait,
                                   nominal_start=s, outward=i, return_row=j))
            for cap in CAPS:
                for (i,j),(lo,hi,a,b) in windows(trips, close, drift, cap).items():
                    endpoints.append(dict(day=day, max_drift=drift, max_idle='none' if cap is None else cap,
                                          outward=i, return_row=j, required_earliest=lo, required_latest=hi,
                                          lower_gate=a, upper_gate=b, integer_starts=max(0, hi-lo+1)))
    for drift, cap, grid in product(DRIFTS, CAPS, GRIDS):
        summary.extend(setting_rows(trips, 'bounded', drift, cap, grid))
    for rule, label, connected in ((FAST,'optimistic', True), (FULL, 'unusable', False)):
        summary.extend(setting_rows(trips, label, 0, 90, 15, rule, connected=connected))
    for j in trips:
        summary.extend(setting_rows(trips, 'outage', 0, 90, 15, removed=j))
    return {'settings.csv': as_csv(summary), 'windows.csv': as_csv(endpoints),
            'minimum_wait.csv': as_csv(lowest)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new', type=Path, help='Create results in a new local directory')
    args = parser.parse_args()
    results = analyze()
    print('Reproduced four area rows and 24 prior timing settings including linked practice rows')
    if args.new:
        args.new.mkdir(mode=0o700, exist_ok=False)
    for name, data in results.items():
        if args.new:
            with (args.new/name).open('xb') as out:
                out.write(data)
        else:
            require(data == (ROOT/'tables'/name).read_bytes(), 'Stored result differs ' + name)
        print('Created' if args.new else 'Reproduced', name, data.count(b'\n')-1, 'rows')
