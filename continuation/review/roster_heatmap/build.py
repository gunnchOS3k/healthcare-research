"""Independently reconstruct the original hourly paths and check four frozen tables."""
import csv
import hashlib
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "../../../projects/HW-02"
RATES = {"RN": 40, "PCT": 20}
DEPTS = ("East", "West")
WAVES = ("base", "late wave")
DATES = range(1, 15)
HOURS = range(1, 13)


def indexed(name, fields):
    with (ROOT / (name + ".csv")).open(newline="") as f:
        result = {}
        for row in csv.DictReader(f):
            key = tuple(row.pop(k) for k in fields.split())
            if key in result:
                raise ValueError((name, "duplicate", key))
            result[key] = row
    return result


def compare(table, key, calculated):
    reference = table.pop(tuple(map(str, key)))
    if set(calculated) != set(reference):
        raise ValueError((key, calculated.keys(), reference.keys()))
    for field, val in calculated.items():
        s = reference[field]
        expected = format(val, ".6f") if "." in s else str(val)
        if s != expected:
            raise ValueError((key, field, s, expected))


def replay(arrivals, coverage, rate):
    trace = []
    queue = 0
    for new, workers in zip(arrivals, coverage):
        slots = 4 * workers
        entering = queue
        queue = max(0, entering + new - slots)
        trace.append(dict(new=new, staff=workers, slots=slots, entering=entering,
                          done=entering + new - queue, waiting=queue,
                          uncovered=max(0, new - slots)))
    extra = (queue + 3) // 4
    tail = sum(range(queue - 4, 0, -4))
    return trace, dict(arrivals=sum(arrivals), completed=sum(arrivals) - queue, closing=queue,
                       wait_hours=sum(h["waiting"] for h in trace) + tail,
                       gap_hours=sum(h["uncovered"] for h in trace) / 4,
                       scheduled_usd=rate * sum(coverage), overtime_hours=extra,
                       overtime_usd=extra * 3 * rate // 2)


def summary(rows):
    def total(k):
        return sum(d[k] for d in rows)
    n = total("arrivals")
    result = {k: total(k) / 14 for k in rows[0] if k != "wait_hours"}
    return dict(result, days=14, mean_wait_min=60 * total("wait_hours") / n,
                done_pct=100 * total("completed") / n,
                total_usd=(total("scheduled_usd") + total("overtime_usd")) / 14)


def collect():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, loc = line.split(maxsplit=1)
        if hashlib.sha256((HERE / loc).read_bytes()).hexdigest() != digest:
            raise ValueError("Changed input " + loc)
    inputs = indexed("arrivals", "department day hour")
    plans = indexed("rosters", "roster")
    prefix = "department scenario roster "
    checks = {k: indexed("results/" + k, prefix + tail) for k, tail in
              dict(summary="role", coverage="role hour", day_one="day role hour", daily="day role").items()}
    out = {}
    for dep, wave, (plan,) in product(DEPTS, WAVES, plans):
        row = {}
        key = dep, wave, plan
        out.setdefault(dep, {}).setdefault(wave, {})[plan] = row
        paired = []
        for role, rate in RATES.items():
            starts = list(map(int, plans[plan,][role.lower() + "_blocks"].split()))
            staff = [1 + sum(h in range(i, i + 4) for i in starts) for h in HOURS]
            paths, records = [], []
            for d in DATES:
                demand = [int(inputs[dep, str(d), str(h)][role]) + 2 * (wave == "late wave" and h > 10)
                          for h in HOURS]
                trace, daily = replay(demand, staff, rate)
                compare(checks["daily"], key + (d, role), daily)
                if d == 1:
                    for h, event in enumerate(trace, 1):
                        compare(checks["day_one"], key + (d, role, h), event)
                paths.append(trace)
                records.append(daily)
            paired.extend(records)
            row[role] = summary(records)
            compare(checks["summary"], key + (role,), row[role])
            row[role]["blocks"] = starts
            row[role]["hours"] = []
            for h, events in enumerate(zip(*paths), 1):
                avg = {k: sum(e[k] for e in events) / 14 for k in events[0]}
                compare(checks["coverage"], key + (role, h), dict(
                    staff=staff[h-1], slots=4 * staff[h-1], mean_new=avg["new"],
                    mean_gap_hours=avg["uncovered"] / 4, mean_waiting=avg["waiting"]))
                fields = "entering new slots done waiting uncovered".split()
                row[role]["hours"].append([[e[k] for k in fields] for e in (avg, *events)])
        row["both"] = summary(paired)
        compare(checks["summary"], key + ("both",), row["both"])
        if row["both"]["scheduled_usd"] != 1040:
            raise ValueError(key)
    if any(checks.values()):
        raise ValueError("Unexpected reference rows")
    return out


def generate():
    data = json.dumps(collect(), separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")
    return (HERE / "page.in").read_text(encoding="utf8").replace("@@PAYLOAD@@", data).encode()


if __name__ == "__main__":
    (HERE / "index.html").write_bytes(generate())
    print("Matched 576 coverage, 576 day-one, 672 daily and 72 summary rows.")
