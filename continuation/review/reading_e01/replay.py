"""E01. Standalone, local, fictional single-stream amendment replay."""
import csv
import hashlib
import json
import sys
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

BASE = Path(__file__).resolve().parent
WIDTHS = (1, 2, 4, 8, 16)
BUDGETS = (0, 40, 60, 80, 100, 120, 160, 200, 250, 400, 800)


def check(value, name):
    if not value:
        raise ValueError(name)


def frozen():
    manifest = BASE / 'inputs.sha256'
    check(hashlib.sha256(manifest.read_bytes()).hexdigest() ==
          (BASE / 'frozen.txt').read_text().splitlines()[1].split()[0], 'manifest')
    for line in manifest.read_text().splitlines():
        digest, filename = line.split('  ', 1)
        check(hashlib.sha256((BASE / filename).read_bytes()).hexdigest() == digest, filename)


def rows(path):
    with (BASE / path).open(newline='', encoding='utf8') as source:
        return list(csv.DictReader(source))


def compact(obj):
    return len(json.dumps(obj, separators=(',', ':'), allow_nan=False).encode('utf8'))


def raw():
    by_time = {}
    for row in rows('../../permissions/HG-02/inputs/motion.csv'):
        t = int(row['minute']), int(row['tick'])
        check(row['logger'] == 'L1' and t not in by_time, 'stream')
        by_time[t] = int(row['gyro']) if row['gyro'] else None
    check(sorted(by_time) == list(product(range(1, 5), range(4))), 'grid')
    return tuple(by_time[k] for k in sorted(by_time))


def compare(path, actual):
    expected = rows(path)
    check(expected == [{k: str(v) for k, v in item.items()} for item in actual], path)
    return dict(file=path, checked_rows=len(expected), differences=0)


