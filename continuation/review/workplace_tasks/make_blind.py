"""Separate learner material and assessor-only references for the original motion exercise."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile,ZipInfo,ZIP_STORED
import argparse
import csv
import io

from common import ROOT,FILES,read,verify

# Opaque, randomly assigned codes and reassigned column positions, fixed for offline replay.
# This generator and all mappings stay with the assessor.
ASSIGNMENT = (
    ('R401981','vary-0-A'),
    ('R969746','fixed-20-A'),
    ('R249245','vary-20-B'),
    ('R418941','fixed-0-B'),
    ('R111238','vary-20-A'),
    ('R717658','fixed-0-A'),
    ('R501131','fixed-20-B'),
    ('R628806','vary-0-B'),
)
TASK = """Count peaks in synthetic readings

1. Open readings.csv. Each column after index is an independent series.
   Keep sample indices in ascending order. Use the same rule in every column.
2. First read each column from beginning to end without a break. Find runs of
   consecutive readings strictly above 0.5. Choose the first index of the
   largest reading in each run.
3. Accept the first candidate. Then require a gap of at least 5 samples from
   the last accepted candidate. Record accepted indices. Repeat independently
   for minimum gaps of 11 and 22 samples.
4. Repeat using separate chunks of 20, 100 and 300 samples. For each size,
   start at index zero or put a short first chunk of 5 or 10 samples before
   the regular chunks. Keep the last partial chunk. Restart the run and gap
   rules at each new chunk. Record indices in the original column coordinates.
5. Save one line per column and setting with column code, minimum gap, chunk
   size (whole for the first run), first chunk override (0 if none), count
   and accepted indices. Identify a change and explain why it might occur.
   Keep this first attempt unchanged and return it for review.

Use only these invented readings. A count by itself cannot establish accuracy.
"""


def validate():
    verify()
    protected = dict(line.split('  ')[::-1] for line in (ROOT/'proof.sha256').read_text().splitlines())
    for path in ('results/errors.csv','results/event_labels.csv'):
        if sha256((ROOT/path).read_bytes()).hexdigest()!=protected[path]:
            raise ValueError('Changed reference '+path)


def masked():
    values = {name:[] for _,name in ASSIGNMENT}
    for r in read(FILES['WR-05/signals.csv']):
        col = values[r['trace']]
        if int(r['sample'])!=len(col):
            raise ValueError('Invalid index order')
        col.append(r['value'])
    if len({len(y) for y in values.values()})!=1:
        raise ValueError('Unequal lengths')
    out = io.StringIO()
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow(['index',*(code for code,_ in ASSIGNMENT)])
    for n,items in enumerate(zip(*(values[name] for _,name in ASSIGNMENT))):
        writer.writerow([n,*items])
    return out.getvalue().encode('ascii')


def key(path):
    with path.open('x',encoding='ascii',newline='') as stream:
        writer = csv.writer(stream,lineterminator='\n')
        writer.writerow('code original minimum_gap chunk first_override truth counted missed duplicates quiet'.split())
        reference = read(ROOT/'results/errors.csv')
        for code,name in ASSIGNMENT:
            for r in reference:
                if r['trace']==name:
                    width = 'whole' if r['window_s']=='60' else int(r['window_s'])*20
                    writer.writerow([code,name,round(float(r['separation_s'])*20),width,r['offset_samples'],
                                     *(r[k] for k in ('truth','counted','missed','duplicates','quiet'))])


def build(out):
    validate()
    out.mkdir(exist_ok=True,parents=True)
    if any((out/p).exists() for p in ('Blind.zip','Blind-key.csv')):
        raise FileExistsError('Use a fresh directory')
    with ZipFile(out/'Blind.zip','x') as archive:
        for name,payload in [('START.txt',TASK.encode('ascii')),('readings.csv',masked())]:
            part = ZipInfo(name,(2027,1,1,0,0,0))
            part.create_system = 3
            part.external_attr = 0o100644<<16
            part.compress_type = ZIP_STORED
            archive.writestr(part,payload)
    key(out/'Blind-key.csv')


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT)
    build(p.parse_args().output)
