"""HF-01. Five-year incremental cash budgets for a fictional hospital."""
import argparse
import csv
import json
from itertools import product
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
YEARS = 5
MANUAL = dict(capital=0, annual_fee=0, training=0)


def validate(inputs):
    def check(row, fields, fractions=()):
        if not isinstance(row, dict) or row.keys() != set(fields):
            raise ValueError(f"Expected fields {sorted(fields)}")
        for key, x in row.items():
            ceiling = 1 if key in fractions else 1e12
            if type(x) not in (float, int) or not 0 <= x <= ceiling:
                raise ValueError(f"{key} must be a number from 0 to {ceiling}")

    common = {"annual_coordination_tasks", "minutes_released_per_task",
              "overtime_cost_per_hour", "annual_overtime_hours", "discount_rate"}
    if inputs.keys() != common | {"options", "base", "overrides"}:
        raise ValueError("Check top-level fields against inputs.json")
    check({k: inputs[k] for k in common}, common, {"discount_rate"})
    if inputs["options"].keys() != {"subscribe", "purchase"}:
        raise ValueError("Supply one subscription and one purchase")
    for option in inputs["options"].values():
        check(option, MANUAL)
    rates = {"adoption_y1", "adoption_y2_to_y5", "conversion"}
    fields = rates | {"capital_limit", "annual_operating_limit"}
    check(inputs["base"], fields, rates)
    for key, changes in inputs["overrides"].items():
        if key == "base" or not re.fullmatch("[a-z][a-z0-9_]*", key):
            raise ValueError(f"Invalid scenario ID {key!r}")
        check({**inputs["base"], **changes}, fields, rates)


def ledger(inputs, scenario, option):
    """Generate year zero and five year-end incremental flows in constant USD."""
    costs = MANUAL if option == "manual" else inputs["options"][option]
    capacity = inputs["annual_coordination_tasks"] * inputs["minutes_released_per_task"] / 60
    for year in range(YEARS + 1):
        adoption = 0
        if year and option != "manual":
            adoption = scenario["adoption_y1" if year == 1 else "adoption_y2_to_y5"]
        hours = capacity * adoption
        avoided = min(hours * scenario["conversion"], inputs["annual_overtime_hours"])
        savings = avoided * inputs["overtime_cost_per_hour"]
        capital = costs["capital"] if year == 0 else 0
        operating = (costs["annual_fee"] if year else 0) + (costs["training"] if year == 1 else 0)
        net = savings - operating - capital
        yield dict(year=year, capital_usd=capital, operating_usd=operating,
                   hours_released=hours, overtime_hours_avoided=avoided,
                   savings_usd=savings, net_usd=net,
                   discounted_net_usd=net / (1 + inputs["discount_rate"])**year)


def threshold(inputs, scenario, option):
    """Find the smallest conversion fraction yielding a nonnegative NPV."""
    def npv(fraction):
        case = dict(scenario, conversion=fraction)
        return math.fsum(row["discounted_net_usd"] for row in ledger(inputs, case, option))

    if npv(0) >= 0:
        return 0.0
    if npv(1) < 0:
        return None
    low, high = 0.0, 1.0
    # The cap on available overtime can flatten the curve. Find its first crossing.
    for _ in range(50):
        mid = (low + high) / 2
        if npv(mid) >= 0:
            high = mid
        else:
            low = mid
    return high


