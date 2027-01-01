"""A02 technical replay and delay accounting on frozen fictional days. Standard library."""
from collections import defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
from statistics import fmean
import csv
import hashlib
import heapq
import math
import random

ROOT = Path(__file__).resolve().parent
PREV = ROOT.parent / "reading_a02"
N = 1024
REGIMES = ("usual_short", "usual_long", "high_short", "high_mixed")
HANDOFF = (0, 5, 10, 15, 30, 60)
CHECK = (0, 5, 15, 30)
PROBS = (0, .25, .5, .75, 1)
SETUPS = tuple(product(HANDOFF, CHECK))
STATES = tuple(product((0, 6), (0, 3, 6)))
PRIMARY = ("usual_short", 10, 15)
METRICS = ("mean_min", "desk_min", "bay_min", "over60_pp", "overrun_min", "unavailable_min")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def freeze():
    for line in (ROOT / "inputs.sha256").read_text().splitlines():
        sha, file = line.split("  ", 1)
        require(hashlib.sha256((ROOT / file).read_bytes()).hexdigest() == sha, file)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write(path, records):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        for row in records:
            writer.writerow({k: (f"{v:.12f}" if isinstance(v, float) else v) for k, v in row.items()})


def inputs():
    freeze()
    rules = read(PREV / "locked.csv")
    require(len(rules) == 6 and {(int(r["rush"]), int(r["occupied"])) for r in rules} ==
            set(STATES), "states")
    for r in rules:
        trigger = r["rush"] == "6" and r["occupied"] == "0"
        require(r["fixed"] == "bay" and r["both"] == ("desk" if trigger else "bay"), r)
    day_rows = read(PREV / "paths.csv")
    days = {(r["regime"], int(r["draw"]), int(r["rush"]), int(r["occupied"])): r for r in day_rows}
    pairs = read(PREV / "paired.csv")
    paired = {(r["regime"], int(r["draw"])): r for r in pairs}
    require(len(day_rows) == len(days) == 24 * N and len(paired) == len(pairs) == 4 * N, "keys")
    return days, paired


def requests(regime, draw):
    """Replicate previously observed stream positions. No extension of the sample."""
    require(regime in REGIMES and 1 <= draw <= N, (regime, draw))
    first = 2027010100 + 4 * (1000000 + draw)
    count, when, work, length = [random.Random(first + k).random for k in range(4)]
    scale = 1.25 if regime.startswith("high") else 1
    demand = []
    for start, end, per_hour in ((0, 120, 4), (120, 360, 6), (360, 480, 4)):
        stop = math.exp(-per_hour * scale * (end - start) / 60)
        times = []
        z = count()
        while z > stop:
            times.append(start + (end - start) * when())
            z *= count()
        for t in sorted(times):
            desk = 12 + 12 * work()
            u = length()
            bay = (40 if u < .8 else 140) if regime == "high_mixed" else 30 + 60 * u
            demand.append((t, desk, bay * (1 if regime == "usual_long" else .8)))
    require(len(demand) >= 6, "insufficient arrivals for prior rush")
    return demand


def prepare(rows, desk_delay):
    desks = [0., 0.]
    if desk_delay is not None:
        require(desk_delay >= 0, desk_delay)
        desks.append(desk_delay)
    due = []
    for i, (arrival, task, stay) in enumerate(rows):
        start = max(arrival, desks[0])
        finish = start + task
        heapq.heapreplace(desks, finish)
        due.append((finish, i, start - arrival, stay))
    return sorted(due)


def solve(due, occupied, bay_delay, with_clocks=False):
    require(occupied in (0, 3, 6), occupied)
    bays = [0.] * (6 - occupied) + [60.] * occupied
    if bay_delay is not None:
        require(bay_delay >= 0, bay_delay)
        heapq.heappush(bays, bay_delay)
    wait_d, wait_b, clocks = [], [], {}
    count = 0
    for finish, j, line, stay in due:
        admit = max(finish, bays[0])
        reset = admit + stay + 10
        heapq.heapreplace(bays, reset)
        second = admit - finish
        wait_d.append(line)
        wait_b.append(second)
        count += line + second > 60
        if with_clocks:
            clocks[j] = (line, finish, admit, reset)
    n = len(due)
    lead, second = math.fsum(wait_d) / n, math.fsum(wait_b) / n
    result = (lead + second, lead, second, 100 * count / n, max(0., max(bays) - 600))
    return (result, clocks) if with_clocks else result


