"""Private DH-02 verification. Read archived inputs and compute conditional arithmetic only."""
import csv
from fractions import Fraction as Q
import hashlib
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent.parent / "transfers"
LATER = HERE.parent / "service_commitment/results"
KEYS = ("age_days", "term_years", "maintenance", "annual_tasks", "fallback_cap", "fallback_usd")
DOMAINS = (("30", "60", "90"), ("2", "5"), ("1.0", "1.5"), ("100", "400", "1000"),
           ("40", "300"), ("0", "25", "100"))
FIELDS = ("privacy", "support", "exit")
U = Q(20, 21)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verify_inputs():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        sha, path = line.split("  ", 1)
        require(hashlib.sha256((HERE / path).read_bytes()).hexdigest() == sha, path)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write(path, records):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def unique(data, keys, expected):
    result = {tuple(row[k] for k in keys): row for row in data}
    require(len(data) == len(result) and set(result) == set(expected), keys)
    return result


def validate(rows, documents):
    offers = {key[0]: r for key, r in unique(rows, ("bid",), product("ABCD")).items()}
    for b, r in offers.items():
        require(all(int(r[k]) >= 0 for k in r if k.endswith("_usd")), b)
        require(0 <= int(r["scripted_successes"]) <= int(r["attempts"]) == 20, b)
    docs = unique(documents, ("bid", "control"), product(offers, FIELDS))
    ids = [r["artifact"].strip() for r in documents if r["artifact"].strip()]
    require(len(ids) == len(set(ids)), "duplicate proof")
    require(all(int(r["age_days"]) >= 0 for r in documents), "negative age")
    return offers, docs


def amount(x, digits=2, floor=False):
    z = int(abs(Q(x)) * 10 ** digits + (0 if floor else Q(1, 2)))
    whole, part = divmod(z, 10 ** digits)
    return ("-" if x < 0 and z else "") + f"{whole}.{part:0{digits}d}"


def expiry(docs, b, limit):
    dates = {}
    for field in FIELDS:
        r = docs[b, field]
        good = r["promise"] == "yes" and r["artifact"].strip() and r["review"] == "verified"
        dates[field] = limit - int(r["age_days"]) if good else None
    blocked = " ".join(k for k, v in dates.items() if v is None or v < 0)
    if blocked:
        return blocked, -1, ""
    last = min(dates.values())
    return "", last, " ".join(k for k, d in dates.items() if d == last)


def compare(path, keys, outputs):
    old = unique(read(path), keys, outputs)
    for k, original in old.items():
        calculated = {**dict(zip(keys, k)), **{n: str(v) for n, v in outputs[k].items()}}
        require(original == calculated, (path, k, original, calculated))
    return dict(file=path.relative_to(HERE.parent.parent).as_posix(),
                rows=len(old), mismatches=0)


def costs(r, years, mult, volume=0, price=0, horizon=None):
    """Geometric sums with one start at time zero and final exit at horizon."""
    first = int(r["start_usd"])
    fees = int(r["annual_usd"]) + int(r["maintenance_usd"]) * mult
    failures = volume * Q(20 - int(r["scripted_successes"]), 20)
    through = years if horizon is None else horizon
    require(through % years == 0 and failures.denominator == 1, r["bid"])
    annuity = 20 * (1 - U ** through)
    starts = (1 - U ** through) / (1 - U ** years)
    terms = (first * starts, fees * annuity, int(r["exit_usd"]) * starts * U ** years,
             failures * price * annuity)
    return int(failures), terms, sum(terms)


def original(offers, docs):
    settings, details = {}, {}
    for age, years, mult, price_pct in product((30, 60, 90), (2, 5), ("1", "1.5"), range(0, 101, 25)):
        label = f"{age}d {years}y maint {mult}x price {price_pct}%"
        rank = {}
        for b, r in offers.items():
            failed = expiry(docs, b, age)[0]
            cost = costs(r, years, Q(mult))[2]
            score = max(0, 100 - cost / 1200)
            ease = 5 * int(r["scripted_successes"])
            total = (score * price_pct + ease * (100 - price_pct)) / 100
            rank[b] = (-total, cost, b)
            details[label, b] = dict(failed_controls=failed, cost_usd=amount(cost),
                                     price_points=amount(score, 4), ease_pct=ease, points=amount(total, 4))
        allowed = [b for b in rank if not details[label, b]["failed_controls"]]
        best = min(allowed, key=rank.get, default="hold")
        overall = min(rank, key=rank.get)
        negative, cost, _ = rank.get(best, (1, 0, ""))
        settings[label,] = dict(qualified=len(allowed), choice=best, points=amount(-negative, 4),
            selected_cost_usd=amount(cost), ungated=overall, ungated_fails=int(overall not in allowed))
    return [compare(BASE / "results/DH-02.csv", ("setting",), settings),
            compare(BASE / "results/bid-audit.csv", ("setting", "bid"), details)]


