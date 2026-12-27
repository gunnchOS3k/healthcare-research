"""HW-02. Equal scheduled budgets with separated fictional task streams."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEPTS = ("West", "East")
RATES = {"RN": 40, "PCT": 20}
HOURS = range(1, 13)
BUDGET = 1040
CAPACITY = 4


def read(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != fields:
            raise ValueError("Unexpected columns in " + str(path))
        rows = list(reader)
    if any(None in r or None in r.values() for r in rows):
        raise ValueError("Missing or unexpected cells")
    return rows


def read_days(path):
    records = read(path, ["department", "day", "hour", *RATES])
    index = {}
    for row in records:
        key = row["department"], int(row["day"]), int(row["hour"])
        if key in index:
            raise ValueError("Duplicate hour")
        index[key] = {role: int(row[role]) for role in RATES}
        if min(index[key].values()) < 0:
            raise ValueError("Negative demand")
    if set(index) != set(product(DEPTS, range(1, 15), HOURS)):
        raise ValueError("Expected 14 complete 12-hour days in each department")
    return index


def staffing(blocks):
    """Everyone has one core worker per role each hour, plus four-hour blocks."""
    if any(start < 1 or start > 9 for start in blocks):
        raise ValueError("Four-hour blocks must fit the day")
    return [1 + sum(start <= h < start+4 for start in blocks) for h in HOURS]


def read_plans(path):
    plans = {}
    for row in read(path, ["roster", "rn_blocks", "pct_blocks"]):
        name = row["roster"].strip()
        if not name or name in plans:
            raise ValueError("Missing or duplicate roster")
        plan = {role: staffing([int(s) for s in row[role.lower()+"_blocks"].split()])
                for role in RATES}
        if sum(RATES[r] * sum(plan[r]) for r in RATES) != BUDGET:
            raise ValueError("Every roster must match the scheduled budget")
        plans[name] = plan
    if not plans:
        raise ValueError("No schedules")
    return plans


def simulate(arrivals, workers, role):
    """Each task consumes one of four slots. Wait counts only whole blocks deferred."""
    if not arrivals or len(arrivals) != len(workers) or min(arrivals) < 0 or min(workers) < 0:
        raise ValueError("Invalid demand or coverage")
    q, trace = 0, []
    for h, (new, staff) in enumerate(zip(arrivals, workers), 1):
        capacity = CAPACITY * staff
        done = min(q + new, capacity)
        start = q
        q += new - done
        trace.append(dict(hour=h, new=new, staff=staff, slots=capacity, entering=start,
                          done=done, waiting=q, uncovered=max(0, new-capacity)))
    closing = q
    waiting = sum(r["waiting"] for r in trace)
    overtime = 0
    while q:
        q = max(0, q-CAPACITY)
        overtime += 1
        waiting += q
    return trace, dict(arrivals=sum(arrivals), completed=sum(arrivals)-closing,
                       closing=closing, wait_hours=waiting,
                       gap_hours=F(sum(r["uncovered"] for r in trace), CAPACITY),
                       scheduled_usd=RATES[role]*sum(workers), overtime_hours=overtime,
                       overtime_usd=F(3, 2)*RATES[role]*overtime)


def summarize(rows):
    def total(field):
        return sum(r[field] for r in rows)
    days = len({r["day"] for r in rows})
    n = total("arrivals")
    sums = {k: F(total(k), days) for k in ("arrivals", "completed", "closing", "gap_hours",
                                          "scheduled_usd", "overtime_hours", "overtime_usd")}
    return dict(days=days, **sums, mean_wait_min=F(60 * total("wait_hours"), n) if n else "",
                done_pct=F(100 * total("completed"), n) if n else "",
                total_usd=sums["scheduled_usd"]+sums["overtime_usd"])


def experiment(days, plans):
    daily, summary, coverage, samples = [], [], [], []
    for department, scenario, (name, plan) in product(DEPTS, ("base", "late wave"), plans.items()):
        label = dict(department=department, scenario=scenario, roster=name)
        bundle = []
        for role in RATES:
            records, traces = [], []
            for day in range(1, 15):
                arrivals = [days[department, day, h][role] +
                            (2 if scenario == "late wave" and h >= 11 else 0) for h in HOURS]
                trace, result = simulate(arrivals, plan[role], role)
                records.append(dict(**label, day=day, role=role, **result))
                traces.append(trace)
                if day == 1:
                    samples.extend(dict(**label, day=day, role=role, **x) for x in trace)
            daily.extend(records)
            bundle.extend(records)
            summary.append(dict(**label, role=role, **summarize(records)))
            for h, rows in enumerate(zip(*traces), 1):
                coverage.append(dict(**label, role=role, hour=h, staff=rows[0]["staff"],
                                     slots=rows[0]["slots"],
                                     mean_new=F(sum(r["new"] for r in rows), 14),
                                     mean_gap_hours=F(sum(r["uncovered"] for r in rows), 14*CAPACITY),
                                     mean_waiting=F(sum(r["waiting"] for r in rows), 14)))
        summary.append(dict(**label, role="both", **summarize(bundle)))
    return {"daily": daily, "day_one": samples, "coverage": coverage, "summary": summary}


def write(tables, directory):
    directory.mkdir(exist_ok=True, parents=True)
    for name, rows in tables.items():
        with (directory / (name + ".csv")).open("w", encoding="utf8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({key: f"{float(v):.6f}" if isinstance(v, F) else v
                                 for key, v in row.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    options = parser.parse_args()
    tables = experiment(read_days(options.input_dir/"arrivals.csv"),
                        read_plans(options.input_dir/"rosters.csv"))
    write(tables, options.output)
    print("Synthetic department, demand, schedule, wait (min), daily overtime ($)")
    for r in tables["summary"]:
        if r["role"] == "both":
            wait = round(float(r["mean_wait_min"]), 2) if r["mean_wait_min"] != "" else "N/A"
            print(r["department"], r["scenario"], r["roster"], wait, round(float(r["overtime_usd"]), 2))
