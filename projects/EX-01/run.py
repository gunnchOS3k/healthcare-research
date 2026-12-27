"""EX-01. Replay a hospital day with either parallel or staff-limited bay resets."""
import argparse
import csv
import json
import math
from collections import defaultdict
from heapq import heappop, heappush
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent
ROLES = ("intake", "bay", "reset")
PLANS = ("base", *ROLES)


def load(folder=ROOT):
    config = json.loads((folder / "assumptions.json").read_text(encoding="utf-8"))
    days = defaultdict(list)
    with (folder / "arrivals.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = (r["demand"], int(r["day"]))
            v = dict(visit=int(r["visit"]), arrival=float(r["arrival"]),
                     intake=float(r["intake"]), observation=float(r["observation"]))
            if not (v["visit"] > 0 and v["arrival"] >= 0 and v["intake"] > 0
                    and v["observation"] > 0 and all(map(math.isfinite, v.values()))):
                raise ValueError("Nonfinite values or invalid visit times")
            days[key].append(v)
    return config, days


def roster(config, plan):
    if plan not in PLANS:
        raise ValueError("Unknown capacity option")
    return {k: config["roles"][k]["count"] + int(k == plan) for k in ROLES}


def simulate(visits, counts, minutes, model):
    if model not in ("linked", "split") or min(counts.values()) < 1 or minutes <= 0:
        raise ValueError("Invalid model or capacity")
    if len({v["visit"] for v in visits}) != len(visits):
        raise ValueError("Duplicate visit within a day")
    desks = [(0, i + 1) for i in range(counts["intake"])]
    workers = [(0, i + 1) for i in range(counts["reset"])]
    # Uniform reset times preserve the order of bay availability by departure.
    bays = [(0, i + 1, None) for i in range(counts["bay"])]
    transfers = []
    for v in sorted(visits, key=lambda x: (x["arrival"], x["visit"])):
        free, desk = heappop(desks)
        start = max(free, v["arrival"])
        end = start + v["intake"]
        heappush(desks, (end, desk))
        transfers.append((end, v["visit"], desk, start, v))

    def next_bay():
        departed, bay, previous = heappop(bays)
        if previous is None:
            return 0, bay
        if model == "linked":
            free, worker = heappop(workers)
            start = max(free, departed)
            heappush(workers, (start + minutes, worker))
        else:
            start, worker = departed, "parallel"
        previous.update(worker=worker, reset_start=start, ready=start + minutes)
        return start + minutes, bay

    events = []
    for end, number, desk, start, v in sorted(transfers):
        ready, bay = next_bay()
        enter = max(end, ready)
        leave = enter + v["observation"]
        row = dict(visit=number, arrival=v["arrival"], desk=desk, intake_start=start,
                   intake_end=end, bay=bay, bay_start=enter, departure=leave,
                   wait_min=start - v["arrival"] + (enter - end))
        events.append(row)
        heappush(bays, (leave, bay, row))
    while bays:
        next_bay()  # Account for the last reset on every used bay.
    return events


def reconcile(events, counts, config, expected, minutes, model):
    """Audit resource schedules, count balance and an independent cost roll-up."""
    if sorted(r["visit"] for r in events) != sorted(expected):
        raise ValueError("Visit imbalance")
    slots = defaultdict(list)
    timeline = []
    end = config["planned_end_min"]
    for r in events:
        if not (r["arrival"] <= r["intake_start"] < r["intake_end"] <= r["bay_start"]
                < r["departure"] <= r["reset_start"] < r["ready"] and
                math.isclose(r["ready"] - r["reset_start"], minutes)):
            raise ValueError("Invalid chronology or reset duration")
        for role, key, start, stop in (("intake", "desk", "intake_start", "intake_end"),
                                       ("bay", "bay", "bay_start", "ready"),
                                       ("reset", "worker", "reset_start", "ready")):
            if role == "reset" and model == "split":
                continue
            if not 1 <= r[key] <= counts[role]:
                raise ValueError("Unrostered worker or bay")
            slots[role, r[key]].append((r[start], r[stop]))
        timeline.extend([(r["reset_start"], 1), (r["ready"], -1)])
    for intervals in slots.values():
        intervals.sort()
        if any(a[1] > b[0] for a, b in zip(intervals, intervals[1:])):
            raise ValueError("Overlapping assignment")
    active = peak = 0
    for _, change in sorted(timeline):  # release before reuse on ties
        active += change
        peak = max(active, peak)
    done = sum(r["departure"] <= end for r in events)
    remaining = sum(r["departure"] > end for r in events)
    payroll = sum(config["roles"][k]["shift_usd"] * counts[k] for k in ROLES)
    # Price a separate list of shifts and completed events. No wage per visit.
    shifts = [config["roles"][k]["shift_usd"] for k in counts for _ in range(counts[k])]
    total = sum(shifts) + sum(config["kit_usd"] for _ in events)
    return dict(visits=len(events), done=done, remaining=remaining,
                wait_min=mean(r["wait_min"] for r in events) if events else 0.0,
                overrun_min=max([0] + [r["ready"] - end for r in events]),
                peak_resets=peak, short_day=int(peak > counts["reset"]),
                payroll_usd=payroll, tracked_usd=total,
                visit_gap=len(expected) - done - remaining,
                cost_gap_usd=total - payroll - len(expected) * config["kit_usd"])


def experiment(config, days):
    output = dict(summary=[], decisions=[], daily=[], ledger=[])
    durations = config["reset_minutes"]
    if not durations or len(set(durations)) != len(durations):
        raise ValueError("Supply distinct reset durations")
    trace_minutes = 15 if 15 in durations else durations[0]
    for demand in sorted({d for d, _ in days}, reverse=True):
        sample = sorted((i, v) for (d, i), v in days.items() if d == demand)
        if len(sample) < 2:
            raise ValueError("Need at least two days per demand level")
        for minutes in config["reset_minutes"]:
            case = dict(demand=demand, reset_min=minutes)
            choices, linked = {}, {}
            for model in ("split", "linked"):
                eligible = []
                for plan in PLANS:
                    counts = roster(config, plan)
                    meta = dict(**case, model=model, plan=plan)
                    rows = []
                    for day, visits in sample:
                        events = simulate(visits, counts, minutes, model)
                        audit = reconcile(events, counts, config, [v["visit"] for v in visits], minutes, model)
                        if audit["visit_gap"] or audit["cost_gap_usd"]:
                            raise ValueError("Reconciliation failed")
                        rows.append(audit)
                        output["daily"].append(dict(**meta, day=day, **audit))
                        if day == sample[0][0] and minutes == trace_minutes and plan in ("bay", "reset"):
                            output["ledger"].extend(dict(**meta, day=day, **r) for r in events)
                    if model == "linked":
                        linked[plan] = rows
                    averages = {k: mean(r[k] for r in rows) for k in
                                ("wait_min", "remaining", "overrun_min", "tracked_usd")}
                    payroll = rows[0]["payroll_usd"]
                    allowed = payroll <= config["payroll_cap_usd"]
                    if allowed:
                        eligible.append((averages["wait_min"], payroll, plan))
                    output["summary"].append(dict(**meta, days=len(rows), **averages,
                        payroll_usd=payroll, eligible=int(allowed),
                        conflict_days=sum(r["short_day"] for r in rows)))
                if not eligible:
                    raise ValueError("No feasible plan under this payroll cap")
                choices[model] = min(eligible)[2]
            a, b = choices["split"], choices["linked"]
            diffs = [x["wait_min"] - y["wait_min"] for x, y in zip(linked[a], linked[b])]
            output["decisions"].append(dict(**case, split_pick=a, linked_pick=b,
                saved_min=mean(diffs), paired_se=stdev(diffs)/math.sqrt(len(diffs)),
                lower_days=sum(d > 1e-7 for d in diffs), higher_days=sum(d < -1e-7 for d in diffs)))
    return output


def save(folder, tables):
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (folder / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            for r in rows:
                writer.writerow({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in r.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    parser.add_argument("--cap", type=int, help="Alternative daily payroll ceiling in USD")
    args = parser.parse_args()
    cfg, requests = load()
    if args.cap is not None:
        if args.output.resolve() == (ROOT / "results").resolve():
            parser.error("Use --output with a new folder when changing the budget.")
        cfg["payroll_cap_usd"] = args.cap
    tables = experiment(cfg, requests)
    save(args.output, tables)
    for r in tables["decisions"]:
        print("{demand:6s} {reset_min} min   split {split_pick:6s} linked {linked_pick:6s}"
              "    linked replay difference {saved_min:.2f} min".format(**r))
