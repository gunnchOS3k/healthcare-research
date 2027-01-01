"""Aggregate-only source arithmetic. No web requests, manuscript files or model fitting."""
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / "../../../projects/PH-01/results"


def read(file):
    with file.open() as stream:
        return list(csv.DictReader(stream))


def report():
    for line in (ROOT / "inputs.sha256").read_text().splitlines():
        expected, path = line.split("  ", 1)
        if sha256((ROOT / path).read_bytes()).hexdigest() != expected:
            raise ValueError("File changed " + path)
    buf = StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow("check,numerator,denominator,pct,rounded_pct,low_pct,high_pct,reported_pct,agreement".split(","))
    for item in read(ROOT / "inputs.csv"):
        a, b = D(item["numerator"]), D(item["complement"])
        n = a + b
        p = 100*a/n
        radius = D(50)/n if item["reported_pct"] else D(0)
        low, high = p - radius, p + radius
        result = "raw count diagnostic"
        if item["reported_pct"]:
            target = D(item["reported_pct"])
            left, right = target-D("0.05"), target+D("0.05")
            result = ("outside" if high < left or low >= right else
                      "inside" if low >= left and high < right else "overlap")
        out.writerow([item["check"], a, n, f"{p:.6f}", p.quantize(D("0.1"), rounding=ROUND_HALF_UP),
                      f"{low:.6f}", f"{high:.6f}", item["reported_pct"], result])
    return buf.getvalue()


if __name__ == "__main__":
    sys.stdout.write(report())
