from shifts import read,dump,D,PATTERNS
from collections import Counter
from pathlib import Path
import sys

def retime(root):
    scores=Counter()
    for r in read(root/'weeks.csv'):scores[int(r['week']),r['plan']]+=int(r['wait'])
    path=next(r['calendar'].split() for r in read(root/'decisions.csv') if r['rule']=='clear')
    out=[]
    for w,p in enumerate(path,1):
        best=min((scores[w,a],a) for a in PATTERNS if a.count('A')==p.count('A'))
        out.append(dict(week=w,clear=p,retimed=best[1],clear_wait=scores[w,p],retimed_wait=best[0]))
    dump(root/'retime.csv',out)
if __name__=='__main__':retime(Path(sys.argv[1]).resolve())
