"""Fictional planning experiments. No external connections."""
from pathlib import Path
from itertools import product,combinations
import argparse,csv,hashlib
ROOT=Path(__file__).resolve().parent


def read(key,file):
    with (ROOT/key/'inputs'/(file+'.csv')).open() as src:
        return list(csv.DictReader(src))


def write(out,name,fields,rows):
    with (out/(name+'.csv')).open('w',newline='') as dst:
        w=csv.writer(dst,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def choices(districts):
    if [r['district'] for r in districts]!=list('ABC'):
        raise ValueError('Need districts A, B, C in order')
    for row in districts:
        if any(int(row[k])<0 for k in ('capacity','visit_usd','staff_h','setup_h')):
            raise ValueError('Negative resources')
    for v in product(*(range(int(r['capacity'])+1) for r in districts)):
        cost=sum(q*int(r['visit_usd']) for q,r in zip(v,districts))
        used=sum(q*int(r['staff_h'])+(int(r['setup_h']) if q else 0) for q,r in zip(v,districts))
        yield (*v,sum(v),min(v),cost,used)


def select(cases,budget,floor,teach):
    ok=[r for r in cases if r[4]>=floor and r[5]<=budget and r[6]+teach<=16]
    return min(ok,key=lambda r:(-r[3],-r[4],r[5],-r[0],-r[1]),default=None)


def allocation(out):
    plans=list(choices(read('HF-05','districts')))
    write(out,'allocations','A B C visits smallest cost_usd used_hours',plans)
    # Report every improvement in the maximum visit count as the budget rises.
    frontier=[]
    for teach,floor in product((0,3,6),range(4)):
        prev=-1
        for price in sorted({r[5] for r in plans}):
            best=select(plans,price,floor,teach)
            if best and best[3]>prev:
                frontier.append([teach,floor,price,best[3],*best[:3]])
                prev=best[3]
    write(out,'frontier','teaching_hours floor minimum_usd visits A B C',frontier)
    rows=[]
    for budget,teach in product((500,800,1400,2200),(0,3,6)):
        ref=select(plans,budget,0,teach)
        for floor in range(4):
            label=f'USD {budget} teach {teach} floor {floor}'
            best=select(plans,budget,floor,teach)
            if best is None:
                rows.append([label,0,-1,0,0,0,0,0,-1])
            else:
                a,b,c,n,_,cost,used=best
                rows.append([label,1,n,a,b,c,cost,used,ref[3]-n])
    write(out,'HF-05','setting feasible visits A B C cost_usd service_hours visits_lost',rows)


def path(phases,income,dip,policy):
    if policy not in ('Legacy','Run','Buffer') or income<dip or dip<0:
        raise ValueError('Invalid cash assumptions')
    balance=recurring=0
    sequence=[]
    schedule=[]
    for year in range(1,6):
        free=income-(dip if year in (2,3) else 0)
        opening=balance
        prior=recurring
        balance+=free-prior
        paid=gate=phase=0
        if len(schedule)<len(phases):
            row=phases[len(schedule)]
            capital=int(row['capital_kusd'])
            next_run=0 if policy=='Legacy' else int(row['annual_kusd'])
            gate=capital+20+(recurring+next_run if policy=='Buffer' else 0)
            if balance>=gate:
                paid=capital
                balance-=paid
                recurring+=next_run
                schedule.append(year)
                phase=len(schedule)
        sequence.append([year,opening,free,prior,gate,phase,paid,balance,recurring])
    return schedule,sequence


def strategy(out):
    phases=read('HS-01','phases')
    if [r['phase'] for r in phases]!=list('123'):
        raise ValueError('Invalid phase sequence')
    records=[]
    annual=[]
    for n,d,g in product((60,40,85),(30,0,40),('Legacy','Run','Buffer')):
        key=f'Free {n} dip {d} rule {g}'
        schedule,series=path(phases,n,d,g)
        annual.extend([[key,*x] for x in series])
        records.append([key,len(schedule),*(schedule+[0]*(3-len(schedule))),
                        series[-1][7],sum(r[7]<20 for r in series),series[-1][8]])
    write(out,'HS-01','setting funded phase1_year phase2_year phase3_year end_kusd below_floor_years next_annual_kusd',records)
    write(out,'annual','setting year open free recurring gate phase paid end next_annual',annual)


def slots(records,providers,cutoff):
    timetable={k:set() for k in [*providers,'Current']}
    for r in records:
        start,end=int(r['start']),int(r['end'])
        if not 17<=start<end<=21 or r['zone'] not in ('River','Park','Hill'):
            raise ValueError('Check calendar')
        for hour in range(start,min(cutoff,end)):
            timetable[r['provider']].add((r['zone'],r['day'],hour))
    return timetable


def partners(out):
    cost={r['provider']:int(r['usd']) for r in read('HS-04','partners')}
    opts=[]
    decisions=[]
    area=[]
    for limit in (21,20):
        cal=slots(read('HS-04','calendar'),cost,limit)
        zones=('River','Hill','Park')
        base=cal['Current']
        def count(c,z):
            return sum(a[0]==z for a in c)
        priority=[z for z in zones if count(base,z)<=1]
        plans=[]
        for n in range(len(cost)+1):
            for ids in combinations(sorted(cost),n):
                label='+'.join(ids) or 'None'
                offered=set().union(*(cal[k] for k in ids))
                net=offered-base
                added=[count(net,z) for z in zones]
                gross=sum(len(cal[k]) for k in ids)
                price=sum(cost[k] for k in ids)
                target=sum(count(net,z) for z in priority)
                rec=[label,price,len(net),target,*added]
                plans.append(rec)
                opts.append([limit,*rec,gross,len(offered&base),gross-len(offered)])
                for z in zones:
                    area.append([limit,label,z,count(base,z),count(net,z),int(z in priority)])
        for budget,rule in product((240,300,510,750),('Total','Priority')):
            idx=2 if rule=='Total' else 3
            plan,price,n,target,*qty=min((r for r in plans if r[1]<=budget),key=lambda r:(-r[idx],-r[2],r[1],r[0]))
            decisions.append([f'End {limit} USD {budget} {rule} pick {plan}',n,target,price,*qty,
                              *[int(k in plan.split('+')) for k in sorted(cost)]])
    write(out,'HS-04','setting new_hours priority_hours price_usd River Hill Park Bridge East West',decisions)
    write(out,'offers','end_hour plan usd net priority River Hill Park gross existing partner_repeats',opts)
    write(out,'map','end_hour plan zone baseline added priority_flag',area)


def run(out):
    for row in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        digest,path=row.split()
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Source changed '+path)
    out.mkdir(exist_ok=True,parents=True)
    for lab in (allocation,strategy,partners):
        lab(out)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results')
    run(parser.parse_args().output)
