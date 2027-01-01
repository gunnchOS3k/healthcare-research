"""Frozen inputs and normalized CSV exports. All records are fictional."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PILOT = ROOT.parent.parent / 'planning'


def check_inputs():
    for line in ((ROOT / 'freeze.sha256').read_text() + (ROOT / 'boundary.sha256').read_text()).splitlines():
        digest, name = line.split('  ')
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Source changed: ' + name)


def read(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def source(study, table):
    return read(PILOT / study / 'inputs' / (table + '.csv'))


def put(out, name, fields, records):
    names = fields.split()
    with (out / (name + '.csv')).open('x', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(names)
        for r in records:
            if len(r) != len(names):
                raise ValueError((name,r))
            w.writerow(r)


def confirm(label, records):
    refs = read(PILOT / 'results' / (label + '.csv'))
    actual = [list(map(str,r)) for r in records]
    if len(refs) != len(actual):
        raise ValueError((label,len(refs),len(actual)))
    for i, (a,b) in enumerate(zip(refs,actual), start=1):
        if list(a.values()) != b:
            raise ValueError((label,i,a,b))
    return (label,len(refs),len(actual))
