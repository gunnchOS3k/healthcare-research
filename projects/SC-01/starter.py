"""SC-01. Keep a copy beside inputs.json. Complete each function in order."""
from pathlib import Path
import json
import random

p = json.loads(Path(__file__).with_name("inputs.json").read_text(encoding="utf8"))


def lot_cost(mode):
    # Price a whole lot in dollars. Options are single or split.
    raise NotImplementedError("price the lot")


def draw(run_number):
    rng = random.Random(p["seed"] + run_number - 1)
    # Return (demand, late_A, independent_late_B) tuples in day order.
    raise NotImplementedError("generate the daily draw table")


def one_run(path, point, mode, shock, budget):
    # Use a receipt calendar and return demand, lost units, shortage days, spend.
    # Preserve the outstanding pipeline in inventory position.
    raise NotImplementedError("build the inventory ledger")


def summary(point, mode, shock, budget):
    # Replay all runs and return pooled fill percentage, mean shortage days.
    raise NotImplementedError("aggregate matched runs")


def practice():
    assert (lot_cost("single"),lot_cost("split")) == (400,420)
    print("Prices match")
    records=draw(1)
    assert [r[0] for r in records[:4]] == [19,22,20,14]
    print("Draws match")
    assert one_run(records,30,"single","independent",11000)==(1174,340,23,7600)
    print("First trajectory matches")
    fill,days = summary(110,"single","shared",12000)
    assert abs(fill-99.47573186)<1e-5 and abs(days-.76)<1e-5
    print("Now add the full grid, cost measures, paired intervals and decision rules.")


if __name__ == "__main__":
    try:
        practice()
    except NotImplementedError as e:
        print("Next step:",e)
