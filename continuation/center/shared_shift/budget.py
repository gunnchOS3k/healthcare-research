"""Independent training frontier by cumulative completions, load and shifts."""
import sys
from collections import Counter
from pathlib import Path
from shifts import read,dump,inputs,PATTERNS,verify

def frontier(weeks,waits,maxdelay=2):
    # For each W count, another weekday pattern cannot improve future academic
    # states. Keep the least-cost placement of that count for this week.
    best={(0,0,0):(0,())}
    requested=[0]
    for w,h,c,r in weeks:
        requested.append(requested[-1]+r)
        options=[]
        for n in range(4):
            seats=(h+12-8-c)//4-n
            if seats<0:continue
            value,word=min((waits[w,p],p) for p in PATTERNS if p.count('W')==n)
            options.append((n,seats,value,word))
        nxt={}
        for (done,delay,used),(cost,path) in best.items():
            for n,seats,value,word in options:
                complete=min(requested[w],done+seats)
                if complete<requested[max(0,w-maxdelay)]:continue
                state=(complete,delay+requested[w]-complete,used+n)
                entry=(cost+value,path+(word,))
                if state not in nxt or entry<nxt[state]:nxt[state]=entry
        best=nxt
    return sorted((cost,delay,used,path) for (done,delay,used),(cost,path) in best.items() if done==requested[-1])

def select(out):
    verify('selected.sha256')
    demand,_=inputs()
    scores=Counter()
    for r in read('training/weeks.csv'):
        scores[int(r['week']),r['plan']]+=int(r['wait'])
    results=frontier(demand,scores)
    ref={r['rule']:int(r['wait']) for r in read('training/decisions.csv') if r['wait']}
    assert results[0][0]==ref['limit2']
    rows=[]
    for bound in (20,39):
        found=False
        for limit in range(7,28):
            valid=[a for a in results if a[1]<=limit and a[2]<=bound]
            x=dict(max_ward=bound,budget=limit,feasible=int(bool(valid)))
            if valid:
                wait,delay,used,path=valid[0]
                hit=2*wait<=ref['clear']+ref['limit2']
                x.update(wait=wait,block_weeks=delay,ward_shifts=used,calendar=' '.join(path),half=int(hit),first=int(hit and not found))
                found|=hit
            else:x.update(wait='',block_weeks='',ward_shifts='',calendar='',half='',first='')
            rows.append(x)
    dump(out,rows)
if __name__=='__main__':select(Path(sys.argv[1]))
