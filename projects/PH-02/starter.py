"""PH-02. Copy beside tracts.csv and complete one function at a time."""
import csv
from math import sqrt
from pathlib import Path

with Path(__file__).with_name("tracts.csv").open(encoding="utf8", newline="") as f:
    rows = list(csv.DictReader(f))


def counts(row):
    # Return (households, no broadband, no device) as integers.
    # Check both household denominators. Retain zero rows here.
    raise NotImplementedError("read the three household counts")


def benchmark(data):
    # Return the two regional percentages, broadband gap first.
    # Use totals and full precision. Skip zero denominators in tract comparisons.
    raise NotImplementedError("calculate regional gap percentages")


def margin(x, mx, n, mn):
    # Compute a subset percentage margin in percentage points.
    # Use the ratio fallback when the radicand is negative.
    raise NotImplementedError("implement both margin formulas")


def score(row, reference, shift=0):
    # For a populated tract, return the smaller normalized gap.
    # shift is 0 for point estimates, -1 for lower and +1 for upper endpoints.
    raise NotImplementedError("construct a joint score")


def shortlist(data, shift, k):
    # Return an ordered list of k full GEO_ID strings by decreasing joint score.
    # Resolve exact ties using ascending ID.
    raise NotImplementedError("select and compare tracts")


def practice():
    assert counts(rows[0]) == (1813,259,95)
    assert sum(counts(r)[0]>0 for r in rows)==201
    print("Counts match")
    ref=benchmark(rows)
    assert abs(ref[0]-9.53279419)<1e-6 and abs(ref[1]-5.34739527)<1e-6
    print("Regional shares match")
    assert margin(50,5,100,6)==4 and margin(50,3,100,8)==5
    print("Both margin formulas match")
    assert abs(score(rows[0],ref)-.97990396)<1e-6
    assert abs(score(rows[0],ref,-1)-.20642789)<1e-6
    print("First tract matches")
    a,b = shortlist(rows,0,10),shortlist(rows,-1,10)
    assert len(a)==10 and a[0]=="1400000US18089011900"
    assert len(set(a) & set(b))==6
    print("Now add separate rankings, county summaries, overlap bounds and the atlas.")


if __name__=="__main__":
    try:
        practice()
    except NotImplementedError as error:
        print("Next step:",error)
