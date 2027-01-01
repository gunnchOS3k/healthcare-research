"""F03. Frozen, finite comparisons of local clocks and document editions."""
import argparse
import csv
from datetime import date
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
DATA = HERE / "inputs"
CROSS = HERE.parent / "crosswalk"
OLD = HERE.parents[1]
ACTORS = OLD / "comparison/GH-01/inputs/routes.csv"
FIELDS = ("route", "fallback", "organizer", "review", "funding")


def read(file):
    with file.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify():
    lines = (HERE / "freeze.sha256").read_text().splitlines()
    if len(lines) != 13:
        raise ValueError("Incomplete protocol manifest")
    for line in lines:
        fingerprint, name = line.split("  ", 1)
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != fingerprint:
            raise ValueError("Inputs have changed: " + name)


def controls():
    """Recode actor and document support by lookup independently of prior scripts."""
    mapped = {"US-B": ("Medicare", "practice", "clinic"),
              "FI-county": ("state", "county", "clinic")}
    actor_rows = []
    for item in read(ACTORS):
        observed = tuple(item[k] for k in ("financing", "organizer", "schedule"))
        for label, mapping in [("base", mapped),
                               ("include capital", dict(mapped, **{"FI-capital": ("state", "city", "clinic")}))]:
            expected = mapping.get(item["system"])
            flags = [int(a != b) for a, b in zip(observed, expected or observed)]
            actor_rows.append(dict(zip(
                ("setting", "mismatches", "unresolved", "financing_gap", "organizer_gap", "desk_gap"),
                [item["case"] + " " + label, sum(flags), int(expected is None)] + flags)))
    records = read(CROSS / "scope.csv")
    levels = ["direct", "process", "context"]
    ids = sorted({r["document"] for r in records})
    overview, detail = [], []
    for rank, gate in enumerate(["strict", "process", "broad"]):
        for omit in ["none", *ids, "VA", "Helsinki"]:
            active = {}
            for r in records:
                if omit in (r["site"], r["document"]) or levels.index(r["level"]) > rank:
                    continue
                key = r["field"], r["site"]
                active.setdefault(key, {})[r["document"]] = r["level"]
            section = []
            for field in FIELDS:
                va, hel = [active.get((field, side), {}) for side in ("VA", "Helsinki")]
                paired = bool(va) and bool(hel)
                weaker = paired and any("direct" not in dx.values() for dx in (va, hel))
                section.append(dict(gate=gate, omit=omit, field=field, VA=" ".join(sorted(va)),
                                    Helsinki=" ".join(sorted(hel)), paired=int(paired),
                                    one_side=int(bool(va) ^ bool(hel)), weaker=int(weaker)))
            detail.extend(section)
            overview.append(dict(gate=gate, omit=omit,
                                 **{k: sum(row[k] for row in section) for k in ("paired", "one_side", "weaker")}))
    result = []
    for location, rows in [
        (OLD / "comparison/results/GH-01.csv", actor_rows),
        (OLD / "labs/GH-01/comparison.csv", actor_rows),
        (CROSS / "results/GH-01.csv", overview),
        (CROSS / "results/support.csv", detail),
    ]:
        observed = read(location)
        if observed != [{k: str(v) for k, v in row.items()} for row in rows]:
            raise ValueError("Earlier record mismatch: " + location.name)
        result.append(dict(control=location.relative_to(OLD).as_posix(), matched_rows=len(rows)))
    return result


