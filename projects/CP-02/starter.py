"""CP-02. Work beside tracts.csv and partners.csv. Complete one check at a time."""
import csv
import math
from pathlib import Path


def load(name):
    with Path(__file__).with_name(name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


tracts=load("tracts.csv")
sites=load("partners.csv")


def minutes(tract,site):
    # Convert coordinates to floats and return total modeled minutes.
    raise NotImplementedError("calculate travel time")


def available(site,window,cutoff):
    # Return a set of eligible GEO_ID strings, excluding zero-household rows.
    raise NotImplementedError("apply the window and cutoff")


def added(ids,window,cutoff):
    # Union selected candidates and remove the existing catchment.
    # Return the newly covered no-vehicle household count.
    raise NotImplementedError("deduplicate and sum")


def choose_by_reach(budget,window,cutoff):
    # Screen closed and unaffordable options first. Return a plan label, e.g. A+C.
    raise NotImplementedError("compare plans by no-vehicle reach")


def practice():
    assert abs(minutes(tracts[0],sites[1])-59.06444)<.0001
    print("First route matches")
    assert not available(sites[1],"evening",45)
    assert len(set().union(*(available(s,"day",30) for s in sites[:3])))==40
    print("Baseline matches")
    assert added(["B","C"],"day",30)==4664
    print("Overlap check passed")
    assert choose_by_reach(90000,"day",30)=="A+C"
    print("Next compare all households, cost efficiency and the county floor.")


if __name__ == "__main__":
    try:
        practice()
    except NotImplementedError as e:
        print("Next step:",e)
