"""Hold four, changing only the release window. Unit queues, with direct count checks in tests."""
from desks import D,REF,render,receipts,verify
from pathlib import Path
import csv,hashlib
def release(events,rule):
    if rule not in ('carry','last','daily'):raise ValueError(rule)
    stock=100
    lost_m=lost_p=wait=back=0
    for index,(n,inbound) in enumerate(events):
        stock+=inbound
        p=n//4;m=n-p
        later=rule=='daily' or (rule=='last' and index==len(events)-1)
        queue=0
        for _ in range(m):
            if stock>4:stock-=1
            elif later and queue<stock:queue+=1
            else:lost_m+=1
        wait+=queue
        for _ in range(p):
            if stock:stock-=1
            else:lost_p+=1
        for _ in range(queue):
            if stock:
                back+=1;stock-=1
            else:lost_m+=1
    return (lost_m,lost_p,lost_m+lost_p,stock,wait,back)
def results():
    verify()
    for row in (D/'close.sha256').read_text().splitlines():
        sig,file=row.split()
        if hashlib.sha256((D/file).read_bytes()).hexdigest()!=sig:raise ValueError(file)
    cases=['carry','last','daily']
    output=[['season']+[c+'_'+m for c in cases for m in ['AM','PM','total','end','pending','returned']]]
    with REF.open() as f:
        for r in csv.DictReader(f):
            if len(output)>1024:break
            if tuple(r[k] for k in ['copy_pct','persist_pct','rule','policy'])!=('0','0','pooled','split-90'):raise ValueError('scope')
            events=receipts(r)
            output.append([int(r['season'])]+[x for c in cases for x in release(events,c)])
    totals=[['rule','AM_missed','PM_missed','total_missed','end','pending','returned','PM_worse_than_carry','PM_better_than_carry','overall_better_than_carry']]
    for j,c in enumerate(cases):
        a=1+6*j
        totals.append([c]+[sum(x[t] for x in output[1:]) for t in range(a,a+6)]+[sum(x[a+1]>x[2] for x in output[1:]),sum(x[a+1]<x[2] for x in output[1:]),sum(x[a+2]<x[3] for x in output[1:])])
    return {'release.csv':render(totals),'release_seasons.csv':render(output)}
if __name__=='__main__':
    for f,v in results().items():
        file=D/f
        if file.exists():
            if file.read_bytes()!=v.encode():raise ValueError(f)
        else:
            with file.open('x') as dst:dst.write(v)
