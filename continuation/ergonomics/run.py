"""Bounded administrative replay. Standard library only."""
import csv
import hashlib
import argparse
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def raw(file):
    with (ROOT/file).open() as f:
        return [tuple(map(int,r)) for r in list(csv.reader(f))[1:]]


def save(out,name,header,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:
            w.writerow([round(x,6) if isinstance(x,float) else x for x in row])


def shift(rows,rate,cost):
    if rate<0 or not 0<=cost<=15:
        raise ValueError('Invalid rotation')
    jobs=reviews=streak=count=0
    for b,pause,a,r in rows:
        if min(a,r)<0 or pause not in (0,1):
            raise ValueError('Invalid staffing inputs')
        jobs+=a
        reviews+=r
        swap=int(not pause and rate>0 and count>0 and count%rate==0)
        owner=0 if pause else 1+(count//rate)%2 if rate else 1
        capacity=15*(1-pause)-swap*cost
        streak=capacity if pause or swap else streak+capacity
        done,checked=min(jobs,capacity),min(reviews,capacity)
        jobs-=done
        reviews-=checked
        count+=1-pause
        yield [b,owner,swap,capacity,streak,done,checked,jobs,reviews]


def compare(rows,uptake,seconds,fee,conversion):
    if not 0<=uptake<=100 or min(seconds,fee)<0 or not 0<=conversion<=1:
        raise ValueError('Outside scenario')
    trace=[]
    for month,entry,draw,manual,hands,verify,outage,mismatch in rows:
        if (not 1<=draw<=100 or min(manual,hands,verify)<=0 or
                outage not in (0,1) or mismatch not in (0,1)):
            raise ValueError('Invalid input')
        attempted = draw<=uptake
        adopted = int(attempted and not outage)
        correction = adopted*mismatch
        elapsed = hands+verify+correction*seconds if adopted else manual
        step = 'manual' if not attempted else 'fallback' if outage else 'repair' if mismatch else 'verified'
        trace.append([month,entry,step,adopted,correction,manual,elapsed])
    n=sum(r[3] for r in trace)
    errors=sum(r[4] for r in trace)
    fallback=sum(r[2]=='fallback' for r in trace)
    saved=sum(r[5]-r[6] for r in trace)-14400*(n>0)
    cut=(saved+errors*seconds)/errors if errors else -1
    billed=fee if n else 0
    budget=saved/100*(conversion if saved>0 else 1)-billed
    return [n,errors,saved/60,cut,int(errors>0),billed,budget,fallback], trace


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    work=raw('HW-05/inputs/work.csv')
    tasks=raw('EX-03/inputs/entries.csv')
    assert [r[0] for r in work]==list(range(1,33))
    assert [r[:2] for r in tasks]==list(product(range(1,13),range(1,201)))
    scores,detail=[],[]
    for period,loss in product([0,2,4,8],[2,0,5]):
        key=f'{period}-{loss}'
        log=list(shift(work,period,loss))
        swaps=sum(r[2] for r in log)
        detail.extend([[key,*r] for r in log])
        scores.append([key,max(r[4] for r in log),swaps,sum(r[5] for r in log),2*swaps*loss,*log[-1][-2:]])
    save(out,'HW-05','setting max_run_min handoffs repetitive_min interruption_min scheduling_left review_left',scores)
    save(out,'roster','setting block scheduling_worker handoff capacity streak scheduled reviewed scheduling_left review_left',detail)
    scores,detail=[],[]
    for uptake,seconds,fee,conversion in product([100,50,0],[20,60,180],[0,300],[.5,0]):
        key=f'{uptake}-{seconds}-{fee}-{conversion}'
        metrics,log=compare(tasks,uptake,seconds,fee,conversion)
        scores.append([key,*metrics])
        if fee==0 and conversion==0:
            detail.extend([[uptake,seconds,*r] for r in log])
    save(out,'EX-03','setting entries errors saved_min correction_limit_s threshold_defined annual_fee_usd net_usd fallback_count',scores)
    save(out,'replay','uptake repair_s month entry path used mismatch manual_s final_s',detail)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
