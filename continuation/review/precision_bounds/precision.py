"""Decimal display compatibility for Zhao et al. Eqs. 21–22. No raw sensor data."""

import csv
import hashlib
import itertools
import math
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
HIST = HERE.parent / "signal_reference"
HALF = Q(1, 2)
M = 10**6   # nanoradians per milliradian
R = 10**9   # nanoradians per radian
PAIRS = (("zy", "yz"), ("xz", "zx"), ("yx", "xy"))
LABELS = ("mu_max", "eta_max", "mu_l2", "eta_l2")


def frozen():
    manifest = HERE / "inputs.sha256"
    if hashlib.sha256(manifest.read_bytes()).hexdigest() != (
            HERE / "frozen.txt").read_text().splitlines()[1].split()[0]:
        raise ValueError("Changed freeze")
    for line in manifest.read_text().splitlines():
        digest, name = line.split("  ", 1)
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Changed input " + name)


def rows(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def idx(r):
    return r["system"], r["calibration"]


def matrices():
    targets = {idx(r): r for r in rows(HIST / "targets.csv")}
    for sensor, raw in (("gyro", HIST / "inputs/coefficients.csv"), ("accel", HERE / "acc.csv")):
        source = rows(raw)
        if sorted(idx(x) for x in source) != sorted(targets) or len(source) != 6:
            raise ValueError("Unmatched matrices")
        for row in source:
            norms = targets[idx(row)] if sensor == "gyro" else row
            if not all(len(norms[k].split(".")[1]) == 6 for k in LABELS):
                raise ValueError("Lost target precision")
            inputs = {k: Q(row[k])*R for pair in PAIRS for k in pair}
            target = {k: Q(norms[k])*M for k in LABELS}
            if not all(n.denominator == 1 for n in (*inputs.values(), *target.values())):
                raise ValueError("Nonintegral last digit")
            yield dict(sensor=sensor, system=row["system"], calibration=row["calibration"]), inputs, target


def split(inputs):
    pairs = [(inputs[a], inputs[b]) for a, b in PAIRS]
    return {name: tuple((a + s*b)*HALF for a, b in pairs)
            for name, s in (("mu", 1), ("eta", -1))}


def square(values, kind):
    components = [abs(c)**2 for c in values]
    if kind == "max":
        return max(components)
    if kind == "l2":
        return sum(components)
    raise ValueError(kind)


def bounds(vector, kind, radius):
    """Per norm only. Each coefficient belongs to exactly one directional pair."""
    if radius < 0:
        raise ValueError("Negative input radius")
    return (square([max(0, abs(c)-radius) for c in vector], kind),
            square([abs(c)+radius for c in vector], kind))


def match(interval, target, radius=HALF):
    lower, upper = interval
    if min(target, radius, lower) < 0 or upper < lower:
        raise ValueError("Invalid norm bounds")
    low, high = max(0, target-radius)**2, (target+radius)**2
    if upper < low or lower > high:
        return "outside"
    if upper == low or lower == high:
        return "edge"
    return "inside"


def dec(x):
    return Decimal(x.numerator)/Decimal(x.denominator)


def grid(abs_value_squared):
    """Step at six significant digits. Exponent certified by exact squares."""
    if abs_value_squared <= 0:
        raise ValueError("No positive magnitude")
    step = Q(10)**(dec(abs_value_squared).sqrt().adjusted()-5)
    if not (100000*step)**2 <= abs_value_squared < (1000000*step)**2:
        raise ArithmeticError("Ambiguous exponent")
    return step


def rounded_root(squared, step, tie):
    if squared < 0 or step <= 0 or tie not in ("even", "away"):
        raise ValueError("Invalid rounding request")
    scaled = squared / Q(step)**2
    k = math.isqrt(scaled.numerator // scaled.denominator)
    threshold = (k + HALF)**2
    if scaled > threshold or (scaled == threshold and (tie == "away" or k % 2)):
        k += 1
    return k*step


def component(c, tie):
    if c == 0:
        return Q(0)
    return (1 if c > 0 else -1)*rounded_root(c*c, grid(c*c), tie)


def windows(c):
    """Candidate signed six-digit grid values, step and distance to closed cell."""
    if abs(c) <= HALF:
        raise ValueError("Component spans zero")
    step = grid(c*c)
    if grid((c-HALF)**2) != step or grid((c+HALF)**2) != step:
        raise ValueError("Precision changes inside band")
    for i in range(math.floor((c-HALF)/step)-1, math.ceil((c+HALF)/step)+2):
        value = i*step
        d = max(0, abs(c-value)-step/2)
        if d <= HALF:
            yield value, step, d


def pair_choices(m, e):
    """Intersect a rectangular rounding cell with the shared coefficient diamond."""
    for (u, gu, du), (v, gv, dv) in itertools.product(windows(m), windows(e)):
        slack = HALF-du-dv
        if slack < 0:
            continue

        def shift(x, q, d):
            return x + (1 if q > x else -1)*min(abs(q-x), d + slack/4)

        u0, v0 = shift(m, u, du), shift(e, v, dv)
        if slack > 0:
            assert abs(u0-u) < gu/2 and abs(v0-v) < gv/2
            assert abs(u0-m)+abs(v0-e) < HALF
        yield u, v, u0+v0, u0-v0, slack


def joint(key, parts, targets):
    choices = [list(pair_choices(m, e)) for m, e in zip(parts["mu"], parts["eta"])]
    strict, boundary = 0, 0
    witness = []
    for combo in itertools.product(*choices):
        tests = []
        for label in LABELS:
            name, kind = label.split("_")
            sq = square([x[int(name == "eta")] for x in combo], kind)
            result = match((sq, sq), targets[label])
            if result == "outside":
                break
            tests.append(result)
        else:
            if "edge" in tests or any(x[4] == 0 for x in combo):
                boundary += 1
                continue
            strict += 1
            if not witness:
                for axis, (a, b), (u, v, x, y, _) in zip("xyz", PAIRS, combo):
                    witness.append(dict(**key, axis=axis, first=a, second=b,
                                        first_example_nrad=dec(x), second_example_nrad=dec(y),
                                        mu_grid_nrad=dec(u), eta_grid_nrad=dec(v)))
    return dict(**key, closed_grid_triples=math.prod(map(len, choices)),
                strict_four_matches=strict, edge_candidates_only=boundary,
                has_strict_witness=int(bool(witness))), witness


def analyse(key, inputs, target, old):
    parts = split(inputs)
    for label in LABELS:
        family, kind = label.split("_")
        v, t = parts[family], target[label]
        sq = square(v, kind)
        low, high = bounds(v, kind, HALF)
        gap = max(Decimal(0), dec(t)-dec(high).sqrt()-dec(HALF),
                  dec(low).sqrt()-dec(t)-dec(HALF))
        original = ""
        if key["sensor"] == "gyro":
            r = old[key["system"], key["calibration"], label]
            original = int(match((sq, sq), t, 10) != "outside")
            if (Q(r["printed_mrad"])*M != t or int(r["within_tolerance"]) != original or
                    abs(Decimal(r["computed_mrad"])*M-dec(sq).sqrt()) > Decimal("0.00006")):
                raise ArithmeticError("Historical control mismatch")
        row = dict(**key, quantity=label, target_mrad=f"{dec(t)/M:.6f}",
                   center_mrad=f"{dec(sq).sqrt()/M:.12f}", original_10_nrad=original,
                   lo_squared_nrad2=str(low), hi_squared_nrad2=str(high),
                   lo_nrad=f"{dec(low).sqrt():.9f}", hi_nrad=f"{dec(high).sqrt():.9f}",
                   center_match=match((sq, sq), t), half_match=match((low, high), t),
                   full_match=match(bounds(v, kind, 1), t, 1),
                   extra_output_nrad=f"{gap:.9f}")
        for tie in ("even", "away"):
            final6 = rounded_root(sq, grid(sq), tie)
            intermediate = square([component(c, tie) for c in v], kind)
            for name, value in (("final", final6*final6), ("components", intermediate)):
                norm = rounded_root(value, Q(1), tie)
                row[f"{name}_{tie}_mrad"] = f"{dec(norm)/M:.6f}"
                row[f"{name}_{tie}_match"] = int(norm == t)
        yield row


def save(dest, data):
    with dest.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def generate(dest):
    frozen()
    old = {(r["system"], r["calibration"], r["quantity"]): r
           for r in rows(HIST / "results/benchmark.csv") if r["method"] == "linear"}
    if len(old) != 24:
        raise ValueError("Original controls changed")
    interval, combined, witnesses, components, totals = [], [], [], [], []
    with localcontext() as ctx:
        ctx.prec = 60
        for key, inputs, target in matrices():
            parts = split(inputs)
            interval.extend(analyse(key, inputs, target, old))
            result, solution = joint(key, parts, target)
            combined.append(result)
            witnesses.extend(solution)
            for i, (a, b) in enumerate(PAIRS):
                m, e = parts["mu"][i], parts["eta"][i]
                components.append(dict(**key, axis="xyz"[i], first=a, second=b,
                                       first_nrad=inputs[a], second_nrad=inputs[b],
                                       mu_nrad=dec(m), eta_nrad=dec(e),
                                       mu_step_nrad=dec(grid(m*m)), eta_step_nrad=dec(grid(e*e)),
                                       mu_even_nrad=dec(component(m, "even")),
                                       eta_even_nrad=dec(component(e, "even")),
                                       mu_away_nrad=dec(component(m, "away")),
                                       eta_away_nrad=dec(component(e, "away"))))
    for sensor in ("gyro", "accel"):
        subset = [r for r in interval if r["sensor"] == sensor]
        total = dict(sensor=sensor, cells=len(subset))
        for rule in ("center", "half", "full"):
            for status in ("inside", "edge", "outside"):
                total[rule+"_"+status] = sum(r[rule+"_match"] == status for r in subset)
        for rule in ("final_even", "final_away", "components_even", "components_away"):
            total[rule] = sum(r[rule+"_match"] for r in subset)
        total["joint_strict_of_six"] = sum(r["has_strict_witness"] for r in combined
                                           if r["sensor"] == sensor)
        totals.append(total)
    dest.mkdir(exist_ok=False)
    for name, table in (("bounds", interval), ("components", components), ("joint", combined),
                        ("witness", witnesses), ("summary", totals)):
        save(dest / (name+".csv"), table)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new output directory")
    generate(parser.parse_args().destination)
