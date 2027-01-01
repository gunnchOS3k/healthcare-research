"""Integer consistency of a published denominator. No patient data."""
import argparse
from pathlib import Path
import hashlib
import json
import csv
import io
from itertools import permutations

HERE = Path(__file__).resolve().parent


def require(test, cause):
    if not test:
        raise ValueError(cause)


def load():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        h, filename = line.split("  ")
        require(hashlib.sha256((HERE/filename).read_bytes()).hexdigest() == h, filename)
    d = json.loads((HERE/"printed.json").read_text())
    u, y = d["table1"]["Not Enrolled"], d["table1"]["Enrolled"]
    require(sum(u.values()) == 2*u["total"] and sum(y.values()) == 2*y["total"]
            and u["total"]+y["total"] == d["sample"], "Table 1 counts")
    prior = json.loads((HERE/"../reading_g15/checks.json").read_text())["chicago"]
    require(prior == {"patients":d["sample"], "active":y["total"], "inactive":u["total"],
        "early":y["Before January 2021"], "late":y["After January 2021"],
        "no_information":u["No Information"], "remaining_inactive":u["Not Activated"],
        "text_missing_pct":d["inactive_percent_results"]["no information"]}, "prior counts")
    with (HERE/"available.csv").open(newline="") as f:
        avail = list(csv.DictReader(f))
    fields = []
    for r in avail:
        no, yes = int(r["no"]), int(r["yes"])
        require(no+yes == int(r["total"]) and 0 <= no <= u["total"]
                and 0 <= yes <= y["total"], r["field"])
        field = r["field"]
        absent = d["sample"]-no-yes
        listed = field in d["methods_missing"]
        if listed:
            require(absent == d["methods_missing"][field], field)
        fields.append(dict(field=field, in_methods_list=int(listed), missing_no=u["total"]-no,
                           missing_yes=y["total"]-yes, missing_total=absent))
    require({r["field"] for r in fields} == set(d["methods_missing"])|{"Partner/marital status"}
            and len(fields) == 6, "Table 2 fields")
    return d, fields


def counts(n, p):
    """Numerators giving rounded whole percent p with fixed denominator n."""
    require(n > 0 and 0 < p < 100, "positive denominator and interior percentage required")
    return ((2*p-1)*n+199)//200, ((2*p+1)*n-1)//200


