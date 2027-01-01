"""Read-only arithmetic checks on retained evidence. Prints diagnostics, writes no data."""
import csv
import hashlib
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from itertools import product

HERE=Path(__file__).resolve().parent
ORG=HERE.parents[1]/'ergonomics'
ACTIONS=ORG/'results/replay.csv'
ORIGINAL=ORG/'results/EX-03.csv'
ENTRY=ORG/'EX-03/inputs/entries.csv'
WORK=HERE.parent/'workplace_tasks/results/EX-03.csv'
PRICE=F(36,3600)
HALF=PRICE/2

def check(x,context):
    if not x:
        raise ValueError(context)

def rows(path):
    with path.open(newline='') as f:
        yield from csv.DictReader(f)

def consistent(a,b,places=6):
    return 2*abs(F(a)-F(b))*10**places<=1

def audit():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,path=line.split('  ',1)
        check(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==digest,path)
    script={(r['month'],r['entry']):{k:int(v) for k,v in r.items()} for r in rows(ENTRY)}
    check(len(script)==2400,'scripts')
    seen=set()
    counts=defaultdict(lambda:[0]*4)
    for line,r in enumerate(rows(ACTIONS),2):
        key=(r['month'],r['entry'])
        a,t=int(r['uptake']),int(r['repair_s'])
        check((key,a,t) not in seen and a in (0,50,100) and t in (20,60,180),line)
        seen.add((key,a,t))
        x=script[key]
        selected=x['draw']<=a
        used=selected and not x['outage']
        err=used and x['mismatch']
        path=('repair' if err else 'verified') if used else ('fallback' if selected else 'manual')
        manual=x['manual_s']
        final=x['hands_free_s']+x['verify_s']+t*err if used else manual
        check((r['path'],int(r['used']),int(r['mismatch']),int(r['manual_s']),int(r['final_s']))
              ==(path,used,err,manual,final),('action',line))
        v=counts[a,t]
        v[0]+=used
        v[1]+=err
        v[2]+=path=='fallback'
        v[3]+=manual-int(r['final_s'])
    check(len(seen)==21600,'rows')
    settings=set()
    for line,r in enumerate(rows(ORIGINAL),2):
        a,t,p,c=map(F,r['setting'].split('-'))
        settings.add((a,t,p,c))
        used,err,outage,gross=counts[a,t]
        net=gross-14400*bool(used)
        fee=p if used else 0
        actual=net*PRICE*(c if net>0 else 1)-fee
        check([int(r[k]) for k in ('entries','errors','fallback_count','annual_fee_usd','threshold_defined')]
              ==[used,err,outage,fee,bool(err)],('base counts',line))
        check(consistent(r['saved_min'],F(net,60)) and F(r['net_usd'])==actual and
              consistent(r['correction_limit_s'],(net+t*err)/err if err else -1),('base totals',line))
    check(settings==set(product((0,50,100),(20,60,180),(0,300),(0,F(1,2)))),'budget settings')
    complete=held=profitable=0
    paths=set()
    for i,r in enumerate(rows(WORK),2):
        a,t,k=[int(r[f]) for f in ('uptake','repair_s','interrupt_every')]
        paths.add((a,t,k,r['policy'],r['access']))
        u,e,o,g=counts[a,t]
        n=e//k if k else 0
        check([int(r[f]) for f in ('used','mismatches','outages','interrupted')]==[u,e,o,n],i)
        check(int(r['recovered'])+int(r['held'])==n and int(r['complete'])+int(r['held'])==2400,i)
        if int(r['held']):
            check(all(r[f]=='' for f in ('margin_s','repair_units','time_limit_s','fee_limit_s','net_min','net_usd')),i)
            held+=1
            continue
        complete+=1
        margin=F(r['margin_s'])
        units=F(r['repair_units'])
        if not k:
            check((margin,units)==(g+t*e-14400,e),i)
        seconds=margin-t*units
        net=seconds*(HALF if seconds>0 else PRICE)-300
        check(consistent(r['net_min'],seconds/60) and net==F(r['net_usd']) and
              consistent(r['time_limit_s'],margin/units),i)
        cap=(margin-300/HALF)/units
        check((not r['fee_limit_s']) if cap<0 else consistent(r['fee_limit_s'],cap),i)
        profitable+=net>=0
    check(len(paths)==144 and complete+held==144,'path count')
    return counts[100,20],(complete,held,profitable)

def threshold(totals):
    u,e,o,g=totals
    gain=g-14400
    residue=gain-300/HALF
    cost=residue*HALF
    gap=PRICE-HALF
    return (gain,residue,cost,cost/PRICE,residue/u,residue/o,residue/e,cost/(20*e*gap),
            cost//(20*gap),300/(gain*PRICE))

def published():
    # Alcazar-Peral et al., sections 3.1, 3.3, in tenths of minutes.
    share=F(1032558,2277744)
    weighted=(share*457+(1-share)*604)/10
    pooled=100*F(604-457,604)
    # Harvey et al., Table 1, in printed units, pilot minus prior.
    diagnostics=[]
    for tag,base,after,lo,hi in [('visit','7.14','5.63','-2.07','-0.37'),
                                  ('day','66.24','52.63','-18.18','-8.35'),
                                  ('outside','27.47','23.89','-5.77','1.20'),
                                  ('length','5741','6121','234','898')]:
        diff=F(after)-F(base)
        mid=(F(hi)+F(lo))/2
        gap=abs(diff-mid)
        limit=F(3,2) if tag=='length' else F(3,200)
        diagnostics.append((tag,diff,mid,gap,limit,round(100*diff/F(base))))
    return share,weighted,pooled,diagnostics

if __name__=='__main__':
    base,controls=audit()
    print('Existing case. Used, corrections, fallbacks, gross seconds',base)
    print('Interruption ledger. Complete, withheld, nonnegative rows',controls)
    for k,val in zip(('net seconds','slack seconds','slack dollars','fully paid seconds',
                      'per used','per fallback','per correction','repricing share','whole repair ceiling',
                      'conversion threshold'),threshold(base)):
        print(k,val,f'{float(val):.8f}')
    share,weighted,pooled,checks=published()
    print('Spain. Use %, mix min, ratio %',*(f'{float(v):.7f}' for v in (100*share,weighted,pooled)))
    for tag,d,m,g,cap,pct in checks:
        print('Hawaii. Unit, means difference, midpoint, gap, tolerance, %',tag,*map(float,(d,m,g,cap)),pct)