def diff(a, b):
    return tuple(x - y for x, y in zip(a, b))


def endpoints(empty, occupied, lost_empty, lost_full):
    good = tuple(x / 6 for x in empty) + (lost_empty / 6,)
    wrong = tuple((x + y + z) / 6 for x, y, z in zip(empty, *occupied)) + (
        (lost_empty + 2 * lost_full) / 6,)
    return good, wrong


def one_day(regime, draw, paths, pairs, daybook):
    """Measure all relevant shifts once. Non-rush states never trigger."""
    original = requests(regime, draw)
    changed = [(0 if j < 6 else t, d, b) for j, (t, d, b) in enumerate(original)]
    if regime == PRIMARY[0] and draw == 1:
        daybook.extend(dict(position=j, arrival=t, intake=d, duration=b) for j, (t, d, b) in enumerate(original))

    @lru_cache(None)
    def desk_work(delay):
        return prepare(changed, delay)

    @lru_cache(None)
    def delta(occ, kind, delay):
        task = solve(desk_work(delay if kind == "desk" else None), occ,
                     delay if kind == "bay" else None)
        return diff(task, base[occ])

    control_error = 0
    base = {}
    for rush in (0, 6):
        cases = changed if rush else original
        for action in ("bay", "desk"):
            ready = prepare(cases, None if action == "bay" else 0)
            for occ in (0, 3, 6):
                observed = paths[regime, draw, rush, occ]
                require(len(cases) == int(observed["visits"]), (regime, draw, rush, occ))
                report = solve(ready, occ, 0 if action == "bay" else None)
                if rush and action == "bay":
                    base[occ] = report
                for suffix, k in (("", 0), ("_tail", 3), ("_over", 4)):
                    error = abs(float(observed[action + suffix]) - report[k])
                    control_error = max(control_error, error)
    require(control_error <= 1e-9, (regime, draw, "control", control_error))
    for occ in (3, 6):
        require(delta(occ, "bay", 5) == (0.,) * 5, "no arrival can finish before minute 12")
    direct = {}
    for h in HANDOFF:
        direct[h] = endpoints(delta(0, "desk", h), [delta(o, "desk", h) for o in (3, 6)], h, h)
    prior = pairs[regime, draw]
    pair_error = max(abs(float(prior[field]) - direct[0][idx][0])
                     for idx, field in enumerate(("accurate_change", "stale_change")))
    require(pair_error <= 1e-9, (regime, draw, "pair", pair_error))
    outcomes = {}
    for h, v in SETUPS:
        checked = endpoints(delta(0, "desk", h + v), [delta(o, "bay", v) for o in (3, 6)], h + v, v)
        outcomes[h, v] = (direct[h], checked, (diff(checked[0], direct[h][0]),
                                               diff(checked[1], direct[h][1])))
    return control_error, pair_error, outcomes


def root(a, b):
    if a == b:
        return "all" if a == 0 else ""
    x = -a / (b - a)
    return x if 0 <= x <= 1 else ""


def strict_region(*lines):
    """Intersection of affine half-intervals where all mean differences are negative."""
    l, r = 0., 1.
    incl_l = incl_r = True
    for a, b in lines:
        if min(a, b) >= 0:
            return "empty"
        if max(a, b) >= 0:
            x = root(a, b)
            if a >= 0:
                l, incl_l = max(l, x), False
            else:
                r, incl_r = min(r, x), False
    if l >= r:
        return "empty"
    return ("[" if incl_l else "(") + f"{l:.8f},{r:.8f}" + ("]" if incl_r else ")")


TAGS = ("direct", "verify", "vs_direct")