def exclusions(n, a, p):
    """Possible integer removals, if numerator a stays fixed."""
    require(0 < a <= n and 0 < p < 100, "exclusion setup")
    return max(0, n-(200*a)//(2*p-1)), min(n-a, n-1-(200*a)//(2*p+1))


def compatible(n, k, p):
    return (2*p-1)*n <= 200*k < (2*p+1)*n


def statuses(d):
    base = d["table1"]["Not Enrolled"]
    u = base["total"]
    claims = d["inactive_percent_results"]
    values = {k:counts(u,v) for k,v in claims.items()}
    split = []
    for m in range(values["no information"][0], values["no information"][1]+1):
        lo = max(values["pending"][0], u-m-values["other"][1])
        hi = min(values["pending"][1], u-m-values["other"][0])
        if lo <= hi:
            split.append(dict(no_information=m, pending_min=lo, pending_max=hi,
                other_min=u-m-hi, other_max=u-m-lo, triples=hi-lo+1,
                difference_from_table1=base["No Information"]-m))
    require(split, "no rounded partition")
    groups = {"No Information":base["No Information"], "Not Activated":base["Not Activated"],
              "Enrolled":d["table1"]["Enrolled"]["total"]}
    matches = []
    for labels in permutations(groups):
        hits = sum(compatible(d["sample"], groups[label], p)
                   for label, p in zip(labels, claims.values()))
        matches.append({"column_for_43":labels[0], "column_for_23":labels[1],
                        "column_for_34":labels[2], "numeric_matches":hits})
    return split, matches


def union_range(sizes, population):
    """For arbitrary sets with only sizes known, each integer in this range is possible."""
    require(sizes and all(0 <= x <= population for x in sizes), "missing margins")
    return max(sizes), min(population, sum(sizes))


def model(d, fields, source, c, include_partner):
    y, u = d["table1"]["Enrolled"]["total"], d["table1"]["Not Enrolled"]["total"]
    m = d["table1"]["Not Enrolled"]["No Information"]
    used = [f for f in fields if include_partner or f["in_methods_list"]]
    min_y, max_y = union_range([f["missing_yes"] for f in used], y)
    min_u, max_u = union_range([f["missing_no"] for f in used], u)
    before = counts(c, d["complete_pct_results"])
    first = max(before[0], y-max_y, c-u+min_u)
    last = min(before[1], y-min_y, c-u+max_u)
    common = dict(basis=source, model_n=c, fields=len(used))
    row = dict(**common, required_drop=y+u-c, largest_possible_drop=max_y+max_u,
               min_unexplained_drop=max(0,y+u-c-max_y-max_u),
               eligible_numerators=max(0,last-first+1))
    intervals = []
    for a in range(first,last+1):
        # x = count of No Information among inactive complete cases.
        low, high = exclusions(c, a, d["restricted_pct_results"])
        low = max(low, m-(u-(c-a)))
        high = min(high, m, c-a)
        if low <= high:
            below, above = counts(c-a, d["inactive_percent_results"]["no information"])
            intervals.append(dict(**common, active=a, inactive=c-a,
                no_info_in_model_low=low, no_info_in_model_high=high,
                no_info_dropped_low=m-high, no_info_dropped_high=m-low,
                retained_low=c-high, retained_high=c-low,
                max_to_display_23=above, compatible_pairs=high-low+1,
                also_display_23=max(0,min(high,above)-max(low,below)+1)))
    row["pair_count"] = sum(i["compatible_pairs"] for i in intervals)
    row["also_display_23"] = sum(i["also_display_23"] for i in intervals)
    row["all_9435_in_model_pairs"] = sum(i["no_info_in_model_low"] <= m <= i["no_info_in_model_high"]
                                         for i in intervals)
    for col, fn in [("active_low",min), ("active_high",max), ("no_info_in_model_low",min),
                    ("no_info_in_model_high",max), ("no_info_dropped_low",min),
                    ("no_info_dropped_high",max), ("retained_low",min), ("retained_high",max)]:
        key = "active" if col.startswith("active_") else col
        row[col] = fn((item[key] for item in intervals), default="")
    return row, intervals


def build():
    d, f = load()
    part, matches = statuses(d)
    n, a = d["sample"], d["table1"]["Enrolled"]["total"]
    m = d["table1"]["Not Enrolled"]["No Information"]
    lo, hi = exclusions(n, a, d["restricted_pct_results"])
    whole = [dict(base=n, all_active_retained=a, target_pct=d["restricted_pct_results"],
        inactive_to_exclude_low=lo, inactive_to_exclude_high=hi, retained_low=n-hi,
        retained_high=n-lo, additional_beyond_missing_low=lo-m, additional_beyond_missing_high=hi-m)]
    models, bounds = [], []
    for source, c in d["model_sizes"].items():
        for partner in (False, True):
            result, interval = model(d,f,source,c,partner)
            models.append(result)
            bounds.extend(interval)
    return {"partition":part, "permutations":matches, "missing":f, "whole":whole,
            "models":models, "feasible":bounds}


def encode(rows):
    target = io.StringIO(newline="")
    out = csv.DictWriter(target,list(rows[0]),lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    return target.getvalue().encode()


def run(out=None):
    tables = build()
    if out is not None:
        out = Path(out)
        out.mkdir(exist_ok=False)
    for key, rows in tables.items():
        contents = encode(rows)
        if out is None:
            require((HERE/"results"/(key+".csv")).read_bytes() == contents, "drift "+key)
        else:
            (out/(key+".csv")).write_bytes(contents)
    return {key:len(rows) for key,rows in tables.items()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--new", help="optional new output directory")
    print(run(cli.parse_args().new))
