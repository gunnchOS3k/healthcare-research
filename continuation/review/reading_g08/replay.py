"""G08 technical checks. Read fixed local rows, require a fresh output directory."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
LEGACY = HERE / '../../coordination/results'
DESK = HERE / '../care_coordination/results'
KEY = ('fallback', 'stagger', 'workers_per_desk', 'rule')
DELAYS = (0, 1, 5, 6, 15, 30)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def records(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def numbers(x):
    return int(x) if x else None


def compare(control, observed):
    require(dict(control) == {k: str(x) if x is not None else '' for k, x in observed.items()},
            ('control disagreement', control, observed))


def historical(tasks):
    """Verify 50 historical no-contention records and the two copies of their totals."""
    base = records(LEGACY / 'SP-03.csv')
    require(base == records(HERE / '../../labs/SP-03/comparison.csv') and len(base) == 5,
            'original baselines')
    trace = records(LEGACY / 'SP-03-trace.csv')
    require(len(trace) == 50, 'historical size')
    for index, previous in enumerate(base):
        setting = previous['setting']
        timer, extra = (None, 0) if index == 0 else map(int, setting.split()[1::2])
        gap_cases, counts = set(), defaultdict(int)
        for j, task in enumerate(tasks):
            delay = numbers(task['delay'])
            valid = task['reply'] == 'yes' and task['owner'] and '+' not in task['owner']
            events = [(delay, 0, task['owner'])] if valid else []
            request = None
            if timer is not None and (not valid or delay > timer):
                request = min(timer, delay) if not valid and delay is not None else timer
                counts['requested'] += 1
                if task['backup_owner']:
                    events.append((request + extra + int(task['backup_delay']), 1, task['backup_owner']))
            when, _, owner = min(events, default=(None, None, ''))
            status = 'open' if when is None else 'late' if when > int(task['due']) else 'on time'
            counts[status] += 1
            counts['double'] += len(events) == 2
            if status != 'on time':
                gap_cases.add(task['case'])
            compare(trace[index * len(tasks) + j], dict(setting=setting, task=task['task'],
                case=task['case'], leg=task['transition'], backup_min=request,
                owner=owner, accepted_min=when, state=status, dual_reply=int(len(events) == 2)))
        compare(previous, dict(setting=setting, deadline_gaps=counts['late'] + counts['open'],
            late=counts['late'], unresolved=counts['open'], cases_with_gap=len(gap_cases),
            backup_requests=counts['requested'], dual_reply=counts['double']))
    return base


def key(row):
    return tuple(row[k] for k in KEY)


def routes(tasks):
    out = defaultdict(list)
    for row in records(DESK / 'transition_map.csv'):
        out[key(row)].append(row)
    controls = records(DESK / 'handoff.csv')
    require(len(controls) == len(out) == 48 and {key(r) for r in controls} == set(out), 'desk keys')
    for old in controls:
        rows = out[key(old)]
        require(len(rows) == len(tasks) == 10, 'task count')
        for r, t in zip(rows, tasks):
            valid = t['reply'] == 'yes' and t['owner'] and '+' not in t['owner']
            start = int(r['stagger']) * (int(t['case'][1:]) - 1)
            require((r['task'], r['case'], r['leg'], r['item'], r['desk']) ==
                    (t['task'], t['case'], t['transition'], t['item'], t['backup_owner']), 'identity')
            require(int(r['sent']) == start and int(r['due']) == start + int(t['due']), 'timing')
            require(numbers(r['primary_at']) == (start + int(t['delay']) if valid else None), 'primary')
            events = [(int(r['primary_at']), 0, t['owner'])] if valid else []
            if r['reply']:
                require(int(r['reply']) == int(r['started']) + int(t['backup_delay'])
                        and int(r['started']) >= int(r['requested']), 'backup')
                events.append((int(r['reply']), 1, r['desk']))
            when, _, who = min(events, default=(None, None, ''))
            status = 'open' if when is None else 'late' if when > int(r['due']) else 'on time'
            require((numbers(r['accepted']), r['owner'], r['state'], int(r['needs_reconciliation'])) ==
                    (when, who, status, int(len(events) == 2)), 'first acceptance')
        gaps = [r for r in rows if r['state'] != 'on time']
        compare(old, dict(zip(KEY, key(old)), deadline_gaps=len(gaps),
            affected_cases=len({r['case'] for r in gaps}), late=sum(r['state']=='late' for r in gaps),
            open=sum(r['state']=='open' for r in gaps), requests=sum(bool(r['requested']) for r in rows),
            starts=sum(bool(r['started']) for r in rows),
            suppressed=sum(r['dispatch']=='primary before start' for r in rows),
            desk_minutes=sum(int(r['service_minutes']) for r in rows),
            duplicate_replies=sum(int(r['needs_reconciliation']) for r in rows)))
    return controls, out


def state(task, lag, omit=''):
    valid = sorted(int(task[k]) for k in ('primary_at', 'reply')
                   if k != omit and task[k] and int(task[k]) <= int(task['due']))
    if not valid:
        return 'no_timely_acceptance'
    if len(valid) > 1 and valid[-1] + lag > int(task['due']):
        return 'unresolved_duplicate'
    return 'accountable'


def accountability(controls, traces):
    changes, masks, summaries = [], [], []
    for old in controls:
        base = dict(zip(KEY, key(old)))
        tasks = traces[key(old)]
        for lag in DELAYS:
            states = [state(t, lag) for t in tasks]
            gaps = [r for r, s in zip(tasks, states) if s != 'accountable']
            missing = states.count('no_timely_acceptance')
            require(missing == int(old['deadline_gaps']), 'earlier gaps')
            summaries.append(dict(**base, release_minutes=lag, no_timely_acceptance=missing,
                unresolved_duplicate=states.count('unresolved_duplicate'), all_gaps=len(gaps),
                accountable=10-len(gaps), affected_cases=len({r['case'] for r in gaps}),
                desk_minutes=old['desk_minutes'], gap_ids='|'.join(r['task'] for r in gaps),
                pending_ids='|'.join(r['task'] for r,s in zip(tasks, states)
                                     if s == 'unresolved_duplicate')))
            if lag == 15:
                for erase, label in [('primary_at','primary'), ('reply','backup')]:
                    apparent = [state(t, lag, erase) for t in tasks]
                    loss = [r['task'] for r,s,a in zip(tasks,states,apparent)
                            if s == 'accountable' and a != 'accountable']
                    gain = [r['task'] for r,s,a in zip(tasks,states,apparent)
                            if s != 'accountable' and a == 'accountable']
                    masks.append(dict(**base, release_minutes=lag, hidden=label,
                        actual_gaps=len(gaps), apparent_gaps=10-apparent.count('accountable'),
                        false_losses=len(loss), false_gains=len(gain), loss_ids='|'.join(loss),
                        gain_ids='|'.join(gain)))
    index = {(key(s),s['release_minutes']):s for s in summaries}
    for s in summaries:
        k = key(s)
        if k[2] == '4':
            continue
        k2 = k[:2] + (str(int(k[2]) + 1), k[3])
        after = index[k2, s['release_minutes']]
        orig = after['no_timely_acceptance'] - s['no_timely_acceptance']
        new = after['all_gaps'] - s['all_gaps']
        changes.append(dict(fallback=k[0], stagger=k[1], rule=k[3], from_workers=k[2],
            to_workers=k2[2], release_minutes=s['release_minutes'], before=s['all_gaps'],
            after=after['all_gaps'], first_reply_change=orig, verified_change=new,
            reversal=int(orig * new < 0), desk_minutes_change=int(after['desk_minutes'])-int(s['desk_minutes'])))
    return dict(deadlines=summaries, adjacent=changes, incomplete=masks)


def printed():
    raw = records(HERE / 'printed.csv')
    values = {(r['group'],r['metric']):Decimal(r['n']) for r in raw}
    require(len(raw) == len(values) == 21, 'source extracts')
    def get(group, metric):
        n = values[group, metric]
        require(n >= 0 and n == int(n), 'invalid count')
        return int(n)

    def possibilities(arm):
        n, ack, act = [get(arm, field) for field in ('tests','ack','action')]
        for joint in range(max(0, ack + act - n), min(ack, act)+1):
            yield dict(group=arm, both=joint, ack_only=ack-joint, action_only=act-joint,
                       neither=n-ack-act+joint)
    rows = []
    for a,b in product(possibilities('intervention'),possibilities('usual')):
        if a['both'] + b['both'] < get('pooled','ack_same_day_action'):
            continue
        if a['action_only'] + b['action_only'] != get('pooled','action_without_ack'):
            continue
        pair = len(rows)//2 + 1
        rows.extend(dict(possibility=pair, **arm) for arm in (a,b))
    require(rows, 'joint data incompatible')
    action_total = sum(get(g,'heading_actions') for g in ('intervention','usual'))
    documented = sum(get(g,'action') for g in ('intervention','usual'))
    types = [dict(table_heading=get('pooled','heading_actions'), arm_sum=action_total,
                  text=get('pooled','narrative_actions'), documented_tests=documented,
                  implied_simple_mean=round(Decimal(action_total)/documented,2),
                  printed_mean=values['pooled','mean_actions'])]

    def pct(n,d):
        return round(Decimal(100*n)/d,2)
    rate = Fraction(get('standard','attended'), get('standard','selected'))
    bounds = []
    for group in ('standard','poc','portal'):
        attend = get(group,'attended')
        selected = get(group,'selected')
        r = dict(group=group, attended=attend, selected=selected, selected_pct=pct(attend, selected),
                 wider_pool='', others='', lower_pct='', upper_pct='', more_to_exceed='', required_pct='')
        if group != 'standard':
            total = get(group,'referrals')
            others = total-selected
            require(0 <= attend <= selected < total, 'denominator')
            count = next((x for x in range(others+1) if Fraction(attend+x,total) > rate), None)
            r.update(wider_pool=total, others=others, lower_pct=pct(attend,total),
                     upper_pct=pct(attend+others,total), more_to_exceed=count if count is not None else 'never',
                     required_pct=pct(count,others) if count is not None else '')
        bounds.append(r)
    return dict(joint=rows, type_check=types, attendance=bounds)


def run(destination):
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        require(sha256((HERE / name).read_bytes()).hexdigest() == digest, name)
    tasks = records(HERE / '../../coordination/SP-03/inputs/tasks.csv')
    historical(tasks)
    controls, traces = routes(tasks)
    tables = {**printed(), **accountability(controls, traces)}
    destination.mkdir()
    for name,rows in tables.items():
        with (destination / (name + '.csv')).open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
        print(name, len(rows))


if __name__ == '__main__':
    run(HERE / (sys.argv[1] if len(sys.argv) == 2 else 'fresh'))
