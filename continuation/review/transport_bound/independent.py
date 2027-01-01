"""Direct minute enumeration against retained action tables. No imports from timing.py."""
import csv
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAST = {'Tue': 14*60, 'Wed': 17*60}


def rows(p):
    with p.open(newline='') as source:
        return list(csv.DictReader(source))


def enumerate_plans(timetable, end, max_drift, quick=False):
    """Calculate the required cap at every start. Compress equal times only."""
    inbound = (0,) if quick else range(31)
    walking = (5,) if quick else range(5,31)
    duration = (120,) if quick else range(120,181)
    # Every allowed offset from nominal appointment to completion is represented.
    finishes = {slip + length for slip, length in product(range(max_drift+1), duration)}
    ready_offsets = {f + w + 10 for f, w in product(finishes, walking)}
    arrivals = {i: {t[0]+d+w for d, w in product(inbound, walking)} for i, t in timetable.items()}
    found = {}
    for s in range(9*60, end+1):
        if s-10 < 9*60 or any(s + f > end for f in finishes):
            continue
        first, last = {}, {}
        for i, possible in arrivals.items():
            if any(a+10 > s for a in possible):
                continue
            first[i] = max(s + slip - 10 - a for slip, a in product(range(max_drift+1), possible))
        for j, (_, back) in timetable.items():
            waits = {back-(s+offset) for offset in ready_offsets}
            if any(wait < 0 for wait in waits):
                continue
            last[j] = max(waits)
        for i,j in product(first, last):
            found[s,i,j] = max(first[i], last[j])
    return found


def verify():
    def require(ok, row):
        if not ok:
            raise ValueError(row)
    trips = {int(row['trip']): (int(row['stop_out']), int(row['stop_back']))
             for row in rows(HERE.parents[1]/'extensions'/'people'/'itinerary.csv')}
    bank = {(day,drift,fast): enumerate_plans(trips,end,drift,fast)
            for day, end in LAST.items() for drift, fast in [(0,True),(0,False),(5,False),(15,False),(30,False)]}
    windows = rows(HERE/'tables'/'windows.csv')
    for r in windows:
        points = bank[r['day'],int(r['max_drift']),False]
        cap = int(r['max_idle']) if r['max_idle'] != 'none' else 1440
        a, b = int(r['outward']), int(r['return_row'])
        actual = {s for (s,i,j),wait in points.items() if i == a and j == b and wait <= cap}
        predicted = set(range(int(r['required_earliest']), int(r['required_latest'])+1))
        require(actual == predicted and len(actual) == int(r['integer_starts']), r)
    minima = rows(HERE/'tables'/'minimum_wait.csv')
    for r in minima:
        points = bank[r['day'],int(r['max_drift']),False]
        best = min((wait,s,i,j) for (s,i,j),wait in points.items() if s%int(r['grid']) == 0)
        require(best == tuple(int(r[k]) for k in ('minimum_idle_cap','nominal_start','outward','return_row')),r)
    settings = rows(HERE/'tables'/'settings.csv')
    for r in settings:
        cap = int(r['max_idle']) if r['max_idle'] != 'none' else 1440
        by_day = {}
        for day in LAST:
            points = bank[day,int(r['max_drift']),r['case']=='optimistic']
            by_day[day] = {(s,i,j) for (s,i,j),wait in points.items()
                           if s%int(r['grid'])==0 and wait <= cap and j != int(r['omitted_return'])
                           and r['case'] != 'unusable'}
        label = r['day']
        actions = by_day['Tue'] & by_day['Wed'] if label == 'both' else by_day[label]
        chosen = {s for s,_,_ in actions}
        require(len(chosen)==int(r['distinct_starts']) and len(actions)==int(r['plans']),r)
        require(r['verified_routes']=='0' and str(min(chosen,default=''))==r['first']
                and str(max(chosen,default=''))==r['last'],r)
    return len(windows), len(minima), len(settings)


if __name__ == '__main__':
    print('Verified minute sets, minimum wait thresholds and scenario summaries', *verify())
