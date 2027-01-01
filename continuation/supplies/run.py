"""Private exercise calculations. Independent synthetic inputs per folder."""
import argparse
import csv
import hashlib
from itertools import product
from fractions import Fraction as F
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def raw(folder,name):
    with (ROOT/folder/'inputs'/(name+'.csv')).open() as f:
        return list(csv.reader(f))[1:]


def write(out,name,columns,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns.split())
        for row in rows:
            w.writerow([round(float(v),6) if isinstance(v,(float,F)) else v for v in row])


def inventory(data,delay,common,b):
    pipeline={}
    stock=20
    for day,need,due,shock in data:
        if min(need,due,b,delay)<0 or b>70 or shock not in (0,1) or (not due and shock):
            raise ValueError('Bad order')
        if due:
            if due!=70:
                raise ValueError('Bad quantity')
            for qty,date in [(due-b,day+delay*shock),(b,day+delay*shock*common)]:
                pipeline[date]=pipeline.get(date,0)+qty
        arrived=pipeline.pop(day,0)
        served=min(stock+arrived,need)
        stock+=arrived-served
        yield [day,arrived,need,served,need-served,stock,sum(pipeline.values())]


def supply(out):
    data=[list(map(int,r)) for r in raw('SC-02','orders')]
    assert [r[0] for r in data]==list(range(1,85)) and sum(r[2] for r in data)==840
    scores,log=[],[]
    for delay,common,b in product([7,3,14],[0,1],[0,20,35]):
        code=f'{delay}-{common}-{b}'
        rows=list(inventory(data,delay,common,b))
        shortage=sum(r[4]>0 for r in rows)
        if b==0:
            baseline=shortage
        extra=(50+2*b)*12 if b else 0
        scores.append([code,shortage,baseline-shortage,sum(r[4] for r in rows),8400+extra,extra,
                       int(extra<=1000),rows[-1][5],rows[-1][6]])
        log.extend([[code,*r] for r in rows])
    write(out,'SC-02','setting shortage_days avoided_days lost_units spend_usd extra_usd within_budget closing_stock pending',scores)
    write(out,'inventory','setting day received demand served lost closing pipeline',log)


def fleet(out):
    carts=raw('SC-03','fleet')
    costs={int(k):list(map(int,r)) for k,*r in raw('SC-03','costs')}
    price=sum(map(int,raw('SC-03','terms')[0]))
    assert len(set(r[0] for r in carts))==len(carts)==8 and sorted(costs)==list(range(12))
    assert all(min(v)>=0 for v in costs.values())
    scores,log=[],[]
    for rate,hour,limit in product([5,0],[60,0],[26000,22000]):
        candidates=[]
        for when in range(6):
            code=f'{rate}-{hour}-{limit}-{when}'
            total=0
            hours=0
            for cart,age in carts:
                a=int(age)
                for y in range(1,6):
                    if y==when:
                        a=0
                    paid=price*int(y==when)
                    service,lost,_=costs[a]
                    salvage=costs[a+1][2] if y==5 else 0
                    value=(paid*(1+rate/100)+service+lost*hour-salvage)/(1+rate/100)**y
                    total+=value
                    hours+=lost
                    log.append([code,cart,y,a,paid,service,lost,salvage,value])
                    a+=1
            upfront=len(carts)*price*int(bool(when))
            candidates.append([code,total,hours,upfront,int(upfront<=limit)])
        winner=min((r for r in candidates if r[-1]),key=lambda x:x[1])
        scores.extend([r+[int(r==winner)] for r in candidates])
    write(out,'SC-03','setting total_usd downtime_h capital_usd feasible preferred',scores)
    write(out,'lifecycle','setting cart year start_age immediate_usd repairs_usd lost_h salvage_usd pv_usd',log)


def bids(out):
    rawdata=raw('SC-04','bids')
    data={(k,int(m)):(int(p),int(n),int(t),int(u)) for k,p,m,n,t,u in rawdata}
    assert set(data)==set(product('ABC',range(1,13))) and len(rawdata)==36
    assert all(p>0 and 0<=t and 0<=u<n and t+u<=n for p,n,t,u in data.values())
    scores,log=[],[]
    for period,ignore,limit,weight in product([12,3],[0,1],[85,95,100],[1,2,.5]):
        key=f'{period}-{ignore}-{limit}-{weight}'
        results=[]
        for k in 'ABC':
            rows=[data[k,m] for m in range(13-period,13)]
            price=rows[0][0]
            assert all(r[0]==price for r in rows)
            n,on,unknown=[sum(r[i] for r in rows) for i in (1,2,3)]
            cost=100*F(min(r[0] for r in data.values()),price)
            reliable=100*F(on,n-ignore*unknown)
            score=(cost+F(weight)*reliable)/(1+F(weight))
            results.append([k,price,n,on,unknown,cost,reliable,score,int(reliable>=limit)])
        eligible=[r for r in results if r[-1]]
        winner=min(eligible,key=lambda r:(-r[-2],r[1],r[0])) if eligible else None
        scores.append([key,ord(winner[0])-64 if winner else 0,len(eligible),*(x[-2] for x in results)])
        log.extend([[key,*r] for r in results])
    write(out,'SC-04','setting winner_code eligible score_A score_B score_C',scores)
    write(out,'scorecard','setting vendor price_usd ordered on_time unknown cost_points delivery_points score eligible',log)


def mixes(rows,extra,halve,cap):
    baseline=sum((n+extra)*p for n,p,*_ in rows)
    feasible=[]
    for x in product(*(range(1+min(n+extra,limit//(1+halve))) for n,*_,limit in rows)):
        cost=sum((n+extra-i)*p+i*q for i,(n,p,q,*_) in zip(x,rows))
        if cost<=cap:
            grams=sum((n+extra-i)*g+i*h for i,(n,p,q,g,h,limit) in zip(x,rows))
            feasible.append((grams,cost,x))
    return baseline,sorted(feasible)


def packages(out):
    rawdata=raw('SC-05','packages')
    assert [r[0] for r in rawdata]==list('ABCDE')
    rows=[list(map(int,r[1:])) for r in rawdata]
    assert all(0<p<q and g>h>0 and min(n,limit)>=0 for n,p,q,g,h,limit in rows)
    scores=[]
    for cap,halve,extra in product([1500,1200,1800],[0,1],[0,1]):
        base,plans=mixes(rows,extra,halve,cap)
        waste,cost,selected=plans[0] if plans else (-1,-1,[-1]*5)
        scores.append([f'{cap}-{halve}-{extra}',waste,cost,max(0,base-cap),len(plans),*selected])
    write(out,'SC-05','setting waste_g spend_usd funding_gap_usd feasible_mixes A B C D E',scores)


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    for f in (supply,fleet,bids,packages):
        f(out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