def describe(regime, h, v, paired):
    keys = dict(regime=regime, handoff_min=h, verify_min=v)
    summary, bound = [dict(**keys, stale_pct=int(p * 100)) for p in PROBS], dict(keys)
    lines = []
    require(len(paired) == N, "draw count")
    for i, tag in enumerate(TAGS):
        xs = [p[i][0] for p in paired]
        ys = [p[i][1] for p in paired]
        left, right = tuple(map(fmean, zip(*xs))), tuple(map(fmean, zip(*ys)))
        a, b = left[0], right[0]
        lines.append((a, b))
        bound.update({tag + "_at_0": a, tag + "_slope": b - a, tag + "_zero_p": root(a, b)})
        # Covariance of sample means, with state and stale expectations taken within draw.
        vx = math.fsum((x[0] - a) ** 2 for x in xs) / (N * (N - 1))
        vy = math.fsum((y[0] - b) ** 2 for y in ys) / (N * (N - 1))
        cv = math.fsum((x[0] - a) * (y[0] - b) for x, y in zip(xs, ys)) / (N * (N - 1))
        for p, row in zip(PROBS, summary):
            estimates = tuple(x * (1 - p) + y * p for x, y in zip(left, right))
            se = math.sqrt(max(0., (1 - p) ** 2 * vx + p * p * vy + 2 * p * (1 - p) * cv))
            row.update({tag + "_" + m: z for m, z in zip(METRICS, estimates)})
            row[tag + "_mcse"] = se
            row[tag + "_upper_below_zero"] = int(estimates[0] + 1.96 * se < 0)
            if (regime, h, v) == PRIMARY and p == .5 and tag == "vs_direct":
                row["primary_low"], row["primary_high"] = estimates[0] - 1.96 * se, estimates[0] + 1.96 * se
    for row in summary:
        row.setdefault("primary_low", "")
        row.setdefault("primary_high", "")
    bound["verify_beats_both_p"] = strict_region(*lines[1:])
    for tag in TAGS:
        # Report exact grid support only. A blank interval between grid points has not been tested.
        points = [row["stale_pct"] for row in summary if row[tag + "_upper_below_zero"]]
        require(all(b - a == 25 for a, b in zip(points, points[1:])), "nonconvex upper bound")
        bound[tag + "_grid_pct"] = " ".join(map(str, points)) if points else "empty"
    return summary, bound


def main(out):
    paths, pairs = inputs()
    board, limits, controls, exercise, daily = [], [], [], [], []
    archive = {(r["regime"], r["rule"]): r for r in read(PREV / "scores.csv")}
    stale = {r["regime"]: r for r in read(PREV / "sensitivity.csv")}
    for regime in REGIMES:
        by_cell = defaultdict(list)
        top = pair_max = 0
        for day in range(1, N + 1):
            eps, dev, values = one_day(regime, day, paths, pairs, exercise)
            top, pair_max = max(top, eps), max(pair_max, dev)
            for k, scores in values.items():
                by_cell[k].append(scores)
            if regime == PRIMARY[0]:
                endpoints_today = values[PRIMARY[1:]]
                daily.append(dict(draw=day, **{tag + "_p" + str(e): endpoints_today[i][e][0]
                                                for i, tag in enumerate(TAGS) for e in (0, 1)}))
        for h, v in SETUPS:
            results, bounds = describe(regime, h, v, by_cell[h, v])
            if h == v == 0:
                for row, prior, label in ((results[0], "both", "observed"),
                                          (results[-1], "stale", "always_stale")):
                    ref = archive[regime, prior]
                    for old, new in (("change_min", "mean_min"), ("mcse", "mcse"),
                                     ("change_over_60_pp", "over60_pp"), ("change_reset_min", "overrun_min")):
                        require(abs(float(ref[old]) - row["direct_" + new]) <= 1e-9, ref)
                    require(abs(float(stale[regime][label]) - row["direct_mean_min"]) <= 1e-9, label)
                crossing = bounds["direct_zero_p"]
                old = stale[regime]["break_even_pct"]
                require((not old and crossing == "") or (old and abs(float(old) - 100 * crossing) <= 1e-9),
                        (regime, crossing, old))
            board.extend(results)
            limits.append(bounds)
        controls.append(dict(regime=regime, paths=6 * N, days=N,
                             max_path_abs=f"{top:.8e}", max_pair_abs=f"{pair_max:.8e}"))
    out.mkdir(exist_ok=True)
    for label, data in (("decisions", board), ("thresholds", limits), ("controls", controls),
                        ("primary", daily), ("exercise", exercise)):
        write(out / (label + ".csv"), data)


if __name__ == "__main__":
    main(ROOT / "results")
