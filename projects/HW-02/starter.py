"""Copy next to arrivals.csv and rosters.csv. Work from left to right in the guide."""
import csv
from pathlib import Path


def read(name):
    with Path(__file__).with_name(name).open(encoding="utf8") as file:
        return list(csv.DictReader(file))


def coverage(starts):
    # TODO: core plus each active four-hour block, by hour from 1 through 12.
    return []


def price(nurses, techs):
    # TODO: sum paid hours separately for each role and apply their rates.
    return None


def queue(new, workers):
    # TODO: return (backlog at close, total deferred task-hours, overtime hours).
    return None


def averages(records):
    # TODO: each tuple is (arrival count, wait hours). Return minutes per arrival.
    return None


if __name__ == "__main__":
    arrivals = read("arrivals.csv")
    rosters = read("rosters.csv")
    checks = [
        ("Input hours", len(arrivals), 336),
        ("Rosters", len(rosters), 6),
        ("RN coverage", coverage([5]), [1]*4+[2]*4+[1]*4),
        ("Middle roster USD", price(coverage([5]), coverage([3,7])), 1040),
        ("Hand example", queue([7,10], [1,1]), (9,18,3)),
        ("Mean minutes", averages([(5,1),(15,2)]), 9),
    ]
    for name, value, expected in checks:
        print(name, "OK" if value == expected else f"revisit: got {value}, expected {expected}")