def evaluate(inputs):
    validate(inputs)
    details, summary = [], []
    for name, changes in {"base": {}, **inputs["overrides"]}.items():
        scenario = {**inputs["base"], **changes}
        choices = []
        for option in ("manual", "subscribe", "purchase"):
            flows = list(ledger(inputs, scenario, option))
            details.extend(dict(scenario=name, option=option, **row) for row in flows)
            capital = scenario["capital_limit"] - flows[0]["capital_usd"]
            operating = scenario["annual_operating_limit"] - max(r["operating_usd"] for r in flows)
            minimum = None if option == "manual" else threshold(inputs, scenario, option)
            choices.append(dict(
                scenario=name, option=option, **scenario, capital_room_usd=capital,
                operating_room_usd=operating, feasible=capital >= 0 and operating >= 0,
                net_5y_usd=math.fsum(r["net_usd"] for r in flows),
                npv_usd=round(math.fsum(r["discounted_net_usd"] for r in flows), 2),
                break_even_pct=("" if option == "manual" else
                                "unreachable" if minimum is None else f"{100 * minimum:.3f}"),
            ))
        # Preserve option order on ties to the cent, starting with manual.
        winner = max((c for c in choices if c["feasible"]), key=lambda c: c["npv_usd"])
        for choice in choices:
            summary.append(dict(**choice, preferred=choice is winner))
    return summary, details


def sensitivity(inputs):
    """A05 factorial experiment. Fix grid axes independently of named overrides."""
    validate(inputs)
    grid, switches = [], []
    for uptake, capital, operating in product(
            ("expected", "slow"), (70000, 88000, 90000), (30000, 35000)):
        first, later = {"expected": (0.50, 0.80), "slow": (0.25, 0.65)}[uptake]
        axes = dict(uptake=uptake, adoption_y1=first, adoption_y2_to_y5=later,
                    capital_limit=capital, annual_operating_limit=operating)
        options = inputs["options"]
        allowed = {key: costs["capital"] <= capital and
                   costs["annual_fee"] + costs["training"] <= operating
                   for key, costs in options.items()}
        cutoff = {key: threshold(inputs, axes, key) for key in options}
        rows = []
        for pct in range(0, 101, 5):
            scenario = dict(axes, conversion=pct / 100)
            values = {"manual": 0.0}
            for name in ("subscribe", "purchase"):
                flows = ledger(inputs, scenario, name)
                values[name] = round(math.fsum(r["discounted_net_usd"] for r in flows), 2)
            best = max((k for k in values if k == "manual" or allowed[k]), key=values.get)
            rows.append(dict(**axes, conversion_pct=pct, subscribe_feasible=allowed["subscribe"],
                             purchase_feasible=allowed["purchase"],
                             subscribe_npv_usd=values["subscribe"], purchase_npv_usd=values["purchase"],
                             preferred=best, winner_npv_usd=values[best]))
        grid.extend(rows)
        winner = next((r for r in rows if r["preferred"] != "manual"), None)
        eligible = [v for k, v in cutoff.items() if allowed[k] and v is not None]
        switches.append(dict(
            **axes, affordable="|".join(k for k in ("subscribe", "purchase") if allowed[k]) or "none",
            break_even_pct=f"{100*min(eligible):.3f}" if eligible else "",
            first_positive_grid_pct=winner["conversion_pct"] if winner else "",
            first_investment=winner["preferred"] if winner else "none",
            manual_cells=sum(r["preferred"] == "manual" for r in rows),
            subscribe_cells=sum(r["preferred"] == "subscribe" for r in rows),
            purchase_cells=sum(r["preferred"] == "purchase" for r in rows)))
    return grid, switches


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.2f}" if k.endswith("_usd") or k.startswith(("hours_", "overtime_"))
                             else v for k, v in row.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=HERE / "inputs.json")
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()
    try:
        inputs = json.loads(args.inputs.read_text(encoding="utf-8"))
        summary, details = evaluate(inputs)
        grid, switches = sensitivity(inputs)
    except (OSError, ValueError, AttributeError, TypeError) as error:
        parser.error(str(error))
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "decisions.csv", summary)
    write_csv(args.output / "budget.csv", details)
    write_csv(args.output / "grid.csv", grid)
    write_csv(args.output / "switches.csv", switches)
    print(f"A05 sensitivity analysis | {len(grid)} cases in {len(switches)} budget and uptake groups")
    print("Synthetic five-year scenarios | preferred feasible option and NPV vs manual")
    for choice in summary:
        if choice["preferred"]:
            print(f'{choice["scenario"]:20} {choice["option"]:10} ${choice["npv_usd"]:,.2f}')


if __name__ == "__main__":
    main()
