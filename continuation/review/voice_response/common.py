"""Read-only retained controls for three unrelated synthetic exercises."""
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
OPS = BASE/'escalation'
SURVEY = BASE/'outcomes'


def check(ok,why):
    if not ok:
        raise ValueError(why)


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def verify():
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        h,p = line.split()
        check(sha256((ROOT/p).read_bytes()).hexdigest()==h,'Input mismatch '+p)
    for project in ('PE-01','PE-04','HS-05'):
        source = SURVEY if project=='PE-01' else OPS
        check(read(source/'results'/(project+'.csv'))==read(BASE/'labs'/project/'comparison.csv'),
              'Practice copy differs '+project)


def encode(rows):
    stream = StringIO()
    w = csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue().encode()


def fmt(x):
    return f'{float(x):.6f}'
