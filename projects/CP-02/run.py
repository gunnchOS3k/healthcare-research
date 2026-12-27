"""CP-02. Count newly covered tracts once per fictional community investment."""
import argparse
import csv
from itertools import combinations
from math import hypot, isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNTIES = ("18089", "18127", "18091")
BUDGETS = (60000, 90000, 120000)
WINDOWS = ("day", "evening")
CUTOFFS = (20, 30, 45)


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def load(source):
    origins = {}
    seen = set()
    for row in read(source/"tracts.csv"):
        key = row["GEO_ID"]
        county = key[9:14]
        n, x = int(row["B08201_E001"]), int(row["B08201_E002"])
        lat, lon = float(row["lat"]), float(row["lon"])
        if (not key.startswith("1400000US") or len(key) != 20 or key in seen
                or county not in COUNTIES or not 0 <= x <= n
                or not 40 < lat < 43 or not -89 < lon < -85):
            raise ValueError("Check tract ID, household counts and coordinates")
        seen.add(key)
        if n:
            origins[key] = dict(county=county, households=n, no_vehicle=x, lat=lat, lon=lon)
    if len(seen) != 206 or len(origins) != 201:
        raise ValueError("Expected the complete PH-01 extract")
    if tuple(sum(p["no_vehicle"] for p in origins.values() if p["county"] == c)
             for c in COUNTIES) != (14036, 2320, 2079):
        raise ValueError("County no-vehicle counts differ from PH-01")
    if sum(p["households"] for p in origins.values()) != 307402:
        raise ValueError("Regional household total differs from PH-01")
    sites = {}
    for row in read(source/"partners.csv"):
        key, role = row["id"], row["role"]
        lat, lon, cost = float(row["lat"]), float(row["lon"]), int(row["cost_usd"])
        if (key in sites or not key.isalnum() or key == "none" or role not in ("existing", "option")
                or cost < 0 or (cost == 0) != (role == "existing")
                or not 40 < lat < 43 or not -89 < lon < -85
                or any(row[w] not in ("0", "1") for w in WINDOWS)):
            raise ValueError("Invalid partner data")
        sites[key] = dict(lat=lat, lon=lon, cost=cost, day=int(row["day"]), evening=int(row["evening"]))
    if len(sites) != 8 or sum(v["cost"] > 0 for v in sites.values()) != 5:
        raise ValueError("Expect three existing sites and five candidates")
    return origins, sites


def minutes(p,s):
    return 10 + 60*1.25*hypot(83*(p["lon"]-s["lon"]), 111*(p["lat"]-s["lat"]))/24


def tally(origins, keys, field="no_vehicle"):
    return sum(origins[k][field] for k in keys)


def scores(origins, sites, window, cutoff):
    """All combinations, no funding for a site closed during the selected window."""
    if window not in WINDOWS or not isfinite(cutoff) or cutoff < 0:
        raise ValueError("Invalid time setting")
    open_sites = {k:s for k,s in sites.items() if s[window]}
    reach = {k:{t for t,p in origins.items() if minutes(p,s) <= cutoff}
             for k,s in open_sites.items()}
    base = set().union(*(reach[k] for k,s in open_sites.items() if not s["cost"]))
    extra = {k:(reach[k]-base) for k,s in open_sites.items() if s["cost"]}
    county_keys = [{t for t,p in origins.items() if p["county"] == c} for c in COUNTIES]
    totals = [tally(origins,group) for group in county_keys]
    for size in range(len(extra)+1):
        for keys in combinations(sorted(extra), size):
            cost = sum(sites[k]["cost"] for k in keys)
            added = set().union(*(extra[k] for k in keys))
            x = tally(origins, added)
            duplicate = sum(tally(origins, extra[k]) for k in keys)-x
            final = base | added
            percentages = [100*tally(origins, final & group)/n
                           for group,n in zip(county_keys,totals)]
            yield dict(window=window, cutoff_min=cutoff, plan="+".join(keys) or "none",
                       cost_usd=cost, base_no_vehicle=tally(origins, base),
                       added_households=tally(origins,added,"households"), added_no_vehicle=x,
                       duplicate_no_vehicle=duplicate, final_no_vehicle=tally(origins,final),
                       per_10k=10000*x/cost if cost else "",
                       lake_pct=percentages[0], porter_pct=percentages[1], laporte_pct=percentages[2],
                       floor_pct=min(percentages))


def choose(rows, budget, objective):
    feasible = [r for r in rows if r["cost_usd"] <= budget]
    def rank(r):
        score = r[objective] or 0
        return (-score, -r["added_no_vehicle"], r["cost_usd"], r["plan"])
    return min(feasible, key=rank)


def analyze(source=HERE):
    origins, sites = load(source)
    plans, decisions = [], []
    for w in WINDOWS:
        for cutoff in CUTOFFS:
            rows = list(scores(origins, sites, w, cutoff))
            plans.extend(rows)
            for budget in BUDGETS:
                for objective in ("added_no_vehicle","added_households","per_10k","floor_pct"):
                    win = choose(rows, budget, objective)
                    decisions.append(dict(budget_usd=budget, objective=objective, **win))
    distances = [dict(tract=t, **{k:minutes(p,s) for k,s in sites.items()}) for t,p in origins.items()]
    return dict(plans=plans, decisions=decisions, minutes=distances)


def save(output, tables):
    output.mkdir(exist_ok=True,parents=True)
    for name,rows in tables.items():
        with (output/(name+".csv")).open("w",encoding="utf8",newline="") as out:
            w = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k:f"{v:.8f}" if isinstance(v,float) else v for k,v in r.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE)
    parser.add_argument("--output", type=Path, default=HERE/"results")
    args = parser.parse_args()
    tables = analyze(args.input)
    save(args.output,tables)
    print("Hypothetical 30-minute daytime scenario, $90,000 limit")
    for r in tables["decisions"]:
        if (r["cutoff_min"],r["window"],r["budget_usd"]) == (30,"day",90000):
            print("{objective:20s} {plan:6s} +{added_no_vehicle} no-vehicle households".format(**r))
