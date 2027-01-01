"""Synthetic input construction. Compare to the archived files before changing anything."""
from pathlib import Path
from random import Random
import argparse
import csv

SIZES = {'OR-02':80,'OR-03':40,'PE-02':60}
LABELS = {'OR-02':'jitter reception processing review',
          'OR-03':'absence_draw reachable window_h',
          'PE-02':'deviation repeat desk reentry review'}


def fixture(key):
    for d in range(1,61):
        rng = Random({'OR-02':10500000,'OR-03':10600000,'PE-02':10700000}[key]+d)
        for i in range(1,SIZES[key]+1):
            n = rng.randint
            if key=='OR-02':
                values = n(0,4),n(3,8),n(9,15),n(4,7)
            elif key=='OR-03':
                values = n(1,100),int(n(1,4)>1),rng.choice([24,48,72,168])
            else:
                values = n(-10,10),n(0,1),n(3,7),n(3,6),n(9,17)
            yield (d,i,*values)


def save(dest):
    for key in SIZES:
        folder = dest/key/'inputs'
        folder.mkdir(parents=True,exist_ok=True)
        with (folder/'requests.csv').open('w',newline='') as f:
            writer = csv.writer(f,lineterminator='\n')
            writer.writerow(['day','id']+LABELS[key].split())
            writer.writerows(fixture(key))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    save(p.parse_args().folder)
