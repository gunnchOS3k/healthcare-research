"""Copy beside weeks.csv and audit.csv. Replace one placeholder at a time."""
import csv
from pathlib import Path


def read(filename):
    with Path(__file__).with_name(filename).open(encoding="utf8") as file:
        return list(csv.DictReader(file))


rows = read("weeks.csv") + read("audit.csv")


def phase(name):
    return [r for r in rows if r["phase"] == name]


def total(group, field):
    return sum(int(r[field]) for r in group)


def summarize(group):
    # TODO: return (completion as percent, minutes per eligible form)
    return None


def passes(group, baseline, target=95, allowance=1, lost=0, extra=0):
    # TODO: keep every eligible form even when reclassifying some completed forms
    return None


def omission_count(group, original):
    # TODO: remove one week at a time from either phase, re-evaluate, count passes
    return None


if __name__ == "__main__":
    original, prompt, revised, follow = [phase(p) for p in ("baseline", "prompt", "revised", "followup")]
    checks = [
        ("Baseline minutes", total(original, "total_minutes"), 1560),
        ("Prompt measures", summarize(prompt), (95, 16.5)),
        ("Revised at boundaries", passes(revised, 13), True),
        ("Follow-up audit", passes(follow, 13, lost=total(follow, "invalid_complete")), False),
        ("Revised omission checks", omission_count(revised, original), 5),
    ]
    for title, actual, expected in checks:
        print(title, "OK" if actual == expected else f"revisit: got {actual}, expected {expected}")
