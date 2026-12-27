"""Work in a personal copy. Run with python3 starter.py after each step."""
import json
from pathlib import Path

p = json.loads(Path(__file__).with_name("inputs.json").read_text(encoding="utf-8"))
base = p["base"]


def annual_cash(option, scenario, year):
    """Return one undiscounted incremental flow, including year zero."""
    # Step 1. Return 0 for manual. Identify the contract's prices.
    # Step 2. Handle equipment, uptake, cap, savings, training and fees.
    raise NotImplementedError


def npv(option, scenario):
    """Discount all six rows at the specified rate. Round only at the end."""
    # Step 3. Build discounted cash flows, then sum.
    raise NotImplementedError


def choose(scenario):
    """Return 'manual', 'subscribe' or 'purchase'."""
    # Step 4. Separate feasibility and value. Keep the baseline on a tie.
    raise NotImplementedError


def factorial():
    """Yield a preferred option for each of the 252 combinations in the guide."""
    # Step 5. Add the four nested loops. Use choose() for each combination.
    raise NotImplementedError


def check(label, compute, target):
    try:
        value = compute()
    except NotImplementedError:
        print(label, "is ready for your code.")
        return
    print(label, "OK" if value == target else f"review your result {value!r}")


if __name__ == "__main__":
    check("Equipment", lambda: annual_cash("subscribe", base, 0), -5000)
    check("First year", lambda: annual_cash("subscribe", base, 1), -9250)
    check("Later year", lambda: annual_cash("subscribe", base, 4), 9600)
    check("Five years", lambda: round(npv("subscribe", base), 2), 18610.60)
    check("Base choice", lambda: choose(base), "subscribe")
    check("No savings", lambda: choose(dict(base, conversion=0)), "manual")
    check("Capital relief", lambda: choose(dict(base, capital_limit=88000)), "purchase")
    check("Grid", lambda: len(list(factorial())), 252)
    check("Grid tally", lambda: list(factorial()).count("manual"), 149)
