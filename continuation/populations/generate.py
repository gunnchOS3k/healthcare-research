"""Fictional demand traces, independent seed per study."""
import csv
import random
from pathlib import Path
import argparse


def save(folder):
    for k in ('SP-02','SP-04'):
        base=folder/k/'inputs'
        base.mkdir(parents=True,exist_ok=True)
        with (base/'schedule.csv').open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            if k=='SP-02':
                g=random.Random(42002)
                w.writerow(['day','request','nights'])
                for d in range(1,121):
                    for i in range(1,1+g.randint(2,5)+2*int(41<=d<=80)):
                        w.writerow([d,i,g.randint(2,4)])
            else:
                g=random.Random(42004)
                w.writerow(['day','shift','absent','task','minutes'])
                for d in range(1,85):
                    for shift in ('early','late'):
                        away=g.choice([0]*7+[1,1,2])
                        for i in range(1,g.randint(3,6)+int(shift=='early')):
                            w.writerow([d,shift,away,i,g.choice([20,30,45,60])])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    save(p.parse_args().folder)
