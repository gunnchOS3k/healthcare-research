"""Hourly administrative queue and direct standardization, standard library only."""
import argparse,csv,hashlib
from collections import deque
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parent


def write(path,columns,rows):
    with path.open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns.split())
        for row in rows:
            w.writerow([round(float(x),6) if isinstance(x,(F,float)) else x for x in row])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def queue(r,surge,shift):
    if shift not in [None,0,1,2,3,4] or surge<0:
        raise ValueError('Invalid shift')
    counts=[list(map(int,r[k].split())) for k in ('priority','routine')]
    if any(len(s)!=8 or min(s)<0 or sum(s)==0 for s in counts):
        raise ValueError('Check arrival counts')
    counts[0][4]+=surge
    q=[deque(),deque()]
    h=0
    events=[]
    while h<8 or any(q):
        if h<8:
            for j,c in enumerate(counts):
                q[j].extend([h]*c[h])
        relief=shift is not None and shift<=h<shift+4
        for desk in range(1+int(relief)):
            if any(q):
                j=0 if q[0] else 1
                arrival=q[j].popleft()
                events.append((j,arrival,h,desk,h-arrival))
        h+=1
    if len(events)!=sum(map(sum,counts)):
        raise ValueError('Unbalanced queue')
    return events


def cases(dest):
    days=read(ROOT/'HA-02/inputs/days.csv')
    rows=[]
    detail=[]
    all_events=[]
    for surge in (0,2):
        choices=[]
        for start in (None,0,1,2,3,4):
            label=f'Extra {surge}, '+('base' if start is None else f'start {start}')
            runs=[queue(day,surge,start) for day in days]
            if start is None:
                baseline=[sum(r[-1] for r in group) for group in runs]
            savings=[]
            for day,run,ref in zip(days,runs,baseline):
                wait=sum(r[-1] for r in run)
                savings.append((ref-wait)/len(run))
                detail.append([label,day['day'],len(run),wait,savings[-1]])
                all_events.extend([label,day['day'],i,*r] for i,r in enumerate(run,1))
            waits=[]
            for j in (0,1):
                v=sorted(row[-1] for group in runs for row in group if row[0]==j)
                waits.extend([mean(v),v[(95*len(v)-1)//100],max(v),sum(x>2 for x in v)])
            total=sum(r[-1] for group in runs for r in group)
            hours=4*len(days) if start is not None else 0
            used=sum(r[3] for group in runs for r in group)
            vals=[label,total,*waits,mean(savings),min(savings),max(savings),hours*40,used,
                  (sum(baseline)-total)/hours if hours else 0]
            rows.append(vals)
            if start is not None:
                choices.append((waits[1],waits[5],total,start))
        for a,b,c,d in choices:
            rows[len(rows)-5+d].extend([int((a,b,c,d)==min(choices)),
                int((b,a,c,d)==min((y,x,z,s) for x,y,z,s in choices))])
        rows[-6].extend([0,0])
    write(dest/'HA-02.csv','setting wait_hours p_mean_h p_p95_h p_max_h p_over2 r_mean_h r_p95_h r_max_h r_over2 day_mean_saved_h day_min_saved_h day_max_saved_h cost_usd used_hours saved_per_paid_h priority_first routine_first',rows)
    write(dest/'days.csv','setting day requests wait_hours mean_saved_h',detail)
    write(dest/'events.csv','setting day sequence class arrival start desk wait_h',all_events)


def score(inputs,pct,method):
    by=[]
    for group in ('simple','complex'):
        n,t,u=[sum(int(r[group+k]) for r in inputs) for k in ('','_timely','_unknown')]
        if min(n,t,u)<0 or t+u>n or n==u:
            raise ValueError('Invalid stratum or no observed outcomes')
        by.append((t+u*int(method=='Timely'),n-u*int(method=='Known')))
    (a,n),(b,m)=by
    return F(100*(a+b),n+m) if pct is None else F(a*pct,n)+F(b*(100-pct),m)


def bench(dest):
    src=read(ROOT/'HA-05/inputs/units.csv')
    cases=[]
    for label,weeks in [('All',range(1,5)),('Week 1',[1])]+[(f'Omit {j}',[w for w in range(1,5) if w!=j]) for j in range(1,5)]:
        units=[[r for r in src if r['unit']==k and int(r['week']) in weeks] for k in 'ABC']
        for mode in ('Known','Late','Timely'):
            for share in (None,10,50,90):
                rates=[score(rows,share,mode) for rows in units]
                order=sorted(range(3),key=lambda j:(-rates[j],j))
                if share is None:
                    raw=order
                low=score(units[0],share,'Late')-score(units[1],share,'Timely')
                high=score(units[0],share,'Timely')-score(units[1],share,'Late')
                cases.append([f'{label}, {mode}, '+('Raw' if share is None else f'{share}% simple'),
                    *rates,rates[0]-rates[1],low,high,*[order.index(j)+1 for j in range(3)],
                    int(order!=raw),int((order.index(0)<order.index(1))!=(raw.index(0)<raw.index(1)))])
    write(dest/'HA-05.csv','setting A_pct B_pct C_pct A_minus_B_pp min_gap_pp max_gap_pp rank_A rank_B rank_C order_changed AB_reversal',cases)


def run(out):
    for row in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        digest,name=row.split()
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Inspect changed input '+name)
    out.mkdir(parents=True,exist_ok=True)
    cases(out)
    bench(out)
    from plot import plot
    plot(out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
