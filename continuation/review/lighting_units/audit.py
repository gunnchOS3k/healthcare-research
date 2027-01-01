"""Private G11 unit checks. Run offline. Standard library only."""
import csv
import hashlib
from fractions import Fraction as F
from io import StringIO
from math import ceil, floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "reading_g11"
LIGHTS = HERE.parents[1] / "energy/FS-04/inputs/lighting.csv"
HALF = F(1, 2)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify():
    manifest = HERE / "inputs.sha256"
    require(hashlib.sha256(manifest.read_bytes()).hexdigest() ==
            (HERE / "frozen.txt").read_text().splitlines()[1].split()[0], "manifest drift")
    for line in manifest.read_text().splitlines():
        digest, name = line.split("  ", 1)
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name)


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t" if path.suffix == ".tsv" else ","))


def unique(records, key):
    indexed = {row[key]: row for row in records}
    require(len(indexed) == len(records), f"duplicate {key}")
    return indexed


def table(columns, values):
    def fmt(v):
        if isinstance(v, F):
            return f"{float(v):.9f}".rstrip("0").rstrip(".")
        return str(v)
    out = StringIO()
    writer = csv.writer(out, delimiter="\t", lineterminator="\n")
    writer.writerow(columns.split())
    writer.writerows([[fmt(v) for v in line] for line in values])
    return out.getvalue()


def read():
    source = [r for r in rows(PRIOR / "public_numbers.csv") if r["record"] == "DOE2017"]
    source += rows(HERE / "observations.tsv")
    units = {name: unit for unit, names in {
        "kWh_per_year": "same reduced tunable", "W": "fixed_watts tunable_watts full_min full_max",
        "fixtures": "same_count reduced_count", "h_per_day": "hours high_hours",
        "percent": "same_pct reduced_pct high_share"}.items() for name in names.split()}
    require({key: r["unit"] for key, r in unique(source, "quantity").items()} == units, "units")
    data = {r["quantity"]: F(r["value"]) for r in source}
    require(data["same_count"] == 2 * data["reduced_count"], "count ratio")
    return data


def bands(data, clock):
    def minute(t):
        hh, mm = map(int, t.split(":"))
        require(0 <= hh <= 24 and 0 <= mm < 60, t)
        return hh * 60 + mm

    start = 0
    output = []
    for row in clock:
        stop = minute(row["to"])
        require(minute(row["from"]) == start and stop > start, "clock gap or overlap")
        require(stop - start == int(row["minutes"]), "duration")
        share = F(row["tunable_share_pct"])
        high = int(row["high_window"])
        active = 390 <= start < 1320
        require((active and share > 0) or (not active and share == 0), "off state")
        require(high == int(480 <= start < 840), "window assignment")
        if active:
            output.append((row["from"] + "-" + row["to"], F(stop - start, 60), share, high))
        start = stop
    require(start == 1440, "day")
    require(sum(h for _, h, _, _ in output) == data["hours"], "on time")
    require(sum(s for _, _, s, _ in output) == 100, "shares")
    require(sum(h for _, h, _, k in output if k) == data["high_hours"], "high time")
    require(sum(s for _, _, s, k in output if k) == data["high_share"], "high shares")
    return output


def controls(d):
    """Check all earlier DOE rows from their aggregate inputs."""
    old = unique(rows(PRIOR / "results/published.csv"), "check")
    for case in ("same", "reduced", "tunable"):
        count = d["reduced_count" if case == "reduced" else "same_count"]
        watts = d["tunable_watts" if case == "tunable" else "fixed_watts"]
        full = count * watts * 365 / 1000
        for tag, hours in (("continuous", 24), ("baseline", d["hours"])):
            if case == "tunable" and tag == "baseline":
                continue
            record = old[f"{case}_{tag}"]
            require(record["unit"] == "kWh_per_year" and F(record["published"]) == d[case]
                    and F(record["recalculated"]) == full * hours, "prior kWh")
        if case != "tunable":
            pct = (d["tunable"] / d[case] - 1) * 100
            change = old[f"{case}_change"]
            require(change["unit"] == "percent" and F(change["published"]) == d[case + "_pct"]
                    and abs(pct - F(change["recalculated"])) <= F(1, 20000)
                    and abs(pct - d[case + "_pct"]) <= HALF, "prior change")


def fixed(d, days, hours):
    return d["same_count"] * d["fixed_watts"] * hours * days / 1000


def overlap(a, b):
    return max(a[0], b[0]), min(a[1], b[1])


def fixed_range(d, error):
    """34-lamp total in printed units, if both fixed rows have error <= error."""
    return overlap((d["same"] - error, d["same"] + error),
                   (2 * (d["reduced"] - error), 2 * (d["reduced"] + error)))


def scaling(d):
    critical = abs(d["same"] - 2 * d["reduced"]) / 3
    result = []
    for days in (365, 366):
        baseline = fixed(d, days, d["hours"])
        for label, err in (("exact", 0), ("nearest100", 50), ("first_touch", critical),
                           ("nearest500", 250)):
            low, high = fixed_range(d, err)
            if low > high:
                result.append((days, label, err, baseline, "empty", "NA", "NA", "NA", "NA", "none"))
                continue
            lo, hi = low / baseline, high / baseline
            integers = ",".join(map(str, range(ceil(lo), floor(hi) + 1))) or "none"
            result.append((days, label, err, baseline, "overlap", low, high, lo, hi, integers))
    return table("days rule halfwidth annual_fixed34_kWh status printed34_lo printed34_hi "
                 "scale_lo scale_hi whole_multipliers", result)


