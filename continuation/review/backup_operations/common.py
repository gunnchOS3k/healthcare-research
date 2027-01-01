"""Deterministic local records for fictional continuity exercises."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo
import csv

ROOT = Path(__file__).resolve().parent
PILOT = ROOT.parent.parent/'continuity'
FILES = ('HC-04/demand','HC-05/reports','HG-03/paper','HG-03/restored')


def check():
    for line in (ROOT/'freeze.sha256').read_text().splitlines():
        h,p = line.split('  ')
        if sha256((ROOT/p).read_bytes()).hexdigest()!=h:
            raise ValueError('Input changed: '+p)


def read(p):
    with p.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def source(k):
    study,table = k.split('/')
    return PILOT/study/'inputs'/(table+'.csv')


def data(k):
    return read(source(k))


def control(name,rows):
    prior = read(PILOT/'results'/(name+'.csv'))
    if len(rows)!=len(prior):
        raise ValueError((name,len(rows),len(prior)))
    for i,(new,old) in enumerate(zip(rows,prior),1):
        if [str(v) if v is not None else '' for v in new]!=list(old.values()):
            raise ValueError((name,i,new,old))
    return name,len(rows),len(prior)


def export(out,name,fields,rows):
    with (out/(name+'.csv')).open('x',encoding='utf-8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        names = fields.split()
        writer.writerow(names)
        for row in rows:
            if len(row)!=len(names):
                raise ValueError((name,row))
            writer.writerow(round(v,6) if isinstance(v,float) else v for v in row)


def packet(out):
    with ZipFile(out/'inputs.zip','x') as z:
        for key in FILES:
            item = ZipInfo(key+'.csv',(2027,1,1,0,0,0))
            item.create_system = 3
            item.external_attr = 0o100644<<16
            z.writestr(item,source(key).read_bytes())
