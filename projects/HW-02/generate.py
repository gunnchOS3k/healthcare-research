"""Create 14 paired demand days for each fictional department."""
import csv
from pathlib import Path
import random

PROFILES = {
    "West": {"RN": [3, 4, 5, 6, 7, 8, 8, 6, 4, 4, 3, 2],
             "PCT": [4, 4, 4, 5, 5, 6, 5, 5, 5, 4, 4, 3]},
    "East": {"RN": [3, 2, 4, 3, 3, 3, 4, 5, 6, 6, 5, 4],
             "PCT": [2, 3, 3, 4, 5, 6, 6, 8, 9, 8, 7, 6]},
}


def generate():
    rng = random.Random(27182)
    for name, profile in PROFILES.items():
        for day in range(1, 15):
            for hour in range(1, 13):
                row = dict(department=name, day=day, hour=hour)
                for role in ("RN", "PCT"):
                    row[role] = profile[role][hour-1] + int(3 * rng.random()) - 1
                yield row


if __name__ == "__main__":
    with Path(__file__).with_name("arrivals.csv").open("w", newline="", encoding="utf8") as file:
        rows = list(generate())
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
