"""PH-01 guided scaffold. Copy beside households.csv, sizes.csv and tracts.csv.

Run once for an inventory. Fill each function in order. Leave run.py closed.
"""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def estimate(total, total_margin, no_vehicle, no_vehicle_margin):
    """Return (percentage, margin_in_points). See step 2 of learn.md."""
    # TODO 1. Validate counts, calculate share, then handle the negative radicand.
    raise NotImplementedError("Calculate the two percentages")


def standardize(sizes):
    """Return {area_id: adjusted_percent} using the common Indiana weights."""
    # TODO 2. Pool total households within size for rows whose key starts with 050.
    # Sum products of each area's four size-specific shares and pooled weights.
    raise NotImplementedError("Weight the four strata")


def build_hubs(tracts):
    """Return three (latitude, longitude) tuples rounded to two decimals."""
    # TODO 3. For each county group, weight both coordinates by households.
    # The five-character county code is tract["GEO_ID"][9:14].
    raise NotImplementedError("Construct three fictional destinations")


def grid_distance(lat, lon, hubs):
    """Minimum km over all destinations, before multiplying by route factor."""
    # TODO 4. Use math.hypot on the scaled coordinate differences at each hub.
    raise NotImplementedError("Measure three distances and keep the smallest")


def coverage(tracts, hubs, multiplier, speed, wait, cutoff):
    """Return within-threshold tract count and both household counts."""
    # TODO 5. Exclude empty tracts. Compare unrounded minutes to the cutoff.
    # Return (tract_count, total_households_in_reach, no_vehicle_households_in_reach).
    raise NotImplementedError("Calculate the three numerators")


def practice(areas, sizes, tracts):
    for row in areas:
        args = [int(row["B08201_"+field]) for field in ("E001","M001","E002","M002")]
        print(row["NAME"], estimate(*args))
    print(standardize(sizes))
    hubs = build_hubs(tracts)
    print("Fictional hubs", hubs)
    for speed, wait in [(45,0), (24,10), (24,20)]:
        for cutoff in [15,30,45,60]:
            print(speed, wait, cutoff, coverage(tracts,hubs,1.25,speed,wait,cutoff))
    # TODO 6. Add both coverage percentages and the 30-minute distance sensitivity.
    # TODO 7. Save each result table, document assumptions and add validity checks.


if __name__ == "__main__":
    areas, sizes, tracts = [read(p) for p in ("households.csv","sizes.csv","tracts.csv")]
    print("Areas, size records and tracts:",len(areas),len(sizes),len(tracts))
    try:
        practice(areas, sizes, tracts)
    except NotImplementedError as next_task:
        print("Your next step:", next_task)
