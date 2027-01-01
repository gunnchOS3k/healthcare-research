"""Local I/O only. Each study retains its separate records."""
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONT = ROOT.parents[1]


def require(valid, cause):
    if not valid:
        raise ValueError(cause)


def freeze():
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        digest,path = line.split()
        require(sha256((ROOT/path).read_bytes()).hexdigest()==digest,'Input mismatch '+path)


def read(path):
    with path.open(newline='') as src:
        return list(csv.DictReader(src))


def encode(rows):
    stream = StringIO()
    writer = csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()
