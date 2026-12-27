"""HA-01. Two queues in a fictional same-day hospital unit. Standard library only."""
import argparse
import csv
import heapq
import math
import random
import statistics
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent
SEED = 271828
DAYS = 500
TURNOVER = 10
CLOSE = 600  # planned end of shift, in minutes since opening
# Each entry gives end minute and mean arrival rate per hour for that block.
ARRIVALS = ((120, 4), (360, 6), (480, 4))
# Staffed intake stations and observation bays, held until the system drains.
POLICIES = {"current": (2, 6), "intake": (3, 6), "bay": (2, 7), "both": (3, 7)}


class Visit(NamedTuple):
    arrival: float
    intake: float
    observation: float


class Event(NamedTuple):
    visit: int
    arrival: float
    intake_start: float
    intake_end: float
    bay_start: float
    departure: float
    bay_ready: float


def generate(rng, multiplier):
    """Independent Poisson increments. Each request carries its service times."""
    result = []
    start = 0
    for end, rate in ARRIVALS:
        t = start
        while True:
            t += -math.log1p(-rng.random()) * 60 / (rate * multiplier)
            if t >= end:
                break
            result.append(Visit(t, 12 + 12 * rng.random(), 30 + 60 * rng.random()))
        start = end
    return result


def simulate(visits, stations, bays):
    """Assign resources in queue order. The second queue orders by intake end."""
    if min(stations, bays) < 1:
        raise ValueError("Both stages require at least one staffed resource")
    desks = [0.0] * stations
    ready = [0.0] * bays
    transfers = []
    for number, visit in sorted(enumerate(visits, 1), key=lambda x: x[1].arrival):
        start = max(visit.arrival, desks[0])
        finish = start + visit.intake
        heapq.heapreplace(desks, finish)
        transfers.append((finish, number, start, visit))
    result = []
    for finish, number, start, visit in sorted(transfers):
        enter = max(finish, ready[0])
        leave = enter + visit.observation
        heapq.heapreplace(ready, leave + TURNOVER)
        result.append(Event(number, visit.arrival, start, finish, enter, leave, leave + TURNOVER))
    return result


def long_waits(events, cutoff=60):
    """Count visits with total waiting strictly greater than the cutoff."""
    return sum((e.intake_start - e.arrival) + (e.bay_start - e.intake_end) > cutoff
               for e in events)


def measures(events):
    """Day-level endpoints. On a day without demand all totals and waits are zero."""
    n = len(events)
    desk_wait = math.fsum(e.intake_start - e.arrival for e in events)
    intake = desk_wait / max(1, n)
    bay_wait = math.fsum(e.bay_start - e.intake_end for e in events)
    bay = bay_wait / max(1, n)
    done = sum(e.departure <= CLOSE for e in events)
    end = max((e.bay_ready for e in events), default=0)
    return dict(visits=n, intake_min=intake, bay_min=bay, total_min=intake + bay,
                departed_by_close=done, remaining=n - done, overrun_min=max(0, end - CLOSE),
                person_min=desk_wait + bay_wait)


def paired(days_a, days_b):
    """Difference of daily mean waits, A minus B. Pair before taking variance."""
    if len(days_a) != len(days_b) or len(days_a) < 2:
        raise ValueError("Need at least two matched days")
    delta = [a["total_min"] - b["total_min"] for a, b in zip(days_a, days_b)]
    effect = statistics.mean(delta)
    mcse = statistics.stdev(delta) / math.sqrt(len(delta))
    lower = sum(d < -1e-6 for d in delta)
    higher = sum(d > 1e-6 for d in delta)
    return dict(difference_min=effect, mcse_min=mcse,
                lower_min=effect - 1.96 * mcse, upper_min=effect + 1.96 * mcse,
                better_days=lower, tied_days=len(delta)-lower-higher, worse_days=higher)


def requests(day, seed, demand, scale):
    """Overlapping demand streams for paired comparisons."""
    stream = seed + (day - 1) * 2
    visits = generate(random.Random(stream), 1)
    if demand == "surge":
        visits += generate(random.Random(stream + 1), 0.25)
    return [v._replace(observation=v.observation * scale) for v in visits]


