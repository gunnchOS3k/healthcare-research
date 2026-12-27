"""Practice scaffold for the scheduling lab. Fill one function at a time."""
import csv
from pathlib import Path

with Path(__file__).with_name("windows.csv").open(encoding="utf-8") as f:
    example = {int(r["end_min"]): int(r["received_packets"]) for r in csv.DictReader(f)}


def ordered(received, duration):
    """Build a count for every expected minute starting at 1."""
    # Missing timestamps still take up a minute.
    raise NotImplementedError


def flags(counts, cutoff_pct):
    """Return 1 for each held minute and 0 for each passing minute."""
    # Compare packets to 60 times the cutoff fraction, including equality.
    raise NotImplementedError


def lags(held, width, setup, check_seconds, exception_seconds):
    """Return one completion lag per minute, in seconds."""
    # Group minutes by width. A partial group closes at session end.
    # The reviewer cannot start before both the group and the reviewer are ready.
    raise NotImplementedError


def losses(pattern, shift):
    """Generate the received counts dictionary for a 60-minute session."""
    # Use the pattern table and move all keys on the same clock.
    raise NotImplementedError


def check(label, compute, target):
    try:
        value = compute()
    except NotImplementedError:
        print(label, "is ready for your code.")
        return
    print(label, "OK" if value == target else f"review your result {value!r}")


if __name__ == "__main__":
    check("Restoring a gap", lambda: ordered({3:57,1:54}, 3), [54,0,57])
    check("Equality", lambda: flags([57,56],95), [0,1])
    check("Short trace", lambda: sum(flags(ordered(example,12),95)), 4)
    check("Scheduling", lambda: lags([0]*4,4,0,0,0), [180,120,60,0])
    check("Queue", lambda: lags([1,1,1],1,45,5,25), [75,90,105])
    check("Final partial batch", lambda: lags([0]*3,2,15,5,25), [85,25,20])
    check("Missing whole rows", lambda: len(losses("burst",0)), 54)
    check("Wrap", lambda: ordered(losses("burst",58),60)[:5], [0,0,0,0,60])
