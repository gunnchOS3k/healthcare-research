"""Private, offline E05 evidence checks. No source programs imported."""
import argparse
import csv
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / 'backup_operations/results'
RAW = ROOT.parents[1] / 'continuity/HG-03/inputs'
KEY = ('unit', 'b_return', 'c_edit_min', 'verifiers', 'order', 'target_min')
OUTPUT = ('eligible', 'exceptions', 'unreviewed', 'changed', 'stale_eligible',
          'initial_end', 'checked_end', 'unresolved_after_review')


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def frozen():
    for line in (ROOT / 'inputs.sha256').read_text().splitlines():
        digest, name = line.split('  ', 1)
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Input changed: ' + name)


def render(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode('utf-8')


def displayed(value, digits):
    # Non-negative fractions rounded half up, including exact boundaries.
    scale = 10 ** digits
    scaled = int(value * scale + Fraction(1, 2))
    return f'{scaled // scale}.{scaled % scale:0{digits}d}'


def fractions():
    # Selected counts in the PubMed abstract, Results, denominator 204 reports.
    return [{'attribute': name, 'count': x, 'denominator': 204,
             'percent': displayed(Fraction(x * 100, 204), 1)}
            for name, x in [('unplanned', 196), ('billing_category', 17),
                            ('care_disruption', 155), ('department_scope', 156)]]


def calendars():
    origin = date(2018, 1, 1)
    n = (date(2022, 9, 1) - origin).days
    ordinary = sum((origin + timedelta(days=i)).weekday() < 5 for i in range(n))
    rows = []
    # If a rate rounds to k/1000 then 2k - 1 <= (2000 * count)/days < 2k + 1.
    for a in range(1, n):
        b = n - a
        for m in range(1, 204):
            if 283 * a <= 2000 * m < 285 * a and 127 * b <= 2000 * (204 - m) < 129 * b:
                ratio = Fraction(m * b, (204 - m) * a)
                rows.append(dict(first_days=a, second_days=b, first_reports=m, second_reports=204 - m,
                                 mon_fri=int(a == ordinary), rate_ratio=str(ratio),
                                 rounded=displayed(ratio, 2),
                                 ratio_of_printed_rates=displayed(Fraction(142, 64), 2)))
    return rows


def schedules():
    tickets = read(RAW / 'paper.csv')
    slots = sorted({t['slot'] for t in tickets})
    requests = {s: {(int(t['base']), t['request']) for t in tickets if t['slot'] == s} for s in slots}
    restored = read(RAW / 'restored.csv')
    controls = {tuple(r[k] for k in KEY): r for r in read(OLD / 'HG-03.csv')}
    seen = set()
    rows = []
    for unit, b, c, v, order in product(('East', 'West'), ('immediate', 'late'), (0, 6),
                                      (1, 2), ('alphabetic', 'eligible_first', 'exception_first')):
        revisions = {r['slot']: int(r[unit]) for r in restored}

        def revision(s, minute):
            if s == 'B' and b == 'late' and minute < 8:
                return None
            return revisions.get(s) if s != 'C' or c == 0 or minute < c else revisions[s] + 1

        def eligible(s, minute):
            return len(requests[s]) == 1 and next(iter(requests[s]))[0] == revision(s, minute)

        # Everyone receives the same original list. The notice delays work only.
        sequence = slots if order == 'alphabetic' else sorted(
            slots, key=lambda s: eligible(s, 0), reverse=order == 'eligible_first')
        for delay, target in ((0, 12), (0, 24), (4, 24), (8, 24)):
            finish = {s: delay + 4 * (i // v + 1) for i, s in enumerate(sequence)}
            seen_by_now = {s for s in slots if finish[s] <= target}
            changed = {s for s in seen_by_now if revision(s, finish[s]) != revision(s, target)}
            current = seen_by_now - changed
            ready = {s for s in slots if eligible(s, target)}
            stale = {s for s in changed - ready if eligible(s, finish[s])}
            initial = max(finish.values())
            end = max(initial, target) + 4 * ((len(changed) + v - 1) // v) if changed else initial
            unresolved = len(slots) - len(ready)
            values = (len(ready & current), len(current - ready), len(slots) - len(seen_by_now),
                      len(changed), len(stale), initial, end, unresolved)
            key = (unit, b, c, v, order, target)
            if not delay:
                k = tuple(map(str, key))
                if values != tuple(int(controls[k][f]) for f in OUTPUT):
                    raise ValueError(f'Original result changed {k}')
                seen.add(k)
            if target == 24:
                row = dict(zip(KEY, key))
                row.update(notice_min=delay, **dict(zip(OUTPUT, values)))
                row.update(current_by_24=int(end <= 24), paid_to_24=24*v,
                           work_to_24=4*len(seen_by_now),
                           additional_work_min=4*(len(slots) - len(current)),
                           first_review_slots=''.join(sequence))
                rows.append(row)
    if len(seen) != 96 or seen != set(controls):
        raise ValueError('Missing pilot control')
    return rows


def compare(rows):
    base = [r for r in rows if r['notice_min'] == 0]
    contrasts = []
    for v, delay in product((1, 2), (4, 8)):
        first = [r for r in base if r['verifiers'] == v]
        later = [r for r in rows if r['notice_min'] == delay and r['verifiers'] == v]
        pairs = list(zip(first, later))
        if len(pairs) != 24 or any(a[k] != b[k] for a,b in pairs for k in KEY):
            raise ValueError('Unmatched scenarios')
        contrasts.append(dict(verifiers=v, notice_min=delay, pairs=len(pairs),
            initial_timely=sum(a['current_by_24'] for a,b in pairs),
            delayed_timely=sum(b['current_by_24'] for a,b in pairs),
            gains=sum(a['current_by_24'] < b['current_by_24'] for a,b in pairs),
            losses=sum(a['current_by_24'] > b['current_by_24'] for a,b in pairs),
            changed_cleared=sum(a['changed'] > 0 == b['changed'] for a,b in pairs),
            stale_cleared=sum(a['stale_eligible'] > 0 == b['stale_eligible'] for a,b in pairs),
            exceptions_differ=sum(a['unresolved_after_review'] != b['unresolved_after_review'] for a,b in pairs),
            extra_work_start_now=sum(a['additional_work_min'] for a,b in pairs),
            extra_work_delayed=sum(b['additional_work_min'] for a,b in pairs)))
    return contrasts


def artifacts():
    frozen()
    rows = schedules()
    return {name+'.csv': render(table) for name, table in [
        ('counts', fractions()), ('calendar', calendars()),
        ('notices', rows), ('paired', compare(rows))]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--new', type=Path, help='Fresh output directory')
    args = parser.parse_args()
    result = artifacts()
    if args.new:
        args.new.mkdir(exist_ok=False)
        for name, data in result.items():
            (args.new / name).write_bytes(data)
    else:
        for name, data in result.items():
            if (ROOT / 'results' / name).read_bytes() != data:
                raise ValueError('Saved output differs: ' + name)
    print('Inputs verified. 96 original checks, 144 schedules and four audit files matched or generated.')
