"""Recreate the synthetic HA-01 visit streams locally. No data downloads."""
import csv
from pathlib import Path
import math
import random


def stream(seed, scale):
    """Follow HA-01's block boundaries and draw order."""
    rng = random.Random(seed)
    start = 0
    for end, rate in ((120, 4), (360, 6), (480, 4)):
        t = start
        while True:
            t += -math.log1p(-rng.random()) * 60 / (scale * rate)
            if t >= end:
                break
            yield t, 12 + 12 * rng.random(), 30 + 60 * rng.random()
        start = end


def generate(target):
    with Path(target).open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["demand", "day", "visit", "arrival", "intake", "observation"])
        for demand in ("usual", "surge"):
            for day in range(1, 41):
                seed = 271828 + 2 * (day - 1)
                visits = list(stream(seed, 1))
                if demand == "surge":
                    visits.extend(stream(seed + 1, 0.25))
                for i, v in enumerate(visits, 1):
                    out.writerow([demand, day, i, *v])


if __name__ == "__main__":
    generate(Path(__file__).with_name("arrivals.csv"))
