"""Private D01 decision sensitivity. Standard library only. Read-only offline verification by default."""
import argparse
import csv
import io
from fractions import Fraction
from pathlib import Path

from acquire import CODES, FIELDS, PREFIXES, ROOT, SOURCE, require, verify_manifest

PROJECT = ROOT.parents[3] / 'projects' / 'PH-02'
COMMUNITY = ROOT.parents[2] / 'community'
RESULTS = ROOT / 'tables'
BUDGETS = (5, 10, 20)


def index(path):
    rows = {}
    with path.open(newline='') as src:
        for r in csv.DictReader(src):
            key = r.pop('GEO_ID')
            require(key not in rows and None not in r, f'Bad or duplicate geography {key}')
            rows[key] = r
    return rows


def reconcile():
    verify_manifest(ROOT / 'input.sha256')
    verify_manifest(ROOT / 'design.sha256')
    source = index(SOURCE)
    require(all(len(key) == 20 and key.startswith(PREFIXES) and key[9:].isdigit()
                for key in source), 'Unexpected geography')
    require(all(list(r) == FIELDS[1:] and all(v.isdigit() for v in r.values())
                for r in source.values()), 'Bad field or count')
    nw = {key for key in source if key.startswith(PREFIXES[:3])}
    require(len(nw) == 206 and len(source) == 459, 'Geography count')
    for path in (PROJECT / 'tracts.csv', COMMUNITY / 'tracts.csv', ROOT.parent / 'B28003.csv'):
        old = index(path)
        require(old.keys() == nw, f'Original tract list differs for {path.name}')
        for key, values in old.items():
            for field, value in values.items():
                if field.startswith('B28'):
                    require(source[key][field] == value, f'Drift {path.name} {key} {field}')
    return {k: {f: int(v) for f, v in r.items()} for k, r in source.items()}


def point(r):
    n, d, q, g, i, j, t, w, c, z = (r[f] for f in (
        'B28001_E001', 'B28001_E011', 'B28002_E003', 'B28002_E004', 'B28002_E012',
        'B28002_E013', 'B28003_E002', 'B28003_E003', 'B28003_E004', 'B28003_E005'))
    require(n == r['B28002_E001'] == r['B28003_E001'] == d + t == q + g + i + j,
            'Household mismatch')
    require(d == r['B28003_E006'] and t == w + c + z, 'Computer partition mismatch')
    h = n - g
    x = d + c - g
    require(w <= q and z <= i + j and x == h - w - z and min(x, c, g - c, w, z) >= 0,
            'Inconsistent cells')
    return n, d, h, x


def intersect(b, other):
    return max(b[0], other[0]), min(b[1], other[1])


def complement(n, b):
    return n - b[1], n - b[0]


def add(b, other):
    return b[0] + other[0], b[1] + other[1]


def bands(r, quarter_units, nested):
    n = r['B28001_E001']
    def interval(table, line):
        tag = f'B2800{table}_'
        value = r[f'{tag}E{line:03d}']
        radius = quarter_units * r[f'{tag}M{line:03d}'] // 4
        return max(0, value - radius), min(n, value + radius)
    d = interval(1, 11)
    h = complement(n, interval(2, 4))
    c = interval(3, 4)
    if not nested:
        return n, d, h, c, None
    d = intersect(intersect(d, interval(3, 6)), complement(n, interval(3, 2)))
    # Q all dial-up only, V all without subscription, W and Z respective computer subsets.
    sub = interval(2, 3), add(interval(2, 12), interval(2, 13)), interval(3, 3), interval(3, 5)
    return n, d, h, c, sub


