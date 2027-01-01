"""Reproduce the fictional weekly stress fixture."""
import random
import csv
import sys


def records():
    for i in range(1,201):
        g=random.Random(820000+i)
        for t in range(1,53):
            yield [i,t,g.randint(1,100),g.randint(4,12)]


if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['annual_draw','week','threshold','repair_h'])
    w.writerows(records())
