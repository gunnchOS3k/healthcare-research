"""HQ-05. Scenario checks for a fictional discharge form workflow."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from typing import NamedTuple, Optional

ROOT = Path(__file__).resolve().parent
PHASES = ("baseline", "prompt", "revised", "followup")


class Week(NamedTuple):
    week: int
    phase: str
    eligible: int
    complete: int
    total_minutes: int
    invalid_complete: Optional[int]


def read(folder):
    rows = []
    for filename, expected in (("weeks.csv", 12), ("audit.csv", 4)):
        with (folder / filename).open(encoding="utf-8-sig", newline="") as src:
            reader = csv.DictReader(src)
            audit = filename == "audit.csv"
            if tuple(reader.fieldnames or ()) != (Week._fields if audit else Week._fields[:-1]):
                raise ValueError("Check column names and order")
            raw = list(reader)
        if len(raw) != expected:
            raise ValueError("An input file has a missing or duplicate week")
        for r in raw:
            if None in r or not all(r.values()):
                raise ValueError("Missing or extra data")
            t = len(rows) + 1
            x = Week(int(r["week"]), r["phase"], int(r["eligible"]), int(r["complete"]),
                     int(r["total_minutes"]), int(r["invalid_complete"]) if audit else None)
            if x.week != t or x.phase != PHASES[(t-1)//4]:
                raise ValueError("Check ordering and phase labels")
            if not (x.eligible > 0 and 0 <= x.complete <= x.eligible and x.total_minutes >= 0
                    and (not audit or 0 <= x.invalid_complete <= x.complete)):
                raise ValueError("Impossible form count, audit count or time")
            rows.append(x)
    return rows


def score(rows, baseline, target=95, allowance=1, lost=0, added_minutes=0):
    """Keep the denominator fixed if a filled form fails a content check."""
    n = sum(x.eligible for x in rows)
    c = sum(x.complete for x in rows)
    minutes = sum(x.total_minutes for x in rows)
    if not 0 <= lost <= c or added_minutes < 0:
        raise ValueError("Invalid sensitivity assumption")
    rate = F(100*(c-lost), n)
    mean = F(minutes, n) + added_minutes
    return dict(eligible=n, complete=c-lost, complete_pct=rate, mean_min=mean,
                change_min=mean-baseline, meets_both=rate >= target and mean-baseline <= allowance)


def report(rows, baseline):
    values = score(rows, baseline)
    invalid = adjusted = passes = ""
    if all(x.invalid_complete is not None for x in rows):
        invalid = sum(x.invalid_complete for x in rows)
        audit = score(rows, baseline, lost=invalid)
        adjusted, passes = audit["complete_pct"], audit["meets_both"]
    return dict(phase=rows[0].phase, **values, invalid_complete=invalid,
                audited_pct=adjusted, audited_meets_both=passes)


def analysis(rows):
    groups = [[r for r in rows if r.phase == p] for p in PHASES]
    base = groups[0]
    b = score(base, 0)["mean_min"]
    phases = [report(g, b) for g in groups]
    weekly = [dict(week=x.week, **report([x], b)) for x in rows]
    thresholds, omissions, sensitivity = [], [], []
    for group in groups[1:]:
        phase = group[0].phase
        for target, limit in product((90, 95, 97), (0, F(1, 2), 1, 4)):
            result = score(group, b, target, limit)
            thresholds.append(dict(phase=phase, target_pct=target, allowance_min=limit,
                                   meets_both=result["meets_both"]))
        for x in base + group:
            adjusted_b = score([r for r in base if r != x], 0)["mean_min"]
            result = score([r for r in group if r != x], adjusted_b)
            omissions.append(dict(phase=phase, omitted_week=x.week, omitted_phase=x.phase,
                                  baseline_min=adjusted_b, **result))
        for lost, quarters in product(range(6), range(5)):
            extra = F(quarters, 4)
            result = score(group, b, lost=lost, added_minutes=extra)
            sensitivity.append(dict(phase=phase, reclassified=lost, added_min=extra, **result))
    return {"weekly": weekly, "phases": phases, "thresholds": thresholds,
            "omissions": omissions, "audit_sensitivity": sensitivity}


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
    cli.add_argument("--input-dir", type=Path, default=ROOT)
    cli.add_argument("--output", type=Path, default=ROOT / "results")
    args = cli.parse_args()
    results = analysis(read(args.input_dir))
    write(results, args.output)
    print("Synthetic workflow. Phase, complete percent, additional minutes, passes, audited passes")
    for row in results["phases"]:
        print(row["phase"], f"{float(row['complete_pct']):.2f}",
              f"{float(row['change_min']):+.2f}", row["meets_both"],
              row["audited_meets_both"] if row["invalid_complete"] != "" else "unmeasured")
