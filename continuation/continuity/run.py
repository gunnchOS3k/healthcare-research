"""Synthetic message accounting and scheduling workload. All operations offline."""
from pathlib import Path
from itertools import product
from collections import defaultdict
import argparse,csv,hashlib
ROOT=Path(__file__).resolve().parent


def load(key,file):
    with (ROOT/key/'inputs'/(file+'.csv')).open() as f:
        return list(csv.DictReader(f))


def put(out,key,header,rows):
    with (out/(key+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def satellite(loads,rate,lag,fee,value):
    if not loads or min(*loads,rate,lag,fee,value)<0 or not sum(loads):
        raise ValueError("Empty or invalid demand")
    h=len(loads)
    before=after=extra=0
    for i,n in enumerate(loads):
        served=min(n,rate) if i>=lag else 0
        before+=n*(h-i)
        after+=served+(n-served)*(h-i)
        if i<h-1:
            extra+=served
    cost=15+h*fee
    net=value*extra-cost
    return [net,extra,cost,int(net>0),round(before/sum(loads),4),round(after/sum(loads),4),loads[-1]+extra]


def backup(out):
    demand=load('HC-04','demand')
    rows=[]
    for p,h,r,t,c,v in product(('flat','surge'),(1,3,6),(0,8,10),(0,1),(5,20,40),(3,6,9)):
        batches=[int(x[p]) for x in demand[:h]]
        rows.append([f'{p} hours {h} rate {r} lag {t} fee {c} value {v}',*satellite(batches,r,t,c,v)])
    put(out,'HC-04','setting net_usd extra_on_time backup_usd worthwhile primary_hours with_backup_hours timely',rows)


def drain(reports,mode,task,buffer,rate):
    if rate<=0 or buffer<0:
        raise ValueError('Invalid link assumptions')
    needed=used=0
    times=[]
    for row in sorted(reports,key=lambda x:int(x['available_second'])):
        size=int(row[mode])
        needed+=size
        if used+size<=buffer:
            used+=size
            times.append(240-int(row['available_second'])+used/rate)
    n=len(times)
    return [needed,used,n,len(reports)-n,n if mode=='raw' or task=='aggregate' else 0,
            round(used/rate,4),round(sum(times)/n,4) if n else -1]


def storage(out):
    reports=load('HC-05','reports')
    rows=[]
    plot=['<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 690 340" font-family="sans-serif" fill="#20334a" font-size="15"><title>Transfer seconds and usable reports for aggregate task at 120 bytes per second</title><rect width="690" height="340" fill="white"/><text x="22" y="34" font-size="19">Aggregate task at 120 bytes/s · bar length shows transfer time</text>']
    for mode,task,b,r in product(('raw','summary'),('aggregate','trace'),(240,1200,1800,2400),(60,120,600)):
        result=drain(reports,mode,task,b,r)
        rows.append([f'{mode} {task} buffer {b} rate {r}',*result])
        if task=='aggregate' and r==120:
            y=63+31*(len(plot)-1)
            width=result[5]*14
            tint='#0d756b' if mode=='raw' else '#984813'
            plot.append(f'<text x="22" y="{y}">{mode} · {b} B</text><rect x="175" y="{y-13}" width="{width}" height="13" fill="{tint}"/><text x="{188+width}" y="{y}">{result[5]:g}s · {result[4]} usable</text>')
    (out/'drain.svg').write_text('\n'.join(plot+['</svg>']))
    put(out,'HC-05','setting bytes_needed bytes_used retained lost usable drain_seconds mean_delay_seconds',rows)


def reconcile(paper,restored):
    grouped=defaultdict(set)
    for r in paper:
        grouped[r['slot']].add((int(r['base']),r['request']))
    ledger=[]
    stale=0
    for slot,events in sorted(grouped.items()):
        rev=restored.get(slot)
        if rev is None:
            reason='absent'
        elif len(events)>1:
            reason='conflict'
        elif next(iter(events))[0]!=rev:
            reason='version'
        else:
            reason='eligible'
            stale+=int(any(e[0]!=rev for e in events))
        ledger.append([slot,rev,reason,'Review lead' if reason!='eligible' else 'Verifier'])
    applied=sum(r[2]=='eligible' for r in ledger)
    return [len(ledger)-applied,applied,len(paper)-sum(map(len,grouped.values())),stale],ledger


def schedules(out):
    paper=load('HG-03','paper')
    rows=[]
    detail=[]
    for n,unit,rev,omit in product((4,8),('East','West'),(0,1),(0,1)):
        setting=f'{unit} tickets {n} reverse {rev} missingB {omit}'
        current={r['slot']:int(r[unit]) for r in load('HG-03','restored') if not (omit and r['slot']=='B')}
        counts,ledger=reconcile(paper[:n][::1-2*rev],current)
        rows.append([setting,*counts])
        detail.extend([[setting,*item] for item in ledger])
    put(out,'HG-03','setting held applied duplicates stale_applied',rows)
    put(out,'ledger','setting slot restored_revision reason review_owner',detail)


def run(dest):
    for line in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        digest,path=line.split()
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Changed source '+path)
    dest.mkdir(parents=True,exist_ok=True)
    for fn in (backup,storage,schedules):
        fn(dest)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
