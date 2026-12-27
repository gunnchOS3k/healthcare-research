"""DH-01. Offline, synthetic research-telemetry quality review."""
import argparse
import csv
from itertools import product
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATTERNS = ("clean", "scattered", "burst", "partial", "mixed")
MINUTES = 60
CHECK = 5       # Seconds of active review per expected minute
EXTRA = 25      # Extra seconds to document each held minute
LIMIT = 180     # Illustrative administrative delay target, seconds


def load_example(path):
    """Validate the short teaching trace. A zero measurement is valid."""
    counts = []
    with path.open(encoding="utf-8", newline="") as source:
        for minute, row in enumerate(csv.DictReader(source), 1):
            expected = int(row["expected_packets"])
            received = int(row["received_packets"])
            value = row["mean_abs_gyro_dps"]
            if (int(row["end_min"]) != minute or expected != 60 or
                    not 0 <= received <= expected or bool(value) != bool(received)):
                raise ValueError(f"Check time, packets or reading at minute {minute}")
            if value and (not math.isfinite(float(value)) or float(value) < 0):
                raise ValueError(f"Invalid angular speed at minute {minute}")
            counts.append(received)
    if len(counts) != 12:
        raise ValueError("The short teaching trace needs exactly 12 sequential rows")
    return counts


def trace(pattern, shift):
    """Return received counts keyed by minute. Missing keys are whole-slot losses."""
    if pattern not in PATTERNS or type(shift) is not int or not 0 <= shift < MINUTES:
        raise ValueError("Unknown pattern or shift")
    scattered = set(range(1, 61, 10))
    gaps = {"scattered": scattered, "burst": set(range(1, 7)),
            "mixed": set(range(1, 7))}.get(pattern, set())
    partial = {"partial": scattered, "mixed": set(range(31, 37))}.get(pattern, set())
    return {1 + (t - 1 + shift) % MINUTES: (55 if t in partial else 60)
            for t in range(1, MINUTES + 1) if t not in gaps}


def align(received, duration=MINUTES):
    """Reconcile to an independent schedule, retaining empty windows in denominator."""
    if type(duration) is not int or duration <= 0:
        raise ValueError("Duration must be a positive minute count")
    if any(type(t) is not int or not 1 <= t <= duration or type(n) is not int or
           not 0 <= n <= 60 for t, n in received.items()):
        raise ValueError("Invalid clock position or packet count")
    return [received.get(t, 0) for t in range(1, duration + 1)]


def process(counts, threshold_pct, width_min, setup_sec, check=CHECK, extra=EXTRA):
    """One non-preemptive reviewer. All windows released at batch completion."""
    if not counts or any(type(n) is not int or not 0 <= n <= 60 for n in counts):
        raise ValueError("Need a complete schedule of counts between 0 and 60")
    if (type(threshold_pct) is not int or not 0 < threshold_pct <= 100 or
            type(width_min) is not int or width_min < 1 or
            any(type(x) is not int or x < 0 for x in (setup_sec, check, extra))):
        raise ValueError("Check threshold, batch width and seconds")
    free = 0
    log = []
    for first in range(0, len(counts), width_min):
        batch = counts[first:first + width_min]
        held = [100 * n < 60 * threshold_pct for n in batch]
        ready = (first + len(batch)) * 60
        start = max(ready, free)
        work = setup_sec + len(batch) * check + sum(held) * extra
        free = start + work
        for t, (count, hold) in enumerate(zip(batch, held), first + 1):
            log.append(dict(minute=t, packets=count, held=int(hold), ready_sec=ready,
                            start_sec=start, finish_sec=free, lag_sec=free - t * 60))
    return log


def metrics(log):
    reasons = [r["lag_sec"] for r in log if r["held"]]
    batches = {r["ready_sec"]: r["finish_sec"] - r["start_sec"] for r in log}
    return dict(reviews=len(batches), held=len(reasons), work_sec=sum(batches.values()),
                mean_lag_sec=sum(r["lag_sec"] for r in log)/len(log),
                worst_hold_sec=max(reasons, default=""),
                breaches=sum(v > LIMIT for v in reasons),
                overrun_sec=log[-1]["finish_sec"] - 60 * len(log))


def experiment():
    sessions, summary, detail = [], [], []
    for pattern, threshold, width, setup in product(PATTERNS, (90, 95), (1, 2, 4), (0, 15, 45)):
        axes = dict(pattern=pattern, threshold_pct=threshold, width_min=width, setup_sec=setup)
        group = []
        for shift in range(MINUTES):
            counts = align(trace(pattern, shift))
            log = process(counts, threshold, width, setup)
            group.append(dict(**axes, shift=shift, **metrics(log)))
            if pattern == "burst" and threshold == 95 and setup == 45 and shift == 0:
                detail.extend(dict(**axes, shift=shift, **row) for row in log)
        sessions.extend(group)
        exposure = sum(row["held"] for row in group)
        breached = sum(row["breaches"] for row in group)
        fixed = {k: group[0][k] for k in ("held", "reviews", "work_sec")}
        summary.append(dict(
            **axes, **fixed,
            mean_lag_sec=math.fsum(r["mean_lag_sec"] for r in group)/len(group),
            worst_hold_sec=max(row["worst_hold_sec"] for row in group),
            breach_pct=100 * breached / exposure if exposure else "",
            max_overrun_sec=max(r["overrun_sec"] for r in group)))
    return summary, sessions, detail


def short_trace(source):
    counts = load_example(source)
    return [dict(threshold_pct=threshold, width_min=width, **event)
            for threshold, width in product((95, 90), (1, 4))
            for event in process(counts, threshold, width, 0, check=0, extra=0)]


def save(folder, source=HERE / "windows.csv"):
    tables = [short_trace(source), *experiment()]
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in zip(("example", "summary", "sessions", "burst"), tables):
        with (folder / (name + ".csv")).open("w", encoding="utf-8", newline="") as target:
            w = csv.DictWriter(target, fieldnames=rows[0].keys(), lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k: f"{v:.4f}" if isinstance(v, float) else v for k,v in r.items()})
    return tables[1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()
    cases = save(args.output)
    print(f"Research exercise only. {len(cases)} combinations, {MINUTES} shifts each.")
    print("Six consecutive losses, 95% rule, 45 s per setup")
    for case in cases:
        if case["pattern"] == "burst" and case["threshold_pct"] == 95 and case["setup_sec"] == 45:
            print("{width_min} min | {work_sec} s active | {worst_hold_sec} s worst held lag".format(**case))
