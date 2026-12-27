"""RA-02. Enumerate grants and whole-month assignments for a fictional research office."""
import argparse
import csv
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRIORITIES = ("access", "operations", "workforce", "informatics", "methods")
FIELDS = ("internal_usd", "award_usd", "hours", "ready", "latest", "late_by") + PRIORITIES


def load(folder=ROOT):
    limits = json.loads((folder / "limits.json").read_text(encoding="utf-8"))
    if limits["months"] != 3 or any(not limits[k] or len(set(limits[k])) != len(limits[k])
            or any(type(v) != int or v < 0 for v in limits[k])
            for k in ("budgets_usd", "monthly_hours")):
        raise ValueError("Use a three-month horizon and distinct nonnegative integer limits")
    with (folder / "proposals.csv").open(encoding="utf-8", newline="") as f:
        projects = list(csv.DictReader(f))
    if not projects or len({p["id"] for p in projects}) != len(projects):
        raise ValueError("Require distinct proposal IDs")
    for p in projects:
        p.update({k: int(p[k]) for k in FIELDS})
        if (len(p["id"]) != 1 or p["id"] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" or
                not 1 <= p["ready"] <= p["latest"] <= limits["months"] or
                min(p["hours"], p["internal_usd"], p["award_usd"]) <= 0 or
                p["late_by"] < 0 or any(p[k] not in (0, 1) for k in PRIORITIES)):
            raise ValueError("Check proposal ID, timing, hours, cost or priority indicators")
    return sorted(projects, key=lambda p: p["id"]), limits


def options(group, delayed):
    """Every possible month per selected grant. A delayed file may miss its deadline."""
    return [range(p["ready"] + delayed * p["late_by"], p["latest"] + 1) for p in group]


def schedule(group, delayed, hours):
    """First feasible month tuple in proposal order. None means no full schedule."""
    for months in itertools.product(*options(group, delayed)):
        load_by_month = [0, 0, 0]
        for p, month in zip(group, months):
            load_by_month[month-1] += p["hours"]
        if max(load_by_month) <= hours:
            return months, load_by_month
    return None


def subsets(projects):
    for size in range(len(projects) + 1):
        yield from itertools.combinations(projects, size)


def price(group):
    return dict(plan="".join(p["id"] for p in group) or "none", grants=len(group),
                internal_usd=sum(p["internal_usd"] for p in group),
                award_usd=sum(p["award_usd"] for p in group),
                hours=sum(p["hours"] for p in group),
                priorities=sum(any(p[k] for p in group) for k in PRIORITIES))


def rank(row):
    return (-row["priorities"], -row["award_usd"], row["internal_usd"], row["plan"])


def assess(group, delayed, hours):
    """If full delivery fails, retain the largest feasible subset of that plan."""
    full = schedule(group, delayed, hours)
    if full is not None:
        kept = group
    else:
        kept = min((g for g in subsets(group) if schedule(g, delayed, hours) is not None),
                   key=lambda g: (-len(g), *rank(price(g))))
    months, loads = full if full is not None else schedule(kept, delayed, hours)
    record = price(kept)
    return dict(missed=len(group) - len(kept), retained=record["plan"],
                retained_usd=record["award_usd"], retained_priorities=record["priorities"],
                schedule=" ".join(p["id"]+str(m) for p, m in zip(kept, months)) or "none",
                m1=loads[0], m2=loads[1], m3=loads[2])


def study(projects, limits):
    plans = [(g, price(g)) for g in subsets(projects)]
    decisions, frontier, exposures = [], [], []
    for h in limits["monthly_hours"]:
        calendars = {p["plan"]: [schedule(g, delay, h) for delay in (0, 1)] for g, p in plans}
        for budget in limits["budgets_usd"]:
            funded = [(g, p) for g, p in plans if p["internal_usd"] <= budget]
            meta = dict(budget_usd=budget, monthly_hours=h)
            for delay, name in enumerate(("timely", "delayed")):
                feasible = [(g, p) for g, p in funded if calendars[p["plan"]][delay] is not None]
                pooled = [(g, p) for g, p in funded if p["hours"] <= 3*h]
                for policy, candidates in [("budget", funded), ("pooled", pooled), ("calendar", feasible)]:
                    group, pick = min(candidates, key=lambda x: rank(x[1]))
                    decisions.append(dict(**meta, files=name, policy=policy, eligible=len(candidates),
                                          **pick, **assess(group, delay, h)))
                for g, p in feasible:
                    months, hours = calendars[p["plan"]][delay]
                    frontier.append(dict(**meta, files=name, **p,
                        schedule=" ".join(x["id"] + str(m) for x, m in zip(g, months)) or "none",
                        m1=hours[0], m2=hours[1], m3=hours[2]))
            # Hold each timely choice fixed. Check every combination of exposed late files.
            flagged = [p["id"] for p in projects if p["late_by"]]
            for policy in ("budget", "pooled", "calendar"):
                winner = next(r for r in decisions[-6:] if r["files"] == "timely" and r["policy"] == policy)
                for late in subsets(flagged):
                    selected = tuple(dict(p, late_by=p["late_by"] if p["id"] in late else 0)
                                     for p in projects if p["id"] in winner["plan"])
                    exposures.append(dict(**meta, policy=policy, plan=winner["plan"],
                        late="".join(late) or "none", **assess(selected, 1, h)))
    return {"decisions": decisions, "feasible": frontier, "stress": exposures,
            "subsets": [p for _, p in plans]}


def save(folder, results):
    folder.mkdir(exist_ok=True, parents=True)
    for name, rows in results.items():
        with (folder / (name + ".csv")).open("w", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    parser.add_argument("--inputs", type=Path, default=ROOT)
    args = parser.parse_args()
    if args.inputs.resolve() != ROOT and args.output.resolve() == ROOT / "results":
        parser.error("Choose --output separately for experiments")
    results = study(*load(args.inputs))
    save(args.output, results)
    for r in results["decisions"]:
        if r["policy"] == "calendar":
            print("{budget_usd:6d} USD  {monthly_hours:3d} h/mo  {files:7s}  "
                  "{plan:8s} {priorities} priorities  {award_usd:6d} award USD  {schedule}".format(**r))
