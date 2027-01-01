"""Operational replay. No external models."""
import argparse
import csv
import hashlib
import statistics as st
import math
from itertools import product
from heapq import heappop, heappush
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def raw(file):
    with (ROOT/file).open() as f:
        return list(csv.reader(f))[1:]


def save(out,key,fields,rows):
    with (out/(key+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        for row in rows:
            w.writerow([round(v,6) if isinstance(v,float) else v for v in row])


def route(edges,start,end,column,closure):
    frontier=[(0,start)]
    visited=set()
    while frontier:
        dist,seq=heappop(frontier)
        node=seq[-1]
        if node==end:
            return dist,seq
        if node in visited:
            continue
        visited.add(node)
        for a,b,kind,*length in edges:
            if (kind=='stairs' or (closure>=1 and kind=='bridge') or
                    (closure==2 and kind=='connector') or node not in (a,b)):
                continue
            cost=int(length[column])
            if cost<=0:
                raise ValueError('Bad length')
            nxt=b if a==node else a
            if nxt not in seq:
                heappush(frontier,(dist+cost,seq+nxt))
    return -1,'unavailable'


def layouts(out):
    edges=raw('FS-01/inputs/edges.csv')
    trips=raw('FS-01/inputs/trips.csv')
    assert len(edges)==10 and len(trips)==6 and all(int(t)>0 for a,b,t in trips)
    assert all(x[2] in ('corridor','bridge','connector','stairs') for x in edges)
    chart=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 300" font-family="sans-serif">',
           '<title>Two fictional layouts with link distances in metres</title>',
           '<rect width="820" height="300" fill="white"/>']
    scores,log=[],[]
    for col,label in enumerate(('North','East')):
        chart.append(f'<text x="{30+410*col}" y="28">{label} · metres</text>')
        def xy(k):
            i=ord(k)-65
            return 45+100*(i%4)+410*col,80+128*(i//4)
        for a,b,kind,*cost in edges:
            x,y=xy(a)
            u,v=xy(b)
            color={'bridge':'#1767bc','connector':'#905382','stairs':'#ba4b27'}.get(kind,'#657684')
            chart.append(f'<path d="M{x} {y}L{u} {v}" stroke="{color}" stroke-width="4"/>')
            chart.append(f'<text x="{(x+u)//2+6}" y="{(y+v)//2-9}" fill="{color}">{cost[col]}</text>')
        for node in 'ABCDEFGH':
            x,y=xy(node)
            chart.append(f'<circle cx="{x}" cy="{y}" r="16" fill="#134554"/><text text-anchor="middle" x="{x}" y="{y+5}" fill="white">{node}</text>')
        for closure,mult in product((0,1,2),(1,2)):
            code=f'{label}-{closure}-{mult}'
            total=count=lost=longest=0
            for start,end,volume in trips:
                n=int(volume)*(mult if start+end=='AF' else 1)
                dist,path=route(edges,start,end,col,closure)
                if dist<0:
                    lost+=n
                else:
                    total+=n*dist
                    longest=max(longest,dist)
                count+=n
                log.append([code,start,end,n,path,dist])
            scores.append([code,total if not lost else -1,count,lost,total/count if not lost else -1,longest if not lost else -1])
    chart.append('<text x="25" y="270">Blue B–F bridge · Purple D–H connector · Orange C–G stairs excluded · Illustrative only</text></svg>')
    (out/'layout.svg').write_text('\n'.join(chart))
    save(out,'routes','setting origin destination trips path metres',log)
    save(out,'FS-01','setting daily_metres trips disconnected mean_metres longest_metres',scores)


def replay(rows,period,slope,cost):
    if period<=0 or min(slope,cost)<0 or max(slope*(period-1)+1,1)>100:
        raise ValueError('Bad service rules')
    for week,draw,repair in rows:
        if not 1<=draw<=100 or not 4<=repair<=12:
            raise ValueError('Bad weekly draw')
        age=(week-1)%period
        inspection=int(age==0)
        failure=int(draw<=1+age*slope)
        hours=2*inspection+repair*failure
        fee=150*inspection+400*failure
        yield [week,age,inspection,failure,hours,fee,fee+cost*hours]


def maintenance(out):
    table=[tuple(map(int,r)) for r in raw('FS-05/inputs/weeks.csv')]
    if [r[:2] for r in table]!=list(product(range(1,201),range(1,53))):
        raise ValueError('Incomplete panel')
    records=[[(w,x,t) for _,w,x,t in table[i:i+52]] for i in range(0,len(table),52)]
    scores,totals,days=[],[],[]
    for slope,cost in product((2,5),(75,0)):
        local=[]
        for period in (4,1,2,8,13):
            key=f'{period}-{slope}-{cost}'
            annual=[]
            for n,rows in enumerate(records,1):
                values=list(replay(rows,period,slope,cost))
                stats=[sum(row[i] for row in values) for i in range(2,7)]
                annual.append(stats)
                totals.append([key,n,*stats])
                if n==1:
                    days.extend([[key,*r] for r in values])
            if period==4:
                base=annual
            diffs=[r[-1]-s[-1] for r,s in zip(annual,base)]
            mean=st.mean(diffs)
            width=1.96*st.stdev(diffs)/math.sqrt(len(diffs))
            local.append([key,*(st.mean(v) for v in reversed(list(zip(*annual)))),mean,mean-width,mean+width])
        choice=min(local,key=lambda row:(row[1],int(row[0].split('-')[0])))
        scores.extend([row+[int(row==choice)] for row in local])
    save(out,'FS-05','setting mean_cost_usd direct_usd lost_h failures inspections diff_usd lo hi preferred',scores)
    save(out,'annual','setting annual_draw inspections failures lost_h fee_usd total_usd',totals)
    save(out,'first_calendar','setting week age inspection failure lost_h fee_usd total_usd',days)


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    layouts(out)
    maintenance(out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
