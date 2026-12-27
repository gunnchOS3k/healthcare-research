"""SC-01. Matched synthetic supply policies with a binding procurement limit."""
import argparse
import csv
import json
import math
from pathlib import Path
import random
import statistics

HERE = Path(__file__).resolve().parent
MODES = ("single", "split")
SHOCKS = ("independent","shared")


def load(path):
    p = json.loads(path.read_text(encoding="utf8"))
    for name in ("days","runs","seed","initial_units","demand_low","demand_high","lot",
                 "normal_days","extra_days","supplier_a_usd","supplier_b_usd",
                 "holding_cents_per_unit_day"):
        if type(p[name]) is not int or p[name] <= 0:
            raise ValueError("Expected positive integer for "+name)
    if (p["lot"] % 2 or p["demand_low"] > p["demand_high"] or p["runs"] < 2 or
            p["normal_days"] >= p["days"] or not 0 <= p["delay_probability"] <= 1):
        raise ValueError("Check lot parity, demand limits, run count, horizon or probability")
    for name in ("points","budgets_usd","minimum_fill_pct"):
        values = p[name]
        if (not values or len(values) != len(set(values)) or
                any(type(v) is not int or v < 0 for v in values)):
            raise ValueError("Use distinct nonnegative whole numbers for "+name)
    if max(p["minimum_fill_pct"]) > 100:
        raise ValueError("Invalid fill target")
    return p


def stream(p, run):
    """Draw three uniforms per day regardless of subsequent purchasing decisions."""
    rng = random.Random(p["seed"] + run - 1)
    span = 1 + p["demand_high"] - p["demand_low"]
    return [(p["demand_low"] + int(span*rng.random()), rng.random() < p["delay_probability"],
             rng.random() < p["delay_probability"]) for _ in range(p["days"])]


def simulate(p, path, point, mode, shock, budget, trace=None):
    """Daily sequence: receive, serve, charge holding, review, commit a whole lot."""
    if mode not in MODES or shock not in SHOCKS:
        raise ValueError("Unknown source or shock")
    lot = p["lot"]
    b = lot//2 if mode == "split" else 0
    a = lot-b
    price = a*p["supplier_a_usd"] + b*p["supplier_b_usd"]
    stock = p["initial_units"]
    pipeline = {}
    lost = shortage_days = spend = holding = blocked = demand = 0
    for day,(need,late_a,late_b) in enumerate(path,1):
        if shock == "shared":
            late_b = late_a
        arrived = pipeline.pop(day,0)
        stock += arrived
        served = min(stock, need)
        stock -= served
        demand += need
        lost += need-served
        shortage_days += int(served < need)
        holding += stock*p["holding_cents_per_unit_day"]
        position = stock + sum(pipeline.values())
        placed = False
        if position <= point and day+p["normal_days"] <= len(path):
            if spend + price <= budget:
                placed = True
                spend += price
                for quantity, delay in ((a,late_a),(b,late_b)):
                    if quantity:
                        due = day + p["normal_days"] + int(delay)*p["extra_days"]
                        pipeline[due] = pipeline.get(due,0)+quantity
            else:
                blocked += 1
        if trace is not None:
            trace.append(dict(day=day, demand=need, late_a=int(late_a), late_b=int(late_b),
                              receipts=arrived, served=served, lost=need-served,
                              close=stock, position_before=position, order_units=lot*int(placed),
                              open_units=sum(pipeline.values()), commitment_usd=spend))
    return dict(demand=demand, lost=lost, shortage_days=shortage_days,
                holding_usd=holding/100, committed_usd=spend, blocked_days=blocked,
                end_stock=stock, end_pipeline=sum(pipeline.values()))


def summarize(trials):
    mean = lambda key: statistics.mean(r[key] for r in trials)
    total = sum(r["demand"] for r in trials)
    return dict(fill_pct=100*(total-sum(r["lost"] for r in trials))/total,
                mean_shortage_days=mean("shortage_days"), mean_lost=mean("lost"),
                mean_holding_usd=mean("holding_usd"), mean_committed_usd=mean("committed_usd"),
                mean_blocked_days=mean("blocked_days"), mean_end_stock=mean("end_stock"),
                mean_end_pipeline=mean("end_pipeline"))


def contrast(single, split):
    if len(single) != len(split) or len(single) < 2:
        raise ValueError("Need matched runs")
    gaps = [b["shortage_days"]-a["shortage_days"] for a,b in zip(single,split)]
    diff = statistics.mean(gaps)
    se = statistics.stdev(gaps)/math.sqrt(len(gaps))
    return dict(split_minus_single=diff,mcse=se,low=diff-1.96*se,high=diff+1.96*se,
                split_wins=sum(x<0 for x in gaps),ties=gaps.count(0),single_wins=sum(x>0 for x in gaps))


def choose(rows, floor, goal):
    feasible = [r for r in rows if r["fill_pct"] >= floor]
    if not feasible:
        return "none"
    def rank(r):
        keys = (r["mean_shortage_days"],r["mean_holding_usd"])
        if goal == "holding":
            keys = keys[::-1]
        return (*keys,r["mean_committed_usd"],r["point"],r["source"])
    best = min(feasible,key=rank)
    return best["source"]+"-"+str(best["point"])


def analyze(p):
    draws = [stream(p,i) for i in range(1,p["runs"]+1)]
    policies, trials, paired, decisions, ledger = [], [], [], [], []
    for budget in p["budgets_usd"]:
        for shock in SHOCKS:
            group = []
            for point in p["points"]:
                matching = []
                for source in MODES:
                    keys = dict(budget_usd=budget, shock=shock, point=point, source=source)
                    samples = []
                    for idx,path in enumerate(draws,1):
                        trace = [] if idx == 1 and budget == p["budgets_usd"][len(p["budgets_usd"])//2] and point == p["points"][len(p["points"])//2] else None
                        sample = simulate(p,path,point,source,shock,budget,trace)
                        if trace is not None:
                            ledger.extend(dict(**keys, **day) for day in trace)
                        samples.append(sample)
                        trials.append(dict(**keys, run=idx, **sample))
                    matching.append(samples)
                    group.append(dict(**keys, **summarize(samples)))
                paired.append(dict(budget_usd=budget,shock=shock,point=point,**contrast(*matching)))
            policies.extend(group)
            for floor in p["minimum_fill_pct"]:
                decisions.append(dict(budget_usd=budget,shock=shock,minimum_fill_pct=floor,
                                      fewest_shortages=choose(group,floor,"shortage"),
                                      lowest_holding=choose(group,floor,"holding")))
    return dict(policies=policies, paired=paired, decisions=decisions, trials=trials, ledger=ledger)


def save(output,tables):
    output.mkdir(exist_ok=True,parents=True)
    for name,rows in tables.items():
        with (output/(name+".csv")).open("w",encoding="utf8",newline="") as out:
            w = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k:f"{v:.8f}" if isinstance(v,float) else v for k,v in r.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE/"inputs.json")
    parser.add_argument("--output", type=Path, default=HERE/"results")
    args = parser.parse_args()
    tables = analyze(load(args.input))
    save(args.output,tables)
    print("Synthetic policy screen. Eligible choices by objective")
    for r in tables["decisions"]:
        print("${budget_usd:5} {shock:12s} {minimum_fill_pct}%  shortages {fewest_shortages:12s}  holding {lowest_holding}".format(**r))
