"""Replay fixed fictional lists with one operating room. Python 3.9+."""
import argparse
import csv
import math
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
BUFFERS = (0, 5, 10, 15, 20, 25)
BEDS = (1, 2, 3)
WEIGHTS = (15, 60, 120)


def read_cases(path=HERE / "cases.csv"):
    days = {}
    with path.open(encoding="utf-8", newline="") as f:
        rows = csv.DictReader(f)
        for row in rows:
            day, pos, duration, recovery = (int(row[k]) for k in
                ("day", "position", "procedure_min", "recovery_min"))
            if day < 1 or pos != len(days.setdefault(day, [])) + 1 or min(duration, recovery) <= 0:
                raise ValueError("Require positive times and sequential positions starting at 1.")
            days[day].append((duration, recovery))
    if len(days) < 2:
        raise ValueError("At least two days needed for paired uncertainty.")
    return days


def rotate(cases):
    return [(p, cases[(i + 1) % len(cases)][1]) for i, (p, _) in enumerate(cases)]


def simulate(cases, beds, buffer):
    if beds < 1 or buffer < 0:
        raise ValueError("Need a bed and a nonnegative buffer.")
    ready = 0
    free = [0] * beds
    trace = []
    for i, (duration, recovery) in enumerate(cases):
        planned = i * (80 + buffer)
        start = max(ready, planned)
        state = "cutoff" if start > 410 else "late" if start - planned > 45 else "done"
        event = dict(position=i+1, planned=planned, ready_before=ready, candidate=start,
                     procedure=duration, recovery=recovery, status=state, finish="", bed="",
                     transfer="", release="", blocked="", delay="")
        if state == "done":
            finish = start + duration
            bed = free.index(min(free))
            transfer = max(finish, free[bed])
            free[bed] = transfer + recovery
            ready = transfer + 10
            event.update(finish=finish, bed=bed+1, transfer=transfer, release=free[bed],
                         blocked=transfer-finish, delay=start-planned)
        event["ready_after"] = ready
        trace.append(event)
    done = [e for e in trace if e["status"] == "done"]
    metrics = dict(scheduled=len(cases), completed=len(done),
                   late=sum(e["status"] == "late" for e in trace),
                   cutoff=sum(e["status"] == "cutoff" for e in trace),
                   cancelled=len(cases)-len(done), overtime=max(0, ready-480),
                   blocked=sum(e["blocked"] for e in done), delay=sum(e["delay"] for e in done))
    return metrics, trace


def paired(rows, base, penalty=60):
    # Paired differences of ratio estimators. Keep each day's entire list together.
    diffs = [r["overtime"] - b["overtime"] + penalty*(r["cancelled"]-b["cancelled"])
             for r, b in zip(rows, base)]
    counts = [r["scheduled"] for r in rows]
    delta = sum(diffs) / sum(counts)
    residual = [d - delta*n for d, n in zip(diffs, counts)]
    se = stdev(residual) / (math.sqrt(len(rows)) * mean(counts))
    return dict(delta60=delta, lower60=delta-1.96*se, upper60=delta+1.96*se)


def analyze(days):
    frontier, daily, example = [], [], []
    for link in ("linked", "rotated"):
        for beds in BEDS:
            for buffer in BUFFERS:
                key = dict(pairing=link, beds=beds, buffer=buffer)
                rows = []
                for day, cases in days.items():
                    row, trace = simulate(cases if link == "linked" else rotate(cases), beds, buffer)
                    rows.append(row)
                    daily.append(dict(**key, day=day, **row))
                    if day == 1:
                        example.extend(dict(**key, day=day, **e) for e in trace)
                if buffer == 0:
                    base = rows
                sums = {k: sum(r[k] for r in rows) for k in rows[0]}
                n = sums["scheduled"]
                scores = {"score"+str(w): (sums["overtime"] + w*sums["cancelled"])/n for w in WEIGHTS}
                frontier.append(dict(**key, days=len(rows), **sums, cancel_pct=100*sums["cancelled"]/n,
                     ot_per_case=sums["overtime"]/n, block_per_case=sums["blocked"]/n,
                     delay_per_done=sums["delay"]/sums["completed"], **scores, **paired(rows, base)))
    for r in frontier:
        group = [x for x in frontier if (r["pairing"], r["beds"]) == (x["pairing"], x["beds"])]
        r["efficient"] = int(not any(x["overtime"] <= r["overtime"] and x["cancelled"] <= r["cancelled"]
            and (x["overtime"], x["cancelled"]) != (r["overtime"], r["cancelled"]) for x in group))
    return dict(frontier=frontier, daily=daily, trace=example)


def export(output, tables):
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (output / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()
    export(args.output, analyze(read_cases()))
