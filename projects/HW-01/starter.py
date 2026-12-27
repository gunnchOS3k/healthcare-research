"""Copy to a personal directory beside cohorts.csv. Fill one function at a time."""
import csv
from pathlib import Path

with Path(__file__).with_name("cohorts.csv").open(encoding="utf8") as file:
    rows = list(csv.DictReader(file))


def total(band, field):
    return sum(int(r[field]) for r in rows if r["weekly_overtime"] == band)


def pooled_exit_pct(band):
    # TODO: choose the denominator for 90-day exits. Return 5.2 rather than .052.
    return None


def mix(north_pct, south_pct, weight):
    # TODO: weight is a fraction such as .7, the two rates are percentages.
    return None


def survey_bounds(band):
    # TODO: return (lowest possible yes percent, highest possible yes percent).
    return None


def scenarios():
    # TODO: return 363 tuples (within_gap, north_low_pct, north_high_pct, pooled_gap).
    return []


def response_counts():
    # TODO: count negative, tied and positive gaps across all missing yes totals.
    return None


if __name__ == "__main__":
    checks = [
        ("Low band headcount", total("0-4", "staff"), 500),
        ("Low band exit rate", pooled_exit_pct("0-4"), 5.2),
        ("Common mix", round(mix(9, 3, .7) or 0, 6), 7.2),
        ("High band bounds", survey_bounds("5+"), (32.2, 62.2)),
        ("Mix scenarios", len(scenarios()), 363),
        ("Survey grid", response_counts(), (300, 25, 11151)),
    ]
    for title, actual, expected in checks:
        print(title, "OK" if actual == expected else f"revisit: got {actual}, expected {expected}")
