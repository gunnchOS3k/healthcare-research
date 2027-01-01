"""Optional starter for a clean-room attempt. Run in the unpacked folder."""
import csv,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(name):
    with (ROOT/name).open() as f:
        for row in csv.DictReader(f):
            yield {k:(None if v=='' else v if k=='visit' else int(v)) for k,v in row.items()}
def load(early,daily,seed):
    assert early in (9,16) and daily in (6,10,14) and seed in range(256)
    cohort=[v for v in read('opening.csv') if v.pop('early')==early]
    history=[v for v in read('cash.csv') if v.pop('early')==early]
    cohort.extend(v for v in read('arrivals.csv') if v.pop('seed')==seed and int(v['visit'][2:])<=daily)
    assert len({v['visit'] for v in cohort})==len(cohort)==12+early+3*daily
    return cohort,history
if __name__=='__main__':
    for line in (ROOT/'checksums.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    rows,charges=load(16,10,0)
    print('Loaded',len(rows),'visits and',len(charges),'prior daily charges.')
    # Work in a separate file. At minute 2880 identify released rooms and unplaced visits.
    # Write a day loop. Keep the true finish time on each resource even between ticks.
    # Simulate again on fresh rows for each rule, then join on (early, daily, seed).
