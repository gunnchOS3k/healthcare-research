"""Reproduce the small working files from pinned Census inputs. Uses no network."""
import argparse
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TABLE = "2f64e698223ba83f97b67dde4a34961a02f230e0359ffc69b9657b89a3df6b4d"
GEO = "b87a1d1a4db9f826d0d133d20cbf7d011932f9ec2cfa74eacf8c9cf387aea344"
GAZ = "518f06ef964386d68e862abd1c257a9f15a0294dd242876c57ce3cef77b64e23"
IDS = ["1600000US1714000", "0500000US18089", "0500000US18127", "0500000US18091"]
PREFIXES = tuple("1400000US" + k[-5:] for k in IDS[1:])
KEYS = ["B08201_E001", "B08201_M001", "B08201_E002", "B08201_M002"]


def check(path, expected):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    if h.hexdigest() != expected:
        raise ValueError(f"File {path} differs from pinned Census release. Review before updating.")


def subset(path, expected):
    check(path, expected)
    rows = {}
    with open(path, encoding="latin1", newline="") as f:
        names = f.readline().strip().split("|")
        idx = names.index("GEO_ID")
        for line in f:
            parts = line.rstrip("\r\n").split("|")
            key = parts[idx]
            if key in IDS or key.startswith(PREFIXES):
                if key in rows:
                    raise ValueError("Duplicate geography " + key)
                rows[key] = dict(zip(names, parts))
    if not set(IDS).issubset(rows) or len(rows) != 210:
        raise ValueError("Unexpected geography coverage")
    return rows


def coordinates(path):
    check(path, GAZ)
    points = {}
    with open(path, encoding="latin1") as f:
        for r in csv.DictReader((line.rstrip() for line in f), delimiter="\t"):
            key = "1400000US" + r["GEOID"]
            if key.startswith(PREFIXES):
                if key in points:
                    raise ValueError("Duplicate tract point")
                points[key] = (r["INTPTLAT"], r["INTPTLONG"])
    return points


def save(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def extract(table, locations, gazetteer, output):
    counts, geos, points = subset(table, TABLE), subset(locations, GEO), coordinates(gazetteer)
    if set(counts) != set(geos) or set(points) != set(counts) - set(IDS):
        raise ValueError("Geography keys do not match")
    output.mkdir(parents=True, exist_ok=True)
    save(output / "households.csv", ["GEO_ID", "NAME", *KEYS],
         ([key, geos[key]["NAME"], *(counts[key][k] for k in KEYS)] for key in IDS))
    groups = []
    for key in IDS:
        for label, line in zip(["1", "2", "3", "4+"], [7, 13, 19, 25]):
            fields = [f"B08201_{m}{i:03d}" for i in (line, line+1) for m in "EM"]
            groups.append([key, label, *(counts[key][k] for k in fields)])
    save(output / "sizes.csv", ["GEO_ID", "size", "households", "households_moe",
                                "no_vehicle", "no_vehicle_moe"], groups)
    save(output / "tracts.csv", ["GEO_ID", "NAME", "lat", "lon", *KEYS],
         ([key, geos[key]["NAME"], *points[key], *(counts[key][k] for k in KEYS)]
          for key in sorted(points)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("table", "locations", "gazetteer"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--output", type=Path, default=ROOT)
    args = parser.parse_args()
    extract(args.table, args.locations, args.gazetteer, args.output)
