"""FS-04 independent energy and capital ledger. Standard library only."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from display import render

HERE = Path(__file__).resolve().parent
RAW = HERE / "../../energy/FS-04/inputs/lighting.csv"
PATHS = tuple(product((1, 2), repeat=2))
RULES = ("nominal", "floor", "regret")
FIELDS = ("before_kWh", "after_kWh", "saved_kWh", "before_cents", "after_cents",
          "avoided_cents", "all_live_saved_kWh", "deferred_kWh")


def whole(n, d):
    value, rem = divmod(n, d)
    if rem:
        raise ValueError("Fractional fixture quantity. Reassess unit precision.")
    return value


def inputs():
    for line in (HERE / "freeze.sha256").read_text().splitlines():
        expected, name = line.split("  ", 1)
        if sha256((HERE / name).read_bytes()).hexdigest() != expected:
            raise ValueError("Frozen file changed " + name)
    with RAW.open() as stream:
        data = [{k: v if k == "area" else int(v) for k, v in row.items()}
                for row in csv.DictReader(stream)]
    if [r["id"] for r in data] != [1, 2, 4, 8, 16]:
        raise ValueError("ID encoding changed")
    return data


def area_row(job, g, e, order, spacing):
    lamps, old, new = (job[k] for k in ("lamps", "old_W", "new_W"))
    hours = whole(job["hours"], {"garage": g, "entry": e}.get(job["area"], 1))
    chosen = job["id"] in order
    position = order.index(job["id"]) + 1 if chosen else 0
    active = max(0, 4 - (position - 1) * spacing) if chosen else 0
    before = whole(lamps * old * hours, 1000)
    after = whole(lamps * ((4 - active) * old + active * new) * hours, 4000)
    full = whole(lamps * hours * (old - new), 1000) if chosen else 0
    saving = before - after
    if saving * 4 != full * active:
        raise ValueError("Energy imbalance")
    return dict(area=job["area"], id=job["id"], position=position, active_quarters=active,
                lamps=lamps, old_W=old, new_W=new, hours=hours,
                job_capital=job["capital"] if chosen else 0,
                before_kWh=before, after_kWh=after, saved_kWh=saving,
                before_cents=before*15, after_cents=after*15, avoided_cents=saving*15,
                all_live_saved_kWh=full, deferred_kWh=full-saving)


def make_profiles(data, spacing):
    options = {}
    for mask in range(32):
        group = [r["id"] for r in data if r["id"] & mask]
        options[mask] = {}
        for seq in permutations(group):
            profiles = {}
            for g, e in PATHS:
                lines = [area_row(j, g, e, seq, spacing) for j in data]
                totals = {k: sum(line[k] for line in lines) for k in FIELDS}
                profiles[g, e] = (totals, lines)
            options[mask][seq] = profiles
    return options


def order_name(seq):
    return " ".join(map(str, seq))


def calculate():
    data = inputs()
    tables = defaultdict(list)
    ledgers = set()
    for spacing in range(3):
        options = make_profiles(data, spacing)

        def get_budget(path, seq):
            mask = sum(seq)
            totals, lines = options[mask][seq][path]
            budget = f"S{spacing}G{path[0]}E{path[1]}-" + (".".join(map(str, seq)) or "0")
            if budget not in ledgers:
                ledgers.add(budget)
                tables["areas"].extend(dict(budget=budget, spacing=spacing,
                                             garage=path[0], entry=path[1], mask=mask,
                                             sequence=order_name(seq), **line) for line in lines)
            return dict(budget=budget, **totals)

        for cap, fee in product((3500, 6500, 9500), (0, 500, 1000)):
            keys = dict(cap=cap, fee=fee, spacing=spacing)
            costs = {}
            for m in options:
                jobs = [j for j in data if j["id"] & m]
                base = sum(j["capital"] for j in jobs)
                shared = fee if len(jobs) >= 2 else 0
                cost = base + shared
                costs[m] = dict(areas=" ".join(j["area"] for j in jobs),
                                base_capital=base, charged_fee=shared, capital=cost,
                                headroom=cap-cost, feasible=int(cost <= cap))
            eligible = [m for m in costs if costs[m]["feasible"]]
            benchmark = {}
            for path in PATHS:
                known = dict(keys, garage=path[0], entry=path[1])
                rows = []
                for m, choices in options.items():
                    seq = min(choices, key=lambda s: (-choices[s][path][0]["saved_kWh"], s))
                    rows.append(dict(**known, rank="", ties="", mask=m, sequence=order_name(seq),
                                     **costs[m], **get_budget(path, seq)))
                rows.sort(key=lambda r: (-r["feasible"], -r["saved_kWh"], r["capital"], r["mask"]))
                ties = Counter(r["saved_kWh"] for r in rows if r["feasible"])
                for index, row in enumerate(rows, 1):
                    if row["feasible"]:
                        row.update(rank=index, ties=ties[row["saved_kWh"]])
                benchmark[path] = rows[0]
                tables["ranked"].extend(rows)

            for rule in RULES:
                key = dict(keys, rule=rule)
                selected = {}
                for m in eligible:
                    orders = []
                    for seq, outcomes in options[m].items():
                        savings = {p: outcomes[p][0]["saved_kWh"] for p in PATHS}
                        loss = max(benchmark[p]["saved_kWh"] - savings[p] for p in PATHS)
                        nom, low = savings[1, 1], min(savings.values())
                        score = {"nominal": -nom, "floor": -low, "regret": loss}[rule]
                        orders.append((score, seq, nom, low, loss))
                    selected[m] = min(orders)
                ranks = sorted(eligible, key=lambda m: (selected[m][0], costs[m]["capital"], m))
                ties = Counter(val[0] for val in selected.values())
                for rank, m in enumerate(ranks, 1):
                    score, seq, nom, low, loss = selected[m]
                    row = dict(**key, rank=rank, ties=ties[score], mask=m, sequence=order_name(seq),
                               **costs[m], nominal_kWh=nom, min_kWh=low, worst_regret=loss,
                               min_cents=15*low)
                    tables["strategies"].append(row)
                    if rank != 1:
                        continue
                    tables["decisions"].append(row)
                    for path, best in benchmark.items():
                        figures = get_budget(path, seq)
                        tables["outcomes"].append(dict(
                            **key, garage=path[0], entry=path[1], mask=m, sequence=order_name(seq),
                            **costs[m], **figures, path_best=best["mask"],
                            best_saved_kWh=best["saved_kWh"],
                            regret=best["saved_kWh"]-figures["saved_kWh"]))
    return tables


def build(dest):
    tables = calculate()
    dest.mkdir(exist_ok=False)
    for name, rows in tables.items():
        with (dest / (name + ".csv")).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    (dest / "comparison.html").write_text(render(tables), encoding="utf-8")
    with ZipFile(dest / "practice.zip", "w") as kit:
        for path in [HERE / "learn.md", RAW]:
            kit.writestr(ZipInfo(path.name, date_time=(2027, 1, 1, 0, 0, 0)), path.read_bytes())


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path, help="A new directory for the output bundle")
    build(cli.parse_args().directory)
