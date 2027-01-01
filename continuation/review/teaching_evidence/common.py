"""Private educational fixtures, integrity and exact local output handling."""
import csv
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo
from scripts import blind

ROOT = Path(__file__).resolve().parent
PILOT = ROOT.parent.parent/'training'
FILES = ('HE-02/attendance.csv','HE-03/practice.csv','HE-03/queue.csv','HE-04/case.md',
         'HE-04/responses.csv','HE-04/stimuli.csv')


def check():
    for line in (ROOT/'freeze.sha256').read_text().splitlines():
        h,name = line.split('  ')
        if sha256((ROOT/name).read_bytes()).hexdigest()!=h:
            raise ValueError('Changed source '+name)
    if blind()!=(ROOT/'stimuli.csv').read_bytes():
        raise ValueError('Stimulus regeneration failed')


def source(k):
    study,name = k.split('/')
    return ROOT/name if name=='stimuli.csv' else PILOT/study/'inputs'/name


def read(path):
    with path.open(encoding='utf-8',newline='') as stream:
        return list(csv.DictReader(stream))


def data(k):
    return read(source(k))


def control(name,rows):
    prior = read(PILOT/'results'/(name+'.csv'))
    if len(rows)!=len(prior):
        raise ValueError((name,len(rows),len(prior)))
    for i,(row,old) in enumerate(zip(rows,prior),1):
        if list(map(str,row))!=list(old.values()):
            raise ValueError((name,i,row,old))
    return name,len(rows),len(prior)


def export(out,name,keys,rows):
    with (out/(name+'.csv')).open('x',encoding='utf-8',newline='') as stream:
        w = csv.writer(stream,lineterminator='\n')
        fields = keys.split()
        w.writerow(fields)
        for r in rows:
            if len(r)!=len(fields):
                raise ValueError((name,r))
            w.writerow(r)


def packet(out):
    with ZipFile(out/'inputs.zip','x') as z:
        for k in FILES:
            item = ZipInfo(k,(2027,1,1,0,0,0))
            item.create_system = 3
            item.external_attr = 0o100644<<16
            z.writestr(item,source(k).read_bytes())
