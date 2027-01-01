"""Assemble blind inputs independently of the holding model and results."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse
import csv
import hashlib
import io
import math
import random

HERE = Path(__file__).resolve().parent
BASES = {'requests_control.csv':2027010100,'requests_new.csv':140602700}
CELLS = ((1,'uniform',1),(1,'uniform',0.8),(1.25,'uniform',0.8),(1.25,'mixture',0.8))
HEADER = ('rate','day','ident','arrival','intake','uniform','mixture')


def arrivals(base):
    for rate in (1,1.25):
        for day in range(1,901):
            count,times,intake,stay = [random.Random(base+4*day+k) for k in range(4)]
            index = 0
            for start,length,per_hour in ((0,120,4),(120,240,6),(360,120,4)):
                bound = math.exp(-(length/60)*per_hour*rate)
                n = 0
                product = 1
                while True:
                    product *= count.random()
                    if product<=bound:
                        break
                    n += 1
                clocks = sorted(start+length*times.random() for _ in range(n))
                for time in clocks:
                    duration = 12+12*intake.random()
                    v = stay.random()
                    yield (rate,day,index,time,duration,30+60*v,40 if v<.8 else 140)
                    index += 1


def metadata(name):
    z = ZipInfo(name,(2027,1,1,0,0,0))
    z.compress_type = ZIP_DEFLATED
    z.create_system = 3
    z.external_attr = 0o100644 << 16
    return z


def write_rows(z,name,head,rows):
    with z.open(metadata(name),'w') as f:
        with io.TextIOWrapper(f,encoding='utf-8',newline='') as buf:
            w = csv.writer(buf,lineterminator='\n')
            w.writerow(head)
            w.writerows(rows)


def assemble(dest):
    digest = (HERE/'input.sha256').read_text().splitlines()[0].split()[0]
    if hashlib.sha256((HERE/'design.md').read_bytes()).hexdigest()!=digest:
        raise ValueError('Original protocol changed')
    with ZipFile(dest,'x') as z:
        z.writestr(metadata('START.md'),(HERE/'practice_start.md').read_bytes())
        z.writestr(metadata('design.md'),(HERE/'design.md').read_bytes())
        write_rows(z,'cells.csv',('rate','shape','scale'),CELLS)
        for name,base in BASES.items():
            write_rows(z,name,HEADER,arrivals(base))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path,nargs='?',default=HERE/'A02-practice.zip')
    assemble(p.parse_args().destination)