def legacy(values):
    """Earlier controls rebuilt from the grid. No imported study modules."""
    mins = list(range(1, 5))
    obs = {m: [v for v in values[4*m-4:4*m] if v is not None] for m in mins}
    n = sum(map(len, obs.values()))
    total = sum(map(sum, obs.values()))
    raw_rows = [dict(logger='L1', minute=i//4+1, tick=i%4, gyro=v)
                for i, v in enumerate(values)]
    peaks = [dict(minute=m, count=len(x), mean=sum(x)/len(x) if x else None,
                  peak=max(x, default=None)) for m, x in obs.items()]
    summary = [{k: r[k] for k in ('minute', 'count', 'mean')} for r in peaks]
    rounded = [dict(r, mean=None if not r['count'] else
                    int(D(str(r['mean'])).quantize(D('1'), rounding=ROUND_HALF_UP)))
               for r in summary]
    modes = {'raw': raw_rows, 'summary': summary, 'rounded': rounded,
             'mean': [dict(minute=r['minute'], mean=r['mean']) for r in peaks],
             'with peak': peaks}
    settings = []
    for mode, data in modes.items():
        view = peaks if mode == 'raw' else data
        for i, task in enumerate(('mean', 'coverage', 'peak'), start=1):
            keys = ('mean', 'count', 'peak')[:i]
            missing = len(set(keys) - set(view[0])) * len(mins)
            errors = sum(a[k] != b[k] for a, b in zip(view, peaks)
                         for k in keys if k in a)
            if i > 1:
                if 'count' in view[0]:
                    errors += sum((r['mean'] or 0)*r['count'] for r in view) != total
                else:
                    missing += 1
            settings.append(dict(setting=mode+' for '+task, fields_shared=len(data[0]),
                                 payload_bytes=compact(data), rows=len(data), unavailable=missing,
                                 incorrect=errors, exact=int(missing+errors == 0)))
    controls = [compare('../../permissions/results/HG-02.csv', settings),
                compare('../../labs/HG-02/comparison.csv', settings)]
    decisions, packets = [], []
    for mode, data in [('raw', raw_rows), ('summary', summary), ('peak', peaks)]:
        lengths = {m: compact([r for r in data if r['minute'] == m]) for m in mins}
        for budget, priority in product(BUDGETS, ('early', 'late', 'dense')):
            order = {'early': mins, 'late': mins[::-1],
                     'dense': sorted(mins, key=lambda m: -len(obs[m]))}[priority]
            remaining = budget
            sent = []
            key = dict(mode=mode, budget=budget, priority=priority)
            for m in order:
                if remaining >= lengths[m]:
                    remaining -= lengths[m]
                    sent.append(m)
                packets.append(dict(**key, minute=m, size=lengths[m], sent=int(m in sent),
                                    remaining=remaining))
            valid = [v for m in sent for v in obs[m]]
            np = len(sent) if mode != 'summary' else 0
            decisions.append(dict(**key, used=budget-remaining, packets=len(sent),
                                  explicit_empty=sum(not obs[m] for m in sent),
                                  unknown=4-len(sent), retained=len(valid), peak_fields=np,
                                  available_mean=sum(valid)/len(valid) if valid else '',
                                  complete=int(len(sent)==4), complete_peak=int(np==4)))
    controls += [compare('../retention/results/HG-02.csv', decisions),
                 compare('../retention/results/transfers.csv', packets)]
    sizes = dict(observed=n, total=total, single_raw=compact(raw_rows),
                 single_summary=compact(summary), minute_summary=sum(compact([r]) for r in summary))
    return controls, [sizes]


def rates():
    out = []
    f = D('.005')
    for row in rows('external.csv'):
        a, b, p = (D(row[k]) for k in ('P1_kB_per_s', 'P26_kB_per_s', 'printed_reduction_pct'))
        est = 100*(1-a/b)
        lo = 100*(1-(a+f)/(b-f))
        hi = 100*(1-(a-f)/(b+f))
        out.append(dict(**row, recalculated_pct=est.quantize(D('.01'), rounding=ROUND_HALF_UP),
                        lower_pct=f'{lo:.6f}', upper_pct=f'{hi:.6f}',
                        rounding_compatible=int(max(lo, p-f) <= min(hi, p+f))))
    return out


def message(k, source, positions):
    readings = [source[t] for t in sorted(positions) if source[t] is not None]
    return dict(block=k, count=len(readings), sum=sum(readings))


def pooled(records):
    n = sum(q['count'] for q in records)
    s = sum(q['sum'] for q in records)
    return n, s, str(Fraction(s, n)) if n else ''


def amend(initial, archive, windows, excluded):
    """Recipient must not use the full source or any excluded positions for repairs."""
    pending, repaired, valid, lost = [], [], {}, []
    for block in initial:
        k = block['block']
        retained = windows[k] - excluded
        if not retained:
            lost.append(k)
        elif retained == windows[k] or not block['count']:
            valid[k] = block
        elif retained.issubset(archive):
            valid[k] = message(k, archive, retained)
            repaired.append(valid[k])
        else:
            pending.append(k)
    return valid, repaired, pending, lost


def case(values, width, minutes, start, stop):
    check(len(values)==16 and width in WIDTHS and minutes in range(5)
          and 0 <= start < stop <= 16, 'case')
    windows = {t//width: set(range(t, t+width)) for t in range(0, 16, width)}
    initial = [message(k, values, p) for k, p in windows.items()]
    excluded = set(range(start, stop))
    archive = {t: values[t] for t in range(16-4*minutes, 16) if t not in excluded}
    good, fixed, pending, lost = amend(initial, archive, windows, excluded)
    approved = [v for i, v in enumerate(values) if i not in excluded and v is not None]
    n, s = len(approved), sum(approved)
    mean = str(Fraction(s, n)) if n else ''
    old_n, _, old_mean = pooled(initial)
    for k, r in good.items():
        check(r == message(k, values, windows[k]-excluded), 'block mismatch')
    if not pending:
        check(set(good) == {k for k, p in windows.items() if p-excluded}, 'coverage')
        check(pooled(good.values()) == (n, s, mean), 'numeric mismatch')
    update = compact(fixed) if fixed else 0
    return dict(width=width, local_minutes=minutes, start=start, stop=stop,
                aligned=int(start%4 == stop%4 == 0), local_kept=len(archive),
                allowed_slots=16-len(excluded), reference_count=n, reference_sum=s,
                reference_mean=mean, initial_rows=len(initial), removed=len(lost),
                replacements=len(fixed), unresolved=' '.join(map(str, pending)),
                visible_old_scope_valid=0, old_mean_matches=int(old_mean==mean),
                old_pair_matches=int((old_n,old_mean)==(n,mean)),
                refreshed='hold' if pending else ('exact' if n else 'empty'),
                released_count='' if pending else n, released_mean='' if pending else mean,
                initial_bytes=compact(initial), command_bytes=compact([start,stop]),
                repair_bytes=update, total_bytes=compact(initial)+compact([start,stop])+update)


def summarize(cases):
    groups, picks = [], []
    for length, scope in product(range(5), ('all', 'minute_boundaries')):
        feasible = []
        for width in WIDTHS:
            group = [r for r in cases if r['width']==width and r['local_minutes']==length
                     and (scope=='all' or r['aligned'])]
            holds = sum(r['refreshed']=='hold' for r in group)
            peak = max(r['total_bytes'] for r in group)
            if not holds:
                feasible.append((peak, -width))
            groups.append(dict(local_minutes=length, scope=scope, width=width,
                               requests=len(group), resolved=len(group)-holds, held=holds,
                               empty=sum(r['refreshed']=='empty' for r in group),
                               old_pair_matches=sum(r['old_pair_matches'] for r in group),
                               old_mean_matches=sum(r['old_mean_matches'] for r in group),
                               initial_bytes=group[0]['initial_bytes'], max_total_bytes=peak))
        for minimum in (1, 2):
            options = sorted(x for x in feasible if -x[1] >= minimum)
            picks.append(dict(local_minutes=length, scope=scope, min_width=minimum,
                              feasible_widths=' '.join(str(-x[1]) for x in options),
                              choice=-options[0][1] if options else 'none',
                              worst_bytes=options[0][0] if options else ''))
    return groups, picks


def generate(directory):
    frozen()
    values = raw()
    control, sizes = legacy(values)
    cases = [case(values, w, q, a, b) for w, q in product(WIDTHS, range(5))
             for a, b in combinations(range(17), 2)]
    counts, choices = summarize(cases)
    directory.mkdir(exist_ok=False)
    for name, table in [('controls', control), ('sizes', sizes), ('published', rates()),
                        ('intervals', cases), ('counts', counts), ('choices', choices)]:
        with (directory/(name+'.csv')).open('w', newline='', encoding='utf8') as f:
            out = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator='\n')
            out.writeheader()
            out.writerows(table)


if __name__ == '__main__':
    if len(sys.argv)!=2 or Path(sys.argv[1]).name != sys.argv[1] or sys.argv[1] in ('', '..'):
        sys.exit('Use a new subfolder name.')
    generate(BASE / sys.argv[1])