def analyze(offers, docs):
    new, ledger, windows, paired = {}, {}, [], []
    # The Cartesian support is identical to the fixed earlier study. Do not expand it.
    persisted = read(LATER / "DH-02.csv")
    unique(persisted, KEYS, product(*DOMAINS))
    for prior in persisted:
        key = {k: prior[k] for k in KEYS}
        k = tuple(key.values())
        age, years, mult, tasks, cap, price = (f(v) for f, v in zip((int, int, Q, int, int, int), k))
        rank, latest, failures, documented = {}, {}, {}, 0
        for b, offer in offers.items():
            failed, last, _ = expiry(docs, b, age)
            documented += int(not failed)
            annual, parts, cost = costs(offer, years, mult, tasks, price, 10)
            gap = max(0, annual - cap)
            if last >= 0 and not gap:
                latest[b] = last
            rank[b] = (cost, b)
            failures[b] = annual
            ledger[k + (b,)] = dict(failed_controls=failed, failures_year=annual,
                annual_shortfall=gap, eligible=int(b in latest), setup_pv_usd=amount(parts[0]),
                annual_pv_usd=amount(parts[1]), exits_pv_usd=amount(parts[2]),
                extra_pv_usd=amount(parts[3]), total_pv_usd=amount(cost))
        choice = min(latest, key=rank.get, default="hold")
        overall = min(rank, key=rank.get)
        tie = ""
        if {"A", "B"} <= set(latest):
            a, b = sorted(latest, key=latest.get)
            require(latest[a] < latest[b], "equal expiry")
            difference = rank[b][0] - rank[a][0]
            tie = amount(price + difference / ((failures[a] - failures[b]) * 20 * (1 - U ** 10)), 4)
            first = difference * (1 - U ** years) / (1 - U ** 10)
            nominal = first / U ** years
            paired.append(dict(**key, choice=choice, earlier=a, last_day_earlier=latest[a],
                survivor=b, last_day_survivor=latest[b], earlier_pv=amount(rank[a][0]),
                survivor_pv=amount(rank[b][0]), ten_year_difference_pv=amount(difference),
                earlier_then_survivor_pv=amount(rank[b][0] - first),
                first_difference_pv=amount(first), renewal_difference=amount(nominal),
                initial_ceiling=amount(first, floor=True) if first >= 0 else "",
                switch_ceiling=amount(nominal, floor=True) if nominal >= 0 else ""))
        new[k] = dict(documented=documented, qualified=len(latest), choice=choice,
                      selected_pv_usd=amount(rank[choice][0]) if choice in rank else "",
                      failures_year=failures.get(choice, ""), ungated=overall,
                      ungated_fails=int(overall not in latest), ab_tie_usd=tie)
        starts = sorted({0, *(d + 1 for d in latest.values())})
        for i, day in enumerate(starts):
            ends = starts[i + 1] - 1 if i + 1 < len(starts) else ""
            left = sorted(b for b in latest if latest[b] >= day)
            best = min(left, key=rank.get, default="hold")
            windows.append(dict(**key, start_day=day, last_day=ends, eligible=" ".join(left),
                                choice=best, changed=int(best != choice),
                                conditional_pv=amount(rank[best][0]) if left else ""))
    checks = [compare(LATER / "DH-02.csv", KEYS, new),
              compare(LATER / "vendor_ledger.csv", KEYS + ("bid",), ledger)]
    return windows, paired, checks


def public_check():
    # NAO HC 774, 11 December 2026, para 2.15 and Figure 7. GBP millions.
    return [dict(horizon_years=7, kind="bid_plus_contingency", left=182, right=32,
                 operation="add", result=182 + 32, unit="million_GBP"),
            dict(horizon_years=5, kind="forecast_change", left=570, right=163,
                 operation="subtract", result=570 - 163, unit="million_GBP"),
            dict(horizon_years=5, kind="forecast_ratio", left=570, right=163,
                 operation="divide", result=amount(Q(570, 163), 6), unit="multiple")]


def main(out):
    verify_inputs()
    inp = BASE / "DH-02/inputs"
    offers, docs = validate(read(inp / "bids.csv"), read(inp / "evidence.csv"))
    baseline = original(offers, docs)
    windows, pairs, later = analyze(offers, docs)
    status = []
    for limit, b in product((30, 60, 90), sorted(offers)):
        blocked, day, binding = expiry(docs, b, limit)
        status.append(dict(age_days=limit, bid=b, failed_today=blocked,
                           last_day=day if not blocked else "", expiring_first=binding))
    out.mkdir(exist_ok=True)
    for name, values in (("controls", baseline + later), ("proof", status), ("windows", windows),
                         ("renewal", pairs), ("public", public_check())):
        write(out / (name + ".csv"), values)


if __name__ == "__main__":
    main(HERE / "results")
