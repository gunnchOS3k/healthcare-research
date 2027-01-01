"""Descriptive follow-up after the weekly pattern of losses was noticed."""
import csv,sys
from pathlib import Path
from collections import defaultdict
from statistics import mean,stdev
from math import sqrt
from shifts import D,read,dump
def contrast(out):
    clear=next(r['calendar'] for r in read('training/decisions.csv') if r['rule']=='clear')
    plans={'clear':clear.split(),**{r['max_ward']+'-'+r['budget']:r['calendar'].split()
            for r in read('budgets.csv') if r['feasible']=='1'}}
    data={(int(r['q']),int(r['week']),r['plan']):int(r['wait']) for r in read('frontier/weeks.csv')}
    rows=[]
    for x,y in [(name,'clear') for name in plans if name!='clear']+[('20-11','39-10')]:
        for week in range(14):
            scope=[week] if week else list(range(1,14))
            changes=[sum(data[q,w,plans[x][w-1]]-data[q,w,plans[y][w-1]] for w in scope)/(36*len(scope)) for q in range(192,320)]
            m=mean(changes);e=1.96*stdev(changes)/sqrt(128)
            rows.append(dict(left=x,right=y,week=week or 'all',left_shift=plans[x][week-1] if week else '',
                          right_shift=plans[y][week-1] if week else '',mean=round(m,6),low=round(m-e,6),
                          high=round(m+e,6),worse=sum(a>0 for a in changes),tied=changes.count(0)))
    dump(out,rows)
if __name__=='__main__':contrast(Path(sys.argv[1]))