def ratios(d):
    low, high = fixed_range(d, 250)
    require(high >= low > 0, "common fixed scale unavailable")
    raw = ((d["tunable"] - 250) / high, (d["tunable"] + 250) / low)
    from_pct = []
    for name, count_ratio in (("same", 1), ("reduced", 2)):
        from_pct.append(tuple((100 + d[name + "_pct"] + delta) / (100 * count_ratio)
                              for delta in (-HALF, HALF)))
    changes = overlap(*from_pct)
    joint = overlap(raw, changes)
    require(joint[0] <= joint[1], "incompatible percentages")
    return {"amounts": raw, "percentages": changes, "both": joint}


def witness(periods, target, sign):
    """Compensate within each pair, preserving both subtotals and the daily total."""
    shares = [p[2] for p in periods]
    others = [j for j, p in enumerate(periods) if j != target and p[3] == periods[target][3]]
    require(len(others) == 1, "expected two bands in each subtotal")
    shares[target] += sign * HALF
    shares[others[0]] -= sign * HALF
    require(min(shares) >= 0, "negative share")
    return shares


def average(d, periods):
    out = []
    for label, (low, high) in ratios(d).items():
        for i, (span, hours, _, _) in enumerate(periods):
            a, b = witness(periods, i, -1), witness(periods, i, 1)
            lower = d["hours"] * low * a[i] / (100 * hours)
            upper = d["hours"] * high * b[i] / (100 * hours)
            benchmark = d["full_max"] + F(1, 20)
            small, large = d["fixed_watts"] * lower, d["fixed_watts"] * upper
            examples = [",".join(str(float(x)) for x in v) for v in (a, b)]
            out.append((label, span, hours, low, high, *examples, small, large,
                        "above" if small > benchmark else "within_or_below" if large <= benchmark else "straddles",
                        "yes" if large <= d["tunable_watts"] else "no",
                        benchmark / lower))
    return table("basis band hours x_low x_high low_share_witness_pct high_share_witness_pct "
                 "min_W max_W vs_29_75_W upper_at_most_32_W fixed_W_at_low_edge_for_29_75", out)


def private_plans():
    """Recompute two fictional energy totals without any public quantities."""
    jobs = unique(rows(LIGHTS), "area")
    saved = rows(PRIOR / "results/comparison.csv")
    verified = []
    for floor_kwh in (14100, 15000):
        match = [r for r in saved if tuple(int(r[k]) for k in (
            "cap_usd", "floor_kwh", "extra_per_item", "rush_capacity", "late_limit", "supplier_g"
        )) == (11500, floor_kwh, 1, 4, 0, 0)]
        require(len(match) == 1, "missing or duplicate planning key")
        plan = match[0]
        names = plan["areas"].split()
        require(len(set(names)) == len(names) and set(names) <= {"records", "office", "hall"},
                "variable-hour or duplicate fixture group")
        selected = [jobs[name] for name in names]
        mask = sum(int(job["id"]) for job in selected)
        cost = sum(int(job["capital"]) for job in selected)
        before, after = [sum(F(job["lamps"]) * F(job[column]) * F(job["hours"]) / 1000
                             for job in selected) for column in ("old_W", "new_W")]
        require((mask, cost, before - after, before - after) ==
                tuple(int(plan[k]) for k in ("mask", "capital", "min_kwh", "full_kwh")), "plan drift")
        verified.append((floor_kwh, plan["areas"], mask, cost, before, after, before - after))
    return verified


def decision(d):
    rows_out = []
    literal = d["same"] - d["tunable"]
    scheduled = fixed(d, 365, d["hours"])
    continuous = fixed(d, 366, 24)
    for plan in private_plans():
        check = ["yes" if value >= plan[0] else "no" for value in (literal, scheduled, continuous)]
        rows_out.append((*plan, literal, scheduled, continuous, *check))
    return table("floor_kWh areas mask capital_USD fictional_before_kWh fictional_after_kWh "
                 "fictional_saving_kWh literal_drop_unverified scheduled_ceiling_kWh "
                 "continuous_leap_ceiling_kWh literal_reaches scheduled_reaches continuous_reaches", rows_out)


def build():
    verify()
    data = read()
    controls(data)
    profile = bands(data, rows(HERE / "table4.tsv"))
    return {"scales.tsv": scaling(data), "power.tsv": average(data, profile),
            "decision.tsv": decision(data)}


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--save"]):
        raise SystemExit("usage: python3 -B audit.py [--save]")
    for name, content in build().items():
        if sys.argv[1:]:
            (HERE / name).write_bytes(content.encode())
        else:
            require((HERE / name).read_bytes() == content.encode(), f"output changed: {name}")
        print(name, len(content.splitlines()) - 1, "rows", hashlib.sha256(content.encode()).hexdigest())
