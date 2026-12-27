"""PH-01. ACS vehicle availability and a distinct hypothetical route exercise."""
import argparse
import csv
from math import hypot, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CITY = "1600000US1714000"
COUNTIES = ("0500000US18089", "0500000US18127", "0500000US18091")
AREAS = (CITY, *COUNTIES)
SIZES = ("1", "2", "3", "4+")
COLUMNS = ("B08201_E001", "B08201_M001", "B08201_E002", "B08201_M002")
LABELS = ("households", "households_moe", "no_vehicle", "no_vehicle_moe")
CONFIGS = (("car", 45, 0), ("shuttle", 24, 10), ("shuttle", 24, 20))
CUTOFFS = (15, 30, 45, 60)


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def counts(row, keys=COLUMNS):
    n, mn, x, mx = (int(row[k]) for k in keys)
    if not (0 <= x <= n and min(mn, mx) >= 0):
        raise ValueError("Impossible, unavailable or suppressed cell")
    return dict(zip(LABELS, (n, mn, x, mx)))


def describe(c):
    """Approximate 90% margin in percentage points, preserving unrounded inputs."""
    n, mn, x, mx = (c[k] for k in LABELS)
    if n <= 0 or x == n:
        raise ValueError("This reference handles positive denominators and shares below 100% only")
    p = x / n
    radicand = mx**2 - (p * mn)**2
    if radicand < 0:  # Census ratio fallback
        radicand = mx**2 + (p * mn)**2
    margin = 100 * sqrt(radicand) / n
    return dict(**c, no_vehicle_pct=100*p, moe_pp=margin,
                lower_pct=max(0, 100*p-margin), upper_pct=min(100, 100*p+margin))


def reconcile(parts, total):
    for name in ("households", "no_vehicle"):
        if sum(p[name] for p in parts) != total[name]:
            raise ValueError(f"Components do not sum to area {name}")


def availability(areas, sizes):
    main = {r["GEO_ID"]: r for r in areas}
    by_size = {(r["GEO_ID"], r["size"]): counts(r, LABELS) for r in sizes}
    if len(areas) != len(AREAS) or set(main) != set(AREAS):
        raise ValueError("Area mismatch")
    if len(sizes) != 16 or set(by_size) != {(a, s) for a in AREAS for s in SIZES}:
        raise ValueError("Expected exactly four strata per area")
    totals = {a: counts(r) for a, r in main.items()}
    pool = sum(totals[a]["households"] for a in COUNTIES)
    if not pool:
        raise ValueError("Empty reference population")
    weights = {s: sum(by_size[a, s]["households"] for a in COUNTIES)/pool for s in SIZES}
    summary, groups = [], []
    for a in AREAS:
        reconcile([by_size[a, s] for s in SIZES], totals[a])
        name = main[a]["NAME"]
        adjusted = 0
        for s in SIZES:
            cell = describe(by_size[a, s])
            contribution = weights[s] * cell["no_vehicle_pct"]
            adjusted += contribution
            groups.append(dict(geography=name, size=s, **cell, reference_weight=weights[s],
                               contribution_pp=contribution))
        summary.append(dict(geography=name, **describe(totals[a]), standardized_pct=adjusted))
    return summary, groups, totals


def origins(tracts, totals):
    """All tracts are retained for reconciliation. Only populated ones enter the model."""
    points, seen = [], set()
    for r in tracts:
        code, lat, lon = r["GEO_ID"], float(r["lat"]), float(r["lon"])
        county = "0500000US" + code[9:14]
        if (not code.startswith("1400000US") or len(code) != 20 or not code[9:].isdigit()
                or code in seen or county not in COUNTIES or not (40 < lat < 43 and -89 < lon < -85)):
            raise ValueError("Invalid or duplicate tract point")
        seen.add(code)
        points.append(dict(tract=code, county=county, lat=lat, lon=lon, **counts(r)))
    if len(points) != 206:
        raise ValueError("Expected all 206 tracts in the pinned release")
    hubs = []
    for a in COUNTIES:
        group = [p for p in points if p["county"] == a]
        reconcile(group, totals[a])
        mean = {k: round(sum(p[k]*p["households"] for p in group)/totals[a]["households"], 2)
                for k in ("lat", "lon")}
        hubs.append(dict(hub=a[-5:], **mean))
    return [p for p in points if p["households"]], hubs


def distance(a, b):
    """Teaching grid in kilometers, using fixed local scale assumptions."""
    return hypot(83*(a["lon"]-b["lon"]), 111*(a["lat"]-b["lat"]))


def model(points, hubs, detour=1.25):
    if not 1 <= detour <= 3:
        raise ValueError("Select a route multiplier between 1 and 3")
    legs = []
    for p in points:
        km, hub = min((distance(p,h), h["hub"]) for h in hubs)
        legs.append(dict(**p, nearest_hub=hub, grid_km=km, route_km=km*detour))
    scenarios = []
    n = sum(p["households"] for p in legs)
    x = sum(p["no_vehicle"] for p in legs)
    if min(n,x) <= 0:
        raise ValueError("Both coverage denominators must be positive")
    for mode, speed, wait in CONFIGS:
        for cutoff in CUTOFFS:
            subset = [p for p in legs if wait + 60*p["route_km"]/speed <= cutoff]
            hn = sum(p["households"] for p in subset)
            hx = sum(p["no_vehicle"] for p in subset)
            scenarios.append(dict(mode=mode, wait_min=wait, cutoff_min=cutoff,
                                  eligible_tracts=len(subset), households=hn, no_vehicle=hx,
                                  household_coverage_pct=100*hn/n, no_vehicle_coverage_pct=100*hx/x))
    return legs, scenarios


def analyze(source=ROOT):
    areas, sizes, totals = availability(read(source/"households.csv"), read(source/"sizes.csv"))
    points, hubs = origins(read(source/"tracts.csv"), totals)
    legs, scenarios = model(points, hubs)
    sensitivity = []
    for factor in (1.0, 1.25, 1.5):
        for r in model(points, hubs, factor)[1]:
            if r["cutoff_min"] == 30:
                sensitivity.append(dict(route_multiplier=factor, **r))
    return dict(areas=areas, strata=sizes, hubs=hubs, routes=legs, scenarios=scenarios,
                sensitivity=sensitivity)


def write(output, tables):
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (output / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k: f"{v:.8f}" if isinstance(v, float) else v for k,v in r.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, default=ROOT/"results")
    args = parser.parse_args()
    tables = analyze(args.input)
    write(args.output, tables)
    print("ACS estimates · percent with no vehicle and approximate 90% margin in points")
    for r in tables["areas"]:
        print("{geography:<28} {no_vehicle_pct:6.2f} ± {moe_pp:.2f}".format(**r))
    print("Hypothetical 30-minute coverage · percent of no-vehicle households")
    for r in tables["scenarios"]:
        if r["cutoff_min"] == 30:
            print("{mode} with {wait_min} min wait   {no_vehicle_coverage_pct:.2f}%".format(**r))
