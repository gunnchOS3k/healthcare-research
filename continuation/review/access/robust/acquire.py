"""Optional acquisition, with in-memory national data. No network unless --fetch."""
import argparse
import csv
import hashlib
import io
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = 'https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/'
CODES = ('18089', '18091', '18127', '18097')
PREFIXES = tuple('1400000US' + c for c in CODES)
TABLES = {'B28001': (1, 6, 11), 'B28002': (1, 3, 4, 6, 12, 13), 'B28003': range(1, 7)}
FIELDS = ['GEO_ID'] + [f'{t}_{m}{i:03d}' for t, lines in TABLES.items() for i in lines for m in 'EM']
SOURCE = ROOT / 'tract_counts.csv'


def require(ok, desc):
    if not ok:
        raise ValueError(desc)


def verify_manifest(path):
    for line in path.read_text().splitlines():
        expected, name = line.split()
        actual = hashlib.sha256((path.parent / name).read_bytes()).hexdigest()
        require(actual == expected, f'Input mismatch for {name}')


def from_bytes(data, table):
    found = {}
    stream = io.BytesIO(data)
    headers = stream.readline().decode('latin1').strip().split('|')
    idx = headers.index('GEO_ID')
    fields = {k: headers.index(k) for k in FIELDS if k.startswith(table)}
    prefixes = tuple(p.encode() for p in PREFIXES)
    for line in stream:
        pieces = line.rstrip(b'\n\r').split(b'|')
        if not pieces[idx].startswith(prefixes):
            continue
        key = pieces[idx].decode()
        require(key not in found, f'Duplicate {key}')
        found[key] = {k: pieces[i].decode().strip() for k, i in fields.items()}
    require(all(any(k.startswith(p) for k in found) for p in PREFIXES), 'County missing')
    return found


def rebuild(raw=None):
    verify_manifest(ROOT / 'design.sha256')
    refs = (ROOT / 'national.sha256').read_text().splitlines()
    require(len(refs) == 3, 'Bad release pin count')
    combined = {}
    for table, line in zip(TABLES, refs):
        digest, name = line.split()
        require(name == f'acsdt5y2024-{table.lower()}.dat', 'Unexpected release name')
        data = (raw / name).read_bytes() if raw else subprocess.run(
            ['curl', '--fail', '--silent', '--show-error', '--retry', '2', '--max-time', '180', URL + name],
            check=True, stdout=subprocess.PIPE).stdout
        require(hashlib.sha256(data).hexdigest() == digest, f'Raw release mismatch in {name}')
        print(name, len(data), 'bytes, SHA-256 verified')
        part = from_bytes(data, table)
        del data
        if not combined:
            combined = {k: {'GEO_ID': k} for k in part}
        require(part.keys() == combined.keys(), f'Geography mismatch {name}')
        for k, one in part.items():
            combined[k].update(one)
    result = io.StringIO()
    writer = csv.DictWriter(result, FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(combined[k] for k in sorted(combined))
    return result.getvalue().encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument('--fetch', action='store_true', help='Read three public HTTPS files from Census')
    src.add_argument('--raw', type=Path, help='Local folder containing the three national files')
    args = parser.parse_args()
    content = rebuild(args.raw)
    if SOURCE.exists():
        require(SOURCE.read_bytes() == content, 'Extract differs')
        print('Identical extract', SOURCE.name)
    else:
        with SOURCE.open('xb') as out:
            out.write(content)
        print('Created', SOURCE.name)
    print('Selected tract rows', content.count(b'\n') - 1)
