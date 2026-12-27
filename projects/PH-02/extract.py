"""Recreate the PH-02 input from four pinned Census releases, with no network."""
import argparse
import csv
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
HASHES = {
    "computers": "c9a43c129ebd109e810fbdcfbf3f8c8eecdf3e71400c169337d011e5827c682b",
    "internet": "12446ff0691b8818f5908cdc398817361772c5b3078c506d0409adc9c841840b",
    "names": "b87a1d1a4db9f826d0d133d20cbf7d011932f9ec2cfa74eacf8c9cf387aea344",
    "points": "518f06ef964386d68e862abd1c257a9f15a0294dd242876c57ce3cef77b64e23",
}
PREFIXES = ("1400000US18089", "1400000US18091", "1400000US18127")
FIELD_PAIRS = (("B28001", "001"), ("B28001", "011"), ("B28002", "001"),
               ("B28002", "004"), ("B28001", "006"), ("B28002", "006"))
COLUMNS = [f"{table}_{m}{line}" for table,line in FIELD_PAIRS for m in "EM"]
COLUMNS.extend(["B28002_E003", "B28002_E012", "B28002_E013"])


def checked_rows(path, source):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != HASHES[source]:
        raise ValueError("Source bytes differ from the pinned release for " + source)
    gazetteer = source == "points"
    separator = "\t" if gazetteer else "|"
    rows = {}
    with path.open(encoding="latin1", newline="") as f:
        fields = f.readline().strip().split(separator)
        index = fields.index("GEOID" if gazetteer else "GEO_ID")
        for line in f:
            cells = line.rstrip("\r\n").split(separator)
            key = ("1400000US" if gazetteer else "") + cells[index]
            if key.startswith(PREFIXES):
                if key in rows:
                    raise ValueError("Duplicate tract " + key)
                rows[key] = dict(zip(fields, cells))
    if len(rows) != 206:
        raise ValueError("Incomplete geography set for " + source)
    return rows


def extract(paths, output):
    computers, internet, names, points = (checked_rows(paths[k], k) for k in HASHES)
    if not computers.keys() == internet.keys() == names.keys() == points.keys():
        raise ValueError("Census sources have different tract identifiers")
    output.mkdir(parents=True, exist_ok=True)
    with (output / "tracts.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["GEO_ID", "NAME", "lat", "lon", *COLUMNS])
        for key in sorted(names):
            row = {**computers[key], **internet[key]}
            point = points[key]
            writer.writerow([key, names[key]["NAME"], point["INTPTLAT"], point["INTPTLONG"].strip(),
                             *(row[k] for k in COLUMNS)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in HASHES:
        parser.add_argument(name, type=Path)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    extract(vars(args), args.output)
