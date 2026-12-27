"""HW-01. Deterministic sensitivity analyses of fictional aggregate counts."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UNITS = ("North", "South")
BANDS = ("0-4", "5+")
FIELDS = ("staff", "voluntary_exits_90d", "respondents", "reported_exhaustion")


def read(path):
    groups = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src)
        if reader.fieldnames != ["unit", "weekly_overtime", *FIELDS]:
            raise ValueError("Check column names and order")
        for row in reader:
            key = row["unit"], row["weekly_overtime"]
            if key in groups or None in row or any(not row[f] for f in FIELDS):
                raise ValueError("Duplicate cohort, missing count or extra column")
            n, exits, replies, yes = (int(row[f]) for f in FIELDS)
            if not (0 <= exits <= n and 0 <= yes <= replies <= n and replies > 0):
                raise ValueError("Check staff, exits, responses and positive responses")
            groups[key] = (n, exits, replies, yes)
    if set(groups) != set(product(UNITS, BANDS)):
        raise ValueError("Expected North and South crossed with 0-4 and 5+")
    return groups


def summarize(unit, band, values):
    n, exits, replies, yes = values
    return dict(unit=unit, weekly_overtime=band, staff=n, exits=exits,
                exit_pct=F(100 * exits, n), respondents=replies, yes=yes,
                missing=n-replies, response_pct=F(100 * replies, n),
                respondent_yes_pct=F(100 * yes, replies), low_pct=F(100 * yes, n),
                high_pct=F(100 * (yes + n - replies), n))


def weighted(north, south, north_pct):
    return (north * north_pct + south * (100 - north_pct)) / 100


def response_grid(low, high):
    """Count all possible high-band missing yes totals for each low-band total."""
    for a in range(low["missing"] + 1):
        # Compare proportions by cross multiplication so exact ties stay ties.
        # high additional yes needs to exceed 'threshold' for a positive gap.
        threshold = F((low["yes"] + a) * high["staff"], low["staff"]) - high["yes"]
        options = high["missing"] + 1
        negative = min(options, max(0, -(-threshold.numerator // threshold.denominator)))
        tie = int(threshold.denominator == 1 and 0 <= threshold < options)
        yield dict(low_missing_yes=a, low_yes_pct=F(100 * (low["yes"] + a), low["staff"]),
                   high_tie_yes=int(threshold) if tie else "", negative=negative,
                   zero=tie, positive=options-negative-tie)


def analysis(groups):
    detail, pool, rates = [], [], {}
    for band in BANDS:
        rows = [groups[u, band] for u in UNITS]
        for u, counts in zip(UNITS, rows):
            row = summarize(u, band, counts)
            detail.append(row)
            rates[u, band] = row["exit_pct"]
        pooled = summarize("Pooled", band, tuple(map(sum, zip(*rows))))
        pool.append(pooled)
        detail.append(pooled)
    common = []
    for w in range(0, 101, 10):
        low, high = (weighted(rates["North", b], rates["South", b], w) for b in BANDS)
        common.append(dict(north_pct=w, low_exit_pct=low, high_exit_pct=high,
                           difference_pp=high-low))
    # Keep the lower band's unit rates fixed. Supply three alternative
    # within-unit contrasts to separate mix effects from risk differences.
    grid = []
    north, south = (rates[u, BANDS[0]] for u in UNITS)
    for delta, a, b in product((-1, 0, 1), range(0, 101, 10), range(0, 101, 10)):
        if min(north, south) + delta < 0 or max(north, south) + delta > 100:
            raise ValueError("Scenario would give a probability outside 0–100 percent")
        low = weighted(north, south, a)
        high = weighted(north + delta, south + delta, b)
        gap = high - low
        grid.append(dict(within_pp=delta, north_low_pct=a, north_high_pct=b,
                         low_exit_pct=low, high_exit_pct=high, difference_pp=gap,
                         reversal=gap * delta < 0))
    return {"cohorts_summary": detail, "common_mix": common, "exit_grid": grid,
            "response_grid": list(response_grid(*pool))}


def write(tables, directory):
    directory.mkdir(exist_ok=True, parents=True)
    for name, rows in tables.items():
        with (directory / (name + ".csv")).open("w", encoding="utf8", newline="") as out:
            w = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
            w.writeheader()
            for row in rows:
                w.writerow({k: f"{float(v):.6f}" if isinstance(v, F) else v
                            for k, v in row.items()})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path, default=ROOT / "cohorts.csv")
    cli.add_argument("--output", type=Path, default=ROOT / "results")
    args = cli.parse_args()
    result = analysis(read(args.input))
    write(result, args.output)
    low, high = [r for r in result["cohorts_summary"] if r["unit"] == "Pooled"]
    print("Synthetic overtime comparison, 5+ minus 0–4 hours")
    print(f"Pooled exit gap {float(high['exit_pct']-low['exit_pct']):+.2f} pp")
    print(f"Equal-mix exit gap {float(result['common_mix'][5]['difference_pp']):+.2f} pp")
    print("All-staff exhaustion gap bounds (pp)",
          float(high["low_pct"]-low["high_pct"]), float(high["high_pct"]-low["low_pct"]))