def extrema(n, d, h, c, sub):
    """Sharp local limits of X under the specified integer bands. No covariance assumption."""
    lower, upper = n + 1, -1
    valid = (d, h, c) + (sub or ())
    if any(lo > hi for lo, hi in valid):
        raise ValueError('Infeasible interval')
    a0, a1 = max(0, n - d[1] - c[1]), min(n, h[1], n - d[0] - c[0])
    if sub is not None:
        q, v, w, z = sub
        a0, a1 = intersect((a0, a1), add(w, z))
    for a in range(a0, a1 + 1):
        dmin, dmax = intersect(d, (n - a - c[1], n - a - c[0]))
        if dmin > dmax:
            continue
        hl, hu = h
        if sub is not None:
            # Fix A = W+Z. Feasible W must fit Z bounds and Q,V upper bounds.
            wl = max(w[0], a - z[1], a - v[1])
            wu = min(w[1], a - z[0], q[1])
            if wl > wu:
                continue
            # The constrained minimum of max(W,Qlow)+max(A-W,Vlow)
            # occurs at Qlow clipped to the interval of admissible W.
            chosen_w = min(wu, max(wl, q[0]))
            hl = max(hl, max(chosen_w, q[0]) + max(a - chosen_w, v[0]))
            hu = min(hu, q[1] + v[1])
        xl, xu = max(0, hl - a), min(hu - a, dmax)
        if xl <= xu:
            lower, upper = min(lower, xl), max(upper, xu)
    require(lower <= upper, 'No feasible household counts')
    return lower, upper


def order(values):
    return sorted(values, key=lambda key: (-values[key], key))


def rankings(points):
    total, devices, gaps, _ = map(sum, zip(*points.values()))
    require(min(total, devices, gaps) > 0, 'Undefined reference rates')
    metrics = {
        'original': lambda n, d, h, x: min(Fraction(d * total, n * devices), Fraction(h * total, n * gaps)),
        'D_count': lambda n, d, h, x: d,
        'D_share': lambda n, d, h, x: Fraction(d, n),
        'H_count': lambda n, d, h, x: h,
        'H_share': lambda n, d, h, x: Fraction(h, n),
        'X_share': lambda n, d, h, x: Fraction(x, n),
        'X_count': lambda n, d, h, x: x,
    }
    return {label: order({k: metric(*p) for k, p in points.items()}) for label, metric in metrics.items()}


def worst(intervals, selected):
    chosen = set(selected)
    require(len(chosen) == len(selected) and chosen <= intervals.keys(), 'Invalid selection')
    values = {key: limits[0 if key in chosen else 1] for key, limits in intervals.items()}
    rival = tuple(order(values)[:len(chosen)])
    gap = sum(values[k] for k in rival) - sum(values[k] for k in chosen)
    return gap, rival, values


def minimax(intervals, points, budgets):
    """Scan every top-sum breakpoint and solve the additive selection at that threshold."""
    require(points.keys() == intervals.keys() and all(lo <= points[k] <= hi
            for k, (lo, hi) in intervals.items()), 'Inconsistent values')
    require(all(0 < b <= len(points) for b in budgets), 'Invalid budget')
    best = {}
    for t in sorted({v for bounds in intervals.values() for v in bounds}):
        base = sum(max(0, hi - t) for lo, hi in intervals.values())
        coef = {k: max(0, lo - t) - max(0, hi - t) - lo for k, (lo, hi) in intervals.items()}
        sorted_keys = sorted(coef, key=lambda k: (coef[k], -points[k], k))
        for b in budgets:
            chosen = tuple(sorted(sorted_keys[:b]))
            value = b * t + base + sum(coef[k] for k in chosen)
            rank = value, -sum(points[k] for k in chosen), chosen
            if b not in best or rank < best[b]:
                best[b] = rank
    for b, (loss, _, chosen) in best.items():
        require(loss == worst(intervals, chosen)[0], f'Threshold check {b}')
    return {b: values[2] for b, values in best.items()}


def compare_original(points, ranked):
    atlas = index(PROJECT / 'results' / 'atlas.csv')
    require(atlas.keys() == points.keys(), 'Original eligibility mismatch')
    for i, k in enumerate(ranked['original'], 1):
        r = atlas[k]
        require(int(r['point_joint_rank']) == i, 'Original rank mismatch')
        require(tuple(int(r[f]) for f in ('households', 'no_device', 'no_broadband')) == points[k][:3],
                f'Original input mismatch {k}')
    for rule, previous in [('original', 1460), ('X_share', 1544), ('X_count', 2280)]:
        require(sum(points[k][3] for k in ranked[rule][:10]) == previous, f'Prior total differs {rule}')


