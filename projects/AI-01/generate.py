"""Create the synthetic 25-week exercise. No external data or packages."""
import csv
import datetime as dt
import random
from pathlib import Path

START = dt.date(2025, 1, 6)
# Weekly base patterns from Monday through Sunday. Last field is noise amplitude.
PROFILES = {
    "Meadow": ([6, 5, 4, 4, 5, 2, 1], 2),
    "Harbor": ([10, 7, 8, 6, 8, 6, 4], 3),
    "Central": ([80, 73, 70, 64, 66, 48, 44], 8),
    "Market": ([55, 52, 48, 48, 50, 38, 34], 6),
}


def generate():
    rng = random.Random(314159)
    for i in range(175):
        record = {"date": (START + dt.timedelta(days=i)).isoformat()}
        for area, (levels, radius) in PROFILES.items():
            value = levels[i % 7] + int((2 * radius + 1) * rng.random()) - radius
            if 91 <= i < 119:
                value += {"Meadow": 4, "Harbor": 2, "Central": 7, "Market": 5}[area]
            if area == "Harbor" and i in (69, 111, 137, 160):
                value += 10
            if area == "Market" and i >= 147 and i % 7 in (5, 6):
                value += 20
            record[area] = max(0, value)
        yield record


if __name__ == "__main__":
    with Path(__file__).with_name("demand.csv").open("w", newline="", encoding="utf8") as file:
        rows = list(generate())
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
