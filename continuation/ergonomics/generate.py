"""Fictional workload fixtures."""
from pathlib import Path
import random
import argparse
import csv


def save(folder):
    for k,filename in [('HW-05','work'),('EX-03','entries')]:
        p = folder/k/'inputs'
        p.mkdir(exist_ok=True,parents=True)
        with (p/(filename+'.csv')).open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            if k=='HW-05':
                w.writerow(['block','break','scheduling','review'])
                g=random.Random(57005)
                for i in range(1,33):
                    w.writerow([i,int(i in (9,17,18,26)),g.randint(10,15),g.randint(8,15)])
            else:
                w.writerow('month entry draw manual_s hands_free_s verify_s outage mismatch'.split())
                g=random.Random(57003)
                for month in range(1,13):
                    for entry in range(1,201):
                        w.writerow([month,entry,g.randint(1,100),g.randint(75,105),g.randint(25,45),
                                    g.randint(12,22),int(g.random()<.08),int(g.random()<.20)])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    save(p.parse_args().folder)