def experiment(days=DAYS, seed=SEED, stay_scale=1):
    daily, summary, contrasts, trace = [], [], [], []
    for demand in ("usual", "surge"):
        by_policy = {key: [] for key in POLICIES}
        for day in range(1, days + 1):
            visits = requests(day, seed, demand, stay_scale)
            for policy, (stations, bays) in POLICIES.items():
                events = simulate(visits, stations, bays)
                row = measures(events)
                by_policy[policy].append(row)
                daily.append(dict(demand=demand, day=day, policy=policy, **row))
                if day == 1:
                    trace.extend(dict(demand=demand, policy=policy, **e._asdict()) for e in events)
        for policy, rows in by_policy.items():
            means = {k: statistics.mean(r[k] for r in rows) for k in rows[0]}
            summary.append(dict(demand=demand, policy=policy, days=days, seed=seed, **means))
        for a, b in (("intake", "current"), ("bay", "current"),
                     ("both", "current"), ("bay", "intake")):
            contrasts.append(dict(demand=demand, policy=a, comparator=b, days=days,
                                  **paired(by_policy[a], by_policy[b])))
    return {"summary": summary, "paired": contrasts, "daily": daily, "day_one": trace}


def frontier(days=DAYS, seed=SEED, scales=range(50, 101, 5)):
    """Hold all random draws fixed while moving between the two case mixes."""
    rows = []
    for demand in ("usual", "surge"):
        for pct in scales:
            scale = pct / 100
            by_policy = {"bay": [], "intake": []}
            counts = {"bay": 0, "intake": 0}
            n = 0
            for day in range(1, days + 1):
                visits = requests(day, seed, demand, scale)
                n += len(visits)
                for policy, records in by_policy.items():
                    events = simulate(visits, *POLICIES[policy])
                    records.append(measures(events))
                    counts[policy] += long_waits(events)
            row = dict(demand=demand, stay_pct=pct, days=days, visits=n)
            for policy, records in by_policy.items():
                row[policy + "_min"] = statistics.mean(r["total_min"] for r in records)
                row[policy + "_long"] = counts[policy]
                row[policy + "_long_pct"] = 100 * counts[policy] / n if n else ""
            row.update(paired(by_policy["bay"], by_policy["intake"]))
            rows.append(row)
    return rows


def reference(days=DAYS, seed=SEED):
    """Keep the main tables and a focused comparison for the case-mix sensitivity."""
    base = experiment(days, seed)
    base["visits"] = [dict(visit=i, arrival=v.arrival, intake=v.intake, observation=v.observation)
                      for i, v in enumerate(requests(1, seed, "usual", 1), 1)]
    sensitivity = []
    for scale, tables in ((1, base), (0.5, experiment(days, seed, 0.5))):
        for contrast in tables["paired"]:
            if contrast["comparator"] == "intake":
                waits = {r["policy"] + "_total_min": r["total_min"] for r in tables["summary"]
                         if r["demand"] == contrast["demand"]}
                sensitivity.append(dict(stay_scale=scale, **waits, **contrast))
    base["case_mix"] = sensitivity
    base["frontier"] = frontier(days, seed)
    if (days, seed) == (DAYS, SEED):
        base["recheck"] = frontier(1000, 90000, (75, 80, 85))
    return base


def save(folder, tables):
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (folder / (name + ".csv")).open("w", newline="", encoding="utf-8") as file:
            out = csv.DictWriter(file, fieldnames=rows[0].keys(), lineterminator="\n")
            out.writeheader()
            for row in rows:
                out.writerow({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=DAYS, help="paired replications per demand level")
    parser.add_argument("--seed", type=int, default=SEED, help="nonnegative first stream seed")
    parser.add_argument("--output", type=Path, default=ROOT / "results", help="output directory for generated CSVs")
    args = parser.parse_args()
    if args.days < 2 or args.seed < 0:
        parser.error("Use at least two days and a nonnegative seed.")
    if ((args.days, args.seed) != (DAYS, SEED) and
            args.output.resolve() == (ROOT / "results").resolve()):
        parser.error("For a new experiment use --output with a separate folder.")
    tables = reference(args.days, args.seed)
    save(args.output, tables)
    print("SYNTHETIC   Minutes waiting per visit, averaged over simulated days")
    print("Demand   Policy     Intake       Bay     Total    Visits still present at close")
    for row in tables["summary"]:
        print("{demand:8s} {policy:8s} {intake_min:8.2f}  {bay_min:8.2f}  "
              "{total_min:8.2f}  {remaining:8.2f}".format(**row))


if __name__ == "__main__":
    main()