def wait(start, desk, extra=0):
    """Integer minutes to an opening, including points in the preceding week."""
    for day in range(start // 1440, start // 1440 + 8):
        hours = desk[day % 7]
        if hours is None:
            continue
        opening, closing = hours
        if start < day * 1440 + closing + extra:
            return max(0, day * 1440 + opening - start)
    raise ValueError("No desk opening in the weekly schedule")


def one_side(side, delay, notice, lag, benchmark):
    lead = notice - delay if delay is not None else None
    posted = lead - lag if lead is not None else None
    return {side + "_" + key: value for key, value in [
        ("wait", delay), ("lead", lead), ("after", posted),
        ("start_ok", int(lead >= benchmark) if lead is not None else None),
        ("after_ok", int(posted >= benchmark) if posted is not None else None)]}


def weekdays(plan):
    table = read(DATA / "desk.csv")
    days = [x["weekday"] for x in table]
    desk = [(int(x["opens_min"]), int(x["closes_min"])) if x["opens_min"] else None for x in table]
    groups, week, closing = [], [], []
    clocks = [(route, va) for route, options in plan["hours"].items() for va in options]
    target = plan["benchmark_min"]
    for notice, (route, va), lag in product(plan["notice_min"], clocks, plan["lag_min"]):
        keys = dict(notice_min=notice, route=route, lag_min=lag, va_hours=va)
        block = []
        for weekday in plan["visits"]:
            start = days.index(weekday) * 1440 + plan["visit_min"] - notice
            setting = dict(weekday=weekday, **keys)
            delays = {"hel": None, "va": None}
            if route == "online":
                delays = {"hel": 0, "va": 0}
            elif route == "phone":
                delays["hel"] = wait(start, desk)
                delays["va"] = {"matched": delays["hel"], "continuous": 0, "unknown": None}[va]
            elif route != "assisted":
                raise ValueError(route)
            record = dict(setting)
            for side, delay in delays.items():
                record.update(one_side(side, delay, notice, lag, target))
            record["paired"] = int(None not in delays.values())
            record["discordant"] = (int(record["hel_after_ok"] != record["va_after_ok"])
                                    if record["paired"] else None)
            block.append(record)
            if route == "phone":
                extended = wait(start, desk, 1)
                change = dict(setting)
                for side, delay in delays.items():
                    alt = extended if side == "hel" or va == "matched" else delay
                    info = one_side(side, alt, notice, lag, target)
                    change[side + "_gain_min"] = delay - alt if delay is not None else None
                    for label in ("start", "after"):
                        field = side + "_" + label + "_ok"
                        change[side + "_" + label + "_flip"] = (
                            info[field] - record[field] if delay is not None else None)
                closing.append(change)
        week.extend(block)
        total = dict(**keys, weekdays=len(block), paired_days=sum(r["paired"] for r in block))
        for col in ("hel_start_ok", "va_start_ok", "hel_after_ok", "va_after_ok", "discordant"):
            known = [r[col] for r in block if r[col] is not None]
            total[col] = sum(known) if known else None
        groups.append(total)
    return groups, week, closing


def schedule(versions, day):
    eligible = [v for v in versions if date.fromisoformat(v["starts"]) <= day]
    if not eligible:
        raise ValueError("No earlier schedule")
    return int(max(eligible, key=lambda x: x["starts"])["amount_cents"])


def editions(plan):
    versions = read(DATA / "editions.csv")
    first, second = versions
    indexed = int(first["amount_cents"]) * (10000 + int(second["index_bp"]))
    step = int(second["round_cents"])
    rounded = ((indexed + step * 5000) // (step * 10000)) * step
    if rounded != int(second["amount_cents"]):
        raise ValueError("Index fails to reconcile")
    displays, events = [], []
    for day in plan["index_days"]:
        effective = schedule(versions, date.fromisoformat(day))
        pages = [(x["page"], int(x["amount_cents"])) for x in read(DATA / "displays.csv")]
        for source, amount in [*pages, ("schedule", effective)]:
            displays.append(dict(index_day=day, source=source, tagged_cents=amount,
                                 effective_cents=effective, difference_cents=amount-effective))
    dates = [date.fromisoformat(x["hypothetical_day"]) for x in read(DATA / "dates.csv")]
    if dates != sorted(set(dates)):
        raise ValueError("Expected unique ordered dates")
    fields = ["booking", "attempt", "visit", "invoice"]
    for days in combinations(dates, 4):
        values = [schedule(versions, d) for d in days]
        record = dict(zip(fields, days))
        record.update({k + "_cents": v for k, v in zip(fields, values)})
        record.update(low=min(values), high=max(values), distinct=len(set(values)),
                      sensitive=int(min(values) != max(values)))
        for i in range(3):
            record[fields[i] + "_to_" + fields[i+1]] = int(values[i] != values[i+1])
        events.append(record)
    return displays, events


def practice(destination):
    """Include supplied inputs, guide and protocol only. No results or check code."""
    files = {"START.md": HERE / "learn.md", "design.md": HERE / "design.md",
             "cards.md": HERE / "cards.md", "decision.md": HERE / "decision.md",
             "controls/routes.csv": ACTORS, "controls/scope.csv": CROSS / "scope.csv"}
    for path in DATA.iterdir():
        if path.suffix in (".csv", ".json"):
            files["inputs/" + path.name] = path
    with zipfile.ZipFile(destination, "x") as kit:
        for name, path in sorted(files.items()):
            info = zipfile.ZipInfo(name, (2027, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            kit.writestr(info, path.read_bytes())


def build(output):
    verify()
    prior = controls()
    plan = json.loads((DATA / "plan.json").read_text())
    groups, week, closing = weekdays(plan)
    displays, events = editions(plan)
    output.mkdir()
    for name, rows in [("controls", prior), ("F03", groups), ("week", week), ("closing", closing),
                       ("displays", displays), ("events", events)]:
        with (output / (name + ".csv")).open("x", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, help="new directory")
    parser.add_argument("--kit", type=Path, help="new ZIP path")
    args = parser.parse_args()
    build(args.output)
    if args.kit:
        practice(args.kit)
