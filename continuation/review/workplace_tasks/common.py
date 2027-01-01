"""Private inputs and deterministic exports."""
import csv
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo

ROOT = Path(__file__).resolve().parent
MOVE = ROOT.parent.parent/'movement'
WORK = ROOT.parent.parent/'ergonomics'
FILES = {'WR-05/signals.csv':MOVE/'WR-05/inputs/signals.csv',
         'WR-05/scoring/labels.csv':MOVE/'WR-05/inputs/labels.csv',
         'HW-05/work.csv':WORK/'HW-05/inputs/work.csv',
         'EX-03/entries.csv':WORK/'EX-03/inputs/entries.csv'}


def verify():
    for line in (ROOT/'freeze.sha256').read_text().splitlines():
        digest,path = line.split('  ')
        if sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError(path)


def read(path):
    with path.open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def numeric(name):
    return [tuple(map(int,r.values())) for r in read(FILES[name])]


def val(v):
    return round(v,6) if isinstance(v,float) else v


def export(out,name,fields,rows):
    with (out/(name+'.csv')).open('x',newline='',encoding='utf-8') as f:
        w = csv.writer(f,lineterminator='\n')
        cols = fields.split()
        w.writerow(cols)
        for r in rows:
            if len(r)!=len(cols):
                raise ValueError((name,r))
            w.writerow(map(val,r))


def match(parent,name,rows):
    old = read(parent/'results'/(name+'.csv'))
    if len(old)!=len(rows):
        raise ValueError((name,len(old),len(rows)))
    for i,(a,b) in enumerate(zip(old,rows),1):
        if list(a.values())!=[str(val(v)) for v in b]:
            raise ValueError((name,i,a,b))
    return name,len(rows),len(old)


def packet(out):
    with ZipFile(out/'inputs.zip','x') as z:
        for label,path in FILES.items():
            info = ZipInfo(label,(2027,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644<<16
            z.writestr(info,path.read_bytes())
