"""Post-v1 comparison. Same amendment rule, planned expiry boundary rather than fixed width."""
import csv
import hashlib
import sys
from itertools import combinations, product
from pathlib import Path
from replay import BASE, amend, check, compact, frozen, message, pooled, raw, rows


def layout(planned):
    check(planned in range(5), 'archive')
    cut = 16-4*planned
    windows = {k: {k} for k in range(cut)}
    if cut < 16:
        windows[cut] = set(range(cut, 16))
    return windows


def compare(values, planned, actual):
    windows = layout(planned)
    first = [message(k, values, p) for k, p in windows.items()]
    singletons = [r for r in first if len(windows[r['block']]) == 1]
    costs, holds, single, resolved_empty = [], 0, 0, 0
    for a, b in combinations(range(17), 2):
        excluded = set(range(a, b))
        archive = {i: values[i] for i in range(16-4*actual,16) if i not in excluded}
        good, replacements, pending, _ = amend(first, archive, windows, excluded)
        single += sum(len(windows[r['block']]-excluded)==1 for r in replacements)
        costs.append(compact(first)+compact([a,b])+(compact(replacements) if replacements else 0))
        if pending:
            holds += 1
        else:
            kept = [x for x in values[:a]+values[b:] if x is not None]
            check(pooled(good.values())[:2] == (len(kept),sum(kept)), 'split')
            resolved_empty += not kept
    return dict(planned_minutes=planned, actual_minutes=actual, requests=len(costs),
                resolved=len(costs)-holds, held=holds, empty=resolved_empty,
                single_slots=len(singletons), single_readings=sum(r['count'] for r in singletons),
                single_slot_repairs=single, initial_bytes=compact(first), worst_bytes=max(costs))


def generate(name):
    frozen()
    manifest = BASE/'extension.sha256'
    check(hashlib.sha256(manifest.read_bytes()).hexdigest() ==
          (BASE/'extended.txt').read_text().splitlines()[1].split()[0], 'extension')
    for line in manifest.read_text().splitlines():
        digest, filename = line.split('  ', 1)
        check(hashlib.sha256((BASE / filename).read_bytes()).hexdigest()==digest, filename)
    regular = {int(r['local_minutes']):r for r in rows('results/choices.csv')
               if r['scope']=='all' and r['min_width']=='1'}
    data = []
    for planned, actual in product(range(5), repeat=2):
        r = compare(raw(), planned, actual)
        opt = regular[actual]
        r.update(uniform_best_width=opt['choice'], uniform_worst_bytes=opt['worst_bytes'],
                 uniform_single_slots=16 if opt['choice']=='1' else 0)
        data.append(r)
    with name.open('x', newline='', encoding='utf8') as f:
        out = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(data)


if __name__ == '__main__':
    if len(sys.argv)!=2 or Path(sys.argv[1]).name != sys.argv[1] or not sys.argv[1].endswith('.csv'):
        sys.exit('Use a new local CSV filename.')
    generate(BASE / sys.argv[1])
