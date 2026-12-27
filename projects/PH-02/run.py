"""PH-02. Compare area-level household digital access indicators, 2020–2024."""
import argparse
import csv
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNTIES = {"18089": "Lake", "18127": "Porter", "18091": "LaPorte"}
VIEWS = ("point", "lower", "upper")
RULES = ("broadband", "device", "joint")
SIZES = (5, 10, 20)


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def load(path):
    """Retain zero denominators for the audit, with no percentage imputation."""
    origins = []
    seen = set()
    for row in read(path):
        key = row["GEO_ID"]
        code = key[9:14]
        lat, lon = float(row["lat"]), float(row["lon"])
        if (not key.startswith("1400000US") or not key[9:].isdigit() or len(key) != 20
                or code not in COUNTIES or key in seen or not row["NAME"]
                or not 40 < lat < 43 or not -89 < lon < -85):
            raise ValueError("Invalid or duplicate tract " + key)
        seen.add(key)
        c = {k:int(v) for k,v in row.items() if k.startswith("B28")}
        if any(x < 0 for x in c.values()):
            raise ValueError("Check for a missing value or negative Census flag in " + key)
        n, mn = c["B28001_E001"], c["B28001_M001"]
        d, s = c["B28001_E011"], c["B28002_E004"]
        if (n, mn) != (c["B28002_E001"], c["B28002_M001"]):
            raise ValueError("Household totals or margins disagree in " + key)
        if (d + c["B28001_E006"] > n or c["B28002_E006"] > s
                or n != s + c["B28002_E003"] + c["B28002_E012"] + c["B28002_E013"]):
            raise ValueError("Inconsistent categories in " + key)
        origins.append(dict(GEO_ID=key, county=COUNTIES[code], tract=row["NAME"].split(",")[0],
                            lat=lat, lon=lon, households=n, household_moe=mn, subscribed=s,
                            subscribed_moe=c["B28002_M004"], no_broadband=n-s,
                            no_device=d, device_moe=c["B28001_M011"]))
    if len(origins) != 206 or len([r for r in origins if r["households"]]) != 201:
        raise ValueError("Expected the complete three-county release")
    return sorted(origins, key=lambda r:r["GEO_ID"])


def margin(x, mx, n, mn):
    """Approximate subset percentage MOE and flag the ratio fallback."""
    if not (0 <= x < n and mx >= 0 and mn >= 0):
        raise ValueError("Need 0 <= x < n. A 100% subset needs special ACS treatment.")
    term = ((x/n) * mn)**2
    fallback = mx**2 < term
    variance_term = mx**2 + term if fallback else mx**2 - term
    return 100*sqrt(variance_term)/n, int(fallback)


def overlap(n, b, d):
    """Arithmetic bounds if the given marginal counts are treated as exact."""
    if not (0 <= b <= n and 0 <= d <= n):
        raise ValueError("Impossible marginal counts")
    return max(0, b+d-n), min(b,d)


def totals(rows):
    n, b, d = (sum(r[k] for r in rows) for k in ("households", "no_broadband", "no_device"))
    return dict(households=n, no_broadband=b, no_device=d,
                broadband_pct=100*b/n, device_pct=100*d/n)


def measures(row, reference):
    """Estimate two gaps and a noncompensatory score against FIXED regional shares."""
    n, mn = row["households"], row["household_moe"]
    b, d = row["no_broadband"], row["no_device"]
    # The share without a subscription has the same margin as its complement.
    mb, fb = margin(row["subscribed"], row["subscribed_moe"], n, mn)
    md, fd = margin(d, row["device_moe"], n, mn)
    low, high = overlap(n, b, d)
    result = dict(GEO_ID=row["GEO_ID"], county=row["county"], tract=row["tract"],
                  lat=row["lat"], lon=row["lon"], households=n, no_broadband=b, no_device=d,
                  broadband_moe_pp=mb, device_moe_pp=md, broadband_fallback=fb,
                  device_fallback=fd, both_min=low, both_max=high)
    for view,k in zip(VIEWS, (0,-1,1)):
        rb = min(100, max(0, 100*b/n+k*mb))
        rd = min(100, max(0, 100*d/n+k*md))
        result[view+"_broadband"] = rb
        result[view+"_device"] = rd
        result[view+"_joint"] = min(rb/reference["broadband_pct"], rd/reference["device_pct"])
    return result


def rank(rows, field):
    """Higher gaps come first. Resolve exact ties by full geographic identifier."""
    return sorted(rows, key=lambda r:(-r[field],r["GEO_ID"]))


def rankings(atlas):
    for view in VIEWS:
        for rule in RULES:
            field = view+"_"+rule
            for i,row in enumerate(rank(atlas, field), 1):
                row[field+"_rank"] = i


def screens(atlas):
    checks = []
    for k in SIZES:
        for view in VIEWS:
            for rule in RULES:
                field = view+"_"+rule
                selected = rank(atlas, field)[:k]
                checks.append(dict(view=view, rule=rule, size=k, first=selected[0]["GEO_ID"],
                                   households=sum(r["households"] for r in selected),
                                   same_rule_point=sum(r["point_"+rule+"_rank"] <= k for r in selected),
                                   joint_point=sum(r["point_joint_rank"] <= k for r in selected),
                                   same_view_joint=sum(r[view+"_joint_rank"] <= k for r in selected),
                                   **{name:sum(r["county"] == name for r in selected)
                                      for name in COUNTIES.values()}))
    return checks


def summarize(origins, atlas, name):
    valid = [r for r in atlas if name == "Region" or r["county"] == name]
    count = sum(name == "Region" or r["county"] == name for r in origins)
    result = dict(area=name, all_tracts=count, included=len(valid), empty=count-len(valid),
                  **totals(valid), both_min=sum(r["both_min"] for r in valid),
                  both_max=sum(r["both_max"] for r in valid),
                  broadband_fallback=sum(r["broadband_fallback"] for r in valid),
                  device_fallback=sum(r["device_fallback"] for r in valid))
    for view in VIEWS:
        flagged = [r for r in valid if r[view+"_joint"] > 1]
        result[view+"_above"] = len(flagged)
        result[view+"_households"] = sum(r["households"] for r in flagged)
    return result


def analyze(path):
    origins = load(path)
    eligible = [r for r in origins if r["households"]]
    reference = totals(eligible)
    if min(reference["no_broadband"],reference["no_device"]) == 0:
        raise ValueError("Both regional percentages must be positive")
    atlas = [measures(r,reference) for r in eligible]
    rankings(atlas)
    coverage = [dict(GEO_ID=r["GEO_ID"], county=r["county"], tract=r["tract"],
                     households=r["households"], status="included" if r["households"] else "zero denominator")
                for r in origins]
    regions = [summarize(origins,atlas,name) for name in (*COUNTIES.values(),"Region")]
    return dict(coverage=coverage, atlas=atlas, regions=regions, sensitivity=screens(atlas))


def save(output,tables):
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (output/(name+".csv")).open("w",newline="",encoding="utf8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k:f"{v:.8f}" if isinstance(v,float) else v for k,v in row.items()})


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE/"tracts.csv")
    parser.add_argument("--output", type=Path, default=HERE/"results")
    args=parser.parse_args()
    tables=analyze(args.input)
    save(args.output,tables)
    r=tables["regions"][-1]
    print("{included} populated tracts, {households:,} households".format(**r))
    print("Without broadband subscription {broadband_pct:.2f}%, without a device {device_pct:.2f}%".format(**r))
    print("{point_above} tracts exceed both regional shares. Lower-end check: {lower_above}.".format(**r))
    print("Area comparisons only. Same-household overlap is unobserved.")
