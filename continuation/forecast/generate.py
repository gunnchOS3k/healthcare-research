"""Synthetic evidence only."""
import csv
import random
import argparse
from pathlib import Path

SITES = {'Atlas':(45,7,2),'Birch':(12,5,3),'Cove':(6,2,2),'Delta':(3,1,0)}


def save(folder):
    for k in ['AI-02','AI-03']:
        (folder/k/'inputs').mkdir(exist_ok=True,parents=True)
    with (folder/'AI-02/inputs/events.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('day id band flag_day future_flag event'.split())
        g=random.Random(12002)
        for d in range(1,301):
            for i in range(1,11):
                b=g.randrange(2)
                y=int(g.randrange(100)<10+20*b+10*(d>230))
                w.writerow([d,i,b,d+31,int(g.randrange(10)<1+8*y),y])
    with (folder/'AI-03/inputs/areas.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('day site demand'.split())
        g=random.Random(12004)
        for week in range(28):
            common=g.randint(-2,2)
            for site,(base,n,change) in SITES.items():
                for i in range(n):
                    y=base+common+(i%3)+g.randint(-3,3)+change*(week>=16)
                    w.writerow([week*7+i+1,site,max(0,y)])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    save(p.parse_args().folder)
