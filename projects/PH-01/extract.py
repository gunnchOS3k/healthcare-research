"""Re-extract four ACS rows from original, locally downloaded Census files."""
import csv
import hashlib
from pathlib import Path
import sys

TABLE = "2f64e698223ba83f97b67dde4a34961a02f230e0359ffc69b9657b89a3df6b4d"
GEO = "b87a1d1a4db9f826d0d133d20cbf7d011932f9ec2cfa74eacf8c9cf387aea344"
IDS = ["1600000US1714000", "0500000US18089", "0500000US18127", "0500000US18091"]
KEYS = ["B08201_E001", "B08201_M001", "B08201_E002", "B08201_M002"]


def subset(path, expected):
    rows = {}
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    if h.hexdigest() != expected:
        raise ValueError("File differs from the pinned Census release. Review before updating.")
    with open(path, encoding="latin1", newline="") as f:
        names = f.readline().strip().split("|")
        idx = names.index("GEO_ID")
        for line in f:
            parts = line.rstrip("\r\n").split("|")
            key = parts[idx]
            if key in IDS:
                if key in rows:
                    raise ValueError("Duplicate geography " + key)
                rows[key] = dict(zip(names, parts))
    if set(rows) != set(IDS):
        raise ValueError("Missing geography")
    return rows


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 extract.py acsdt5y2024-b08201.dat Geos20245YR.txt")
    counts, geos = subset(sys.argv[1], TABLE), subset(sys.argv[2], GEO)
    with Path(__file__).with_name("households.csv").open("w", encoding="utf-8", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["GEO_ID", "NAME", *KEYS])
        for key in IDS:
            w.writerow([key, geos[key]["NAME"], *(counts[key][k] for k in KEYS)])
