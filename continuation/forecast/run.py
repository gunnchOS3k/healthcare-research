"""Offline time-availability and denominator audits."""
import csv
import math
import random
import argparse
import hashlib
from itertools import product
from pathlib import Path
from generate import SITES

ROOT=Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open() as f:
        return list(csv.reader(f))[1:]


def save(out,name,fields,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        for row in rows:
            w.writerow([round(x,8) if isinstance(x,float) else x for x in row])


def cases(rows):
    data={}
    for raw in rows:
        d,i,b,t,x,y=map(int,raw)
        if not (1<=d<=300 and 1<=i<=10 and (d,i) not in data and t==d+31 and {b,x,y}<={0,1}):
            raise ValueError('Invalid entry')
        data[d,i]=(b,x,y)
    if len(data)!=3000:
        raise ValueError('Incomplete event panel')
    return data


def fit(data,leak):
    counts={}
    for (d,i),(band,flag,event) in data.items():
        if d<=120:
            k=(band,flag if leak else -1)
            bucket=counts.setdefault(k,[1,2])
            bucket[0]+=event
            bucket[1]+=1
    return {k:a/b for k,(a,b) in counts.items()}


def events(out):
    data=cases(read('AI-02/inputs/events.csv'))
    totals,bins=[],[]
    for invalid,epoch,width in product([0,1],['early','late'],[5,10]):
        setting=f'{"future" if invalid else "timely"}-{epoch}-{width}'
        weights=fit(data,invalid)
        points=[(weights[b,x if invalid else -1],y) for (d,i),(b,x,y) in data.items()
                if (151<=d<=230 if epoch=='early' else d>230)]
        n=len(points)
        err=0
        for j in range(width):
            selected=[(p,y) for p,y in points if min(width-1,int(p*width))==j]
            if selected:
                size=len(selected)
                prediction=sum(p for p,y in selected)/size
                actual=sum(y for p,y in selected)/size
                bins.append([setting,j,size,prediction,actual])
                err+=size*abs(actual-prediction)
        totals.append([setting,n,1-invalid,sum((p-y)**2 for p,y in points)/n,
                       sum(p-y for p,y in points)/n,err/n])
    save(out,'AI-02','setting records available brier signed_gap bin_gap',totals)
    save(out,'calibration','setting bin records expected observed',bins)
    # Plot all occupied bins on common probability axes.
    chart=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 725" font-family="sans-serif">',
           '<title>Calibration in synthetic administrative events</title>',
           '<rect width="700" height="725" fill="white"/>',
           '<text x="30" y="32" font-size="19">Observed share vs forecast · ten bins</text>']
    for panel,(invalid,epoch) in enumerate(product(['timely','future'],['early','late'])):
        x,y=55+340*(panel%2),95+325*(panel//2)
        chart.extend([f'<text x="{x}" y="{y-18}">{invalid} · {epoch}</text>',
                      f'<path fill="none" stroke="#637982" d="M{x} {y}v245h245m-245 0l245 -245"/>',
                      f'<text x="{x-15}" y="{y+5}">1</text><text x="{x-15}" y="{y+261}">0</text><text x="{x+240}" y="{y+261}">1</text>'])
        for code,j,n,p,r in bins:
            if code==f'{invalid}-{epoch}-10':
                chart.append(f'<circle cx="{x+p*245}" cy="{y+(1-r)*245}" r="5" fill="{"#00665c" if invalid=="timely" else "#a34c14"}"/>')
    (out/'calibration.svg').write_text('\n'.join(chart+['</svg>\n']))


def wilson(k,n):
    if not 0<=k<=n or n<1:
        raise ValueError('Bad frequency')
    z=1.96
    a=k+z*z/2
    b=z*math.sqrt(k*(1-k/n)+z*z/4)
    return max(0,(a-b)/(n+z*z)),min(1,(a+b)/(n+z*z))


def areas(out):
    data={}
    for d,site,y in read('AI-03/inputs/areas.csv'):
        d,y=int(d),int(y)
        if (site,d) in data or y<0:
            raise ValueError('Invalid count')
        data[site,d]=y
    if set(data)!={(s,w*7+i+1) for s in SITES for w in range(28) for i in range(SITES[s][1])}:
        raise ValueError('Bad calendar')
    totals,log=[],[]
    g=random.Random(12003)
    draws=[[g.randrange(12) for _ in range(12)] for _ in range(1000)]
    for ref,window in product([1,4],[4,16]):
        metrics={}
        for s in SITES:
            n=SITES[s][1]
            misses=[]
            shortage=0
            code=f'{ref}-{window+1}-{s}'
            for w in range(window,window+12):
                missed=0
                for i in range(n):
                    day=w*7+i+1
                    prediction=sum(data[s,day-7*j] for j in range(1,ref+1))/ref
                    actual=data[s,day]
                    missed+=int(actual>prediction)
                    shortage+=max(0,actual-prediction)
                    log.append([code,day,actual,prediction,int(actual>prediction)])
                misses.append(missed)
            samples=sorted(sum(misses[i] for i in sample)/(12*n) for sample in draws)
            k=sum(misses)
            metrics[s]=[code,12*n,k,k/(12*n),shortage,*wilson(k,12*n),samples[24],samples[974]]
        ranks=[sorted(metrics,key=lambda s:(-metrics[s][i],s)) for i in (3,7)]
        for s in metrics:
            totals.append([*metrics[s],*(order.index(s)+1 for order in ranks)])
    save(out,'AI-03','setting open_days misses frequency shortage wilson_lo wilson_hi block_lo block_hi frequency_rank lower_rank',totals)
    save(out,'origins','setting day visits forecast miss',log)


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(parents=True,exist_ok=True)
    events(out)
    areas(out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
