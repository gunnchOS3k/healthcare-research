"""RA-02 practice. Write each function without importing the reference program."""
import csv
from pathlib import Path

PRIORITIES = ["access", "operations", "workforce", "informatics", "methods"]


def cost(rows):
    """Total internal dollars. Remember that fields read from a CSV are text."""
    raise NotImplementedError("Step 1. Add internal costs.")


def covered(rows):
    """Number of distinct priorities represented by the group."""
    raise NotImplementedError("Step 2. Count each column once if any grant has a 1.")


def valid(rows, months, cap, late):
    """Check every timing window and month total for one schedule."""
    raise NotImplementedError("Step 3. Accumulate three monthly loads and check deadlines.")


if __name__=="__main__":
    with Path(__file__).with_name("proposals.csv").open(encoding="utf-8") as f:
        proposals = {p["id"]:p for p in csv.DictReader(f)}
    pair = [proposals[c] for c in "BC"]
    assert cost(pair)==68000
    assert covered(pair)==4
    assert valid(pair,[1,2],84,False)
    assert not valid(pair,[1,2],84,True)
    assert not valid(pair,[2,2],84,True)
    assert valid(pair,[2,2],108,True)
    print("All checkpoints passed. Now search the full set of choices.")
