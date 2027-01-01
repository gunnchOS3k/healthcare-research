"""Read-only source checks and deterministic exports."""
import csv
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo
from fractions import Fraction

ROOT = Path(__file__).resolve().parent
PILOT = ROOT.parent.parent / 'outreach'
FILES = {'PH-04':'areas.csv','CP-03':'referrals.csv','HE-05':'tasks.csv'}


def verify():
    for item in (ROOT/'freeze.sha256').read_text().splitlines():
        digest,filename = item.split('  ')
        if sha256((ROOT/filename).read_bytes()).hexdigest()!=digest:
            raise ValueError('Input changed: '+filename)


def read(p):
    with p.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def fixture(key):
    return PILOT/key/'inputs'/FILES[key]


def data(key):
    rows = [tuple(r.values()) for r in read(fixture(key))]
    if len(rows)!=len(set(r[0] for r in rows)):
        raise ValueError('Repeated label')
    return rows


def export(out,key,columns,rows):
    fields = columns.split()
    with (out/(key+'.csv')).open('x',encoding='utf-8',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(fields)
        for row in rows:
            if len(row)!=len(fields):
                raise ValueError((key,row))
            w.writerow(map(display,row))


def display(x):
    return round(float(x),6) if isinstance(x,Fraction) else x


def match(name,rows):
    reference = read(PILOT/'results'/(name+'.csv'))
    if len(rows)!=len(reference):
        raise ValueError((name,len(rows),len(reference)))
    for i,(r,x) in enumerate(zip(rows,reference),1):
        if [str(display(v)) if v is not None else '' for v in r]!=list(x.values()):
            raise ValueError((name,i,r,x))
    return name,len(rows),len(reference)


def packet(dest):
    with ZipFile(dest,'x') as archive:
        for project,name in FILES.items():
            item = ZipInfo(project+'/'+name,date_time=(2027,1,1,0,0,0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item,fixture(project).read_bytes())
