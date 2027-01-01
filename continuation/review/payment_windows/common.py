import csv
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE/'../../revenue'


def read(filename):
    with (BASE/filename).open() as f:
        return list(csv.DictReader(f))


def months(filename):
    data = [tuple(map(int,r.values())) for r in read(filename)]
    if [a[0] for a in data]!=list(range(1,13)) or any(min(x)<0 for x in data):
        raise ValueError('Invalid calendar')
    return data


def check(old,actual):
    if len(old)!=len(actual):
        raise ArithmeticError('Control length')
    for x,y in zip(old,actual):
        if str(x)!=str(y) and abs(Decimal(str(x))-Decimal(str(y)))>Decimal('0.00000051'):
            raise ArithmeticError((old,actual))


def save(folder,name,header,rows):
    with (folder/name).open('x',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)