def csv_bytes(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    source = reconcile()
    out = {k: [] for k in ('frames', 'bounds', 'decisions', 'primary_witness')}
    for frame, codes in [('NW', CODES[:3]), ('Marion', CODES[3:])]:
        raw = {k: r for k, r in source.items() if k[9:14] in codes}
        all_points = {k: point(r) for k, r in raw.items()}
        pts = {k: p for k, p in all_points.items() if p[0] > 0}
        ranked = rankings(pts)
        if frame == 'NW':
            compare_original(pts, ranked)
        t, d, h, x = map(sum, zip(*pts.values()))
        out['frames'].append(dict(frame=frame, tracts=len(raw), zero_N=len(raw)-len(pts),
                                  eligible=len(pts), N=t, D=d, H=h, X=x))
        previous = {}
        for q in (0, 1, 2, 4):
            coarse = None
            for model, nested in [('basic', False), ('nested', True)]:
                scenario = dict(frame=frame, width=str(Fraction(q, 4)), model=model)
                limits = {k: extrema(*bands(raw[k], q, nested)) for k in pts}
                for k, (lo, hi) in limits.items():
                    n, dev, gap, xval = pts[k]
                    require(0 <= lo <= xval <= hi <= n, 'Point infeasible')
                    if not q:
                        require(lo == hi, 'Non-degenerate point band')
                    if nested:
                        require(coarse[k][0] <= lo and hi <= coarse[k][1], 'Nest violation')
                    if model in previous:
                        pl, pu = previous[model][k]
                        require(lo <= pl and pu <= hi, 'Width violation')
                    out['bounds'].append(dict(**scenario, GEO_ID=k, N=n, D=dev, H=gap, X=xval,
                                              X_min=lo, X_max=hi))
                if not nested:
                    coarse = limits
                previous[model] = limits
                for goal, cap in [('X', t), ('cap100', 100)]:
                    values = {k: min(cap, p[3]) for k, p in pts.items()}
                    ivals = {k: (min(cap, lo), min(cap, hi)) for k, (lo, hi) in limits.items()}
                    opt = minimax(ivals, values, BUDGETS)
                    for budget in BUDGETS:
                        fixed = {rule: tuple(keys[:budget]) for rule, keys in ranked.items()}
                        base = fixed['X_count']
                        fixed['minimax'] = opt[budget]
                        optimum = sum(values[k] for k in base)
                        mm = worst(ivals, opt[budget])[0]
                        for rule, chosen in fixed.items():
                            gap, rival, adverse = worst(ivals, chosen)
                            point_value = sum(values[k] for k in chosen)
                            loss = optimum - point_value
                            require(gap >= mm and gap >= loss >= 0, 'Optimization inconsistency')
                            if not q:
                                require(gap == loss, 'Degenerate scenario error')
                            desc = dict(**scenario, objective=goal, k=budget, rule=rule)
                            out['decisions'].append(dict(
                                **desc, point=point_value, point_loss=loss,
                                minimum=sum(ivals[k][0] for k in chosen),
                                maximum=sum(ivals[k][1] for k in chosen), max_regret=gap,
                                excess_regret=gap-mm, replacements_vs_X=budget-len(set(base)&set(chosen))))
                            if nested and q == 1 and goal == 'X' and budget == 10:
                                for key in sorted(set(chosen) | set(rival)):
                                    out['primary_witness'].append(dict(
                                        **desc, GEO_ID=key, selected=int(key in chosen),
                                        challenger=int(key in rival), X=values[key], low=ivals[key][0],
                                        high=ivals[key][1], adverse=adverse[key],
                                        net=(int(key in rival)-int(key in chosen))*adverse[key]))
    return {k + '.csv': csv_bytes(rows) for k, rows in out.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new', type=Path, help='Write to a new local result directory')
    args = parser.parse_args()
    data = analyze()
    if args.new:
        args.new.mkdir(mode=0o700, exist_ok=False)
    for name, content in data.items():
        if args.new:
            with (args.new / name).open('xb') as stream:
                stream.write(content)
        else:
            require((RESULTS / name).read_bytes() == content, 'Result differs ' + name)
        print('Created' if args.new else 'Reproduced', name, content.count(b'\n') - 1, 'rows')


if __name__ == '__main__':
    main()
