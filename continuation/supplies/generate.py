"""Generate the two timing histories with no external inputs."""
import csv
from pathlib import Path
import argparse
import random


def save(p):
    for key in ('SC-02','SC-04'):
        (p/key/'inputs').mkdir(parents=True,exist_ok=True)
    g=random.Random(420208)
    with (p/'SC-02/inputs/orders.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['day','need','due','shock'])
        for d in range(1,85):
            w.writerow([d,g.randint(8,12),70*int(d%7==1),int(d in (8,29,36,78))])
    g=random.Random(420408)
    with (p/'SC-04/inputs/bids.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['vendor','unit_usd','month','ordered','on_time','unknown'])
        for k,c in zip('ABC',[90,97,105]):
            for m in range(1,13):
                n=g.randint(35,70)
                late=g.randint(*{'A':(4,8),'B':(1,5),'C':(0,2)}[k])
                unknown=g.randint(0,3) if k!='C' else 0
                w.writerow([k,c,m,n,n-late-unknown,unknown])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    save(p.parse_args().folder)
