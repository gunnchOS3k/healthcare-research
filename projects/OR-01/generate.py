"""Regenerate the fictional case lists. The default action prints CSV to stdout."""
import csv
import random
import sys


def lists(seed=271828, days=200):
    rng = random.Random(seed)

    def pick(n):
        return int(rng.random() * n)

    for day in range(1, days + 1):
        for position in range(1, 5 + pick(3)):
            duration = 45 + pick(61)
            recovery = duration + 10 + pick(71)
            yield day, position, duration, recovery


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["day", "position", "procedure_min", "recovery_min"])
    writer.writerows(lists())
