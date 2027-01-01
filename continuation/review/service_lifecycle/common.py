"""Private local tables and input-only archive."""
from pathlib import Path
from zipfile import ZipInfo, ZipFile
from hashlib import sha256
import csv

ROOT = Path(__file__).resolve().parent
INPUT = ROOT.parent.parent / 'rollout'
FILES = ('DH-03/week.csv','DH-05/changes.csv','DH-05/features.csv',
         'RA-05/additions.csv','RA-05/dossier.csv')


def check():
    for line in (ROOT/'freeze.sha256').read_text().splitlines():
        digest,name = line.split('  ')
        if sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Changed source: '+name)


def path(name):
    study,table = name.split('/')
    return INPUT/study/'inputs'/table


def read(p):
    with p.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def source(name):
    return read(path(name))


def packet(dst):
    with ZipFile(dst,'x') as archive:
        for name in FILES:
            item = ZipInfo(name,date_time=(2027,1,1,0,0,0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item,path(name).read_bytes())


def put(out,name,fields,records):
    keys = fields.split()
    with (out/(name+'.csv')).open('x',encoding='utf-8',newline='') as f:
        target = csv.writer(f,lineterminator='\n')
        target.writerow(keys)
        for row in records:
            if len(row)!=len(keys):
                raise ValueError((name,row))
            target.writerow(row)


def confirm(name,records):
    rows = read(INPUT/'results'/(name+'.csv'))
    if len(rows)!=len(records):
        raise ValueError((name,len(rows),len(records)))
    for i,(r,x) in enumerate(zip(rows,records),1):
        if list(r.values())!=[str(v) for v in x]:
            raise ValueError((name,i,r,x))
    return name,len(rows),len(records)
