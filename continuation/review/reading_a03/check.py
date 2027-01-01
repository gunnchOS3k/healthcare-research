"""Private arithmetic on the existing HF-05 and RA-03 menus. Standard library only."""
import csv
import hashlib
import sys
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import ceil
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
FIXED = (4,8,12)
DATES = tuple(combinations(range(1,14),3))
FORMATS = ('none','fixed','any3')
TEACH = (0,8,16,24)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def source(path):
    with (HERE/path).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def load():
    manifest = HERE/'inputs.sha256'
    require(hashlib.sha256(manifest.read_bytes()).hexdigest() ==
            (HERE/'frozen.txt').read_text().splitlines()[1].split()[0], 'manifest')
    for line in manifest.read_text().splitlines():
        digest, file = line.split('  ',1)
        require(hashlib.sha256((HERE/file).read_bytes()).hexdigest()==digest, file)
    districts = source('../../planning/HF-05/inputs/districts.csv')
    weeks = [tuple(int(r[k]) for k in ('week','paid_h','coverage_h','requested_blocks'))
             for r in source('../../researchoffice/RA-03/inputs/quarter.csv')]
    require([r['district'] for r in districts] == list('ABC'), 'districts')
    require([r[0] for r in weeks] == list(range(1,14)), 'weeks')
    return districts, weeks


class Option(NamedTuple):
    abc:tuple
    n:int
    price:int
    hours:int
    share:F


def catalog(districts):
    caps = [int(d['capacity']) for d in districts]
    for v in product(*(range(c+1) for c in caps)):
        price = sum(n*int(d['visit_usd']) for n,d in zip(v,districts))
        h = sum(n*int(d['staff_h'])+bool(n)*int(d['setup_h']) for n,d in zip(v,districts))
        yield Option(v,sum(v),price,h,min(F(n,c) for n,c in zip(v,caps)))


def controls(menu, weeks):
    out=[]
    def verify(name, records):
        table = source('../../planning/results/'+name+'.csv')
        require([tuple(r.values()) for r in table]==[tuple(map(str,r)) for r in records],name)
        out.append(dict(source=name,rows=len(table),checked='all fields',disagreements=0))
    verify('allocations',[(*p.abc,p.n,min(p.abc),p.price,p.hours) for p in menu])
    def best(b,t,f):
        return max((p for p in menu if p.price<=b and p.hours<=16-t and min(p.abc)>=f),
                   key=lambda p:(p.n,min(p.abc),-p.price,p.abc),default=None)
    summary,frontier=[],[]
    for b,t,f in product((500,800,1400,2200),(0,3,6),range(4)):
        p=best(b,t,f)
        label=f'USD {b} teach {t} floor {f}'
        summary.append((label,1,p.n,*p.abc,p.price,p.hours,best(b,t,0).n-p.n) if p else
                       (label,0,-1,0,0,0,0,0,-1))
    verify('HF-05',summary)
    for t,f in product((0,3,6),range(4)):
        old=-1
        for b in sorted(set(p.price for p in menu)):
            p=best(b,t,f)
            if p and p.n>old:
                frontier.append((t,f,b,p.n,*p.abc))
                old=p.n
    verify('frontier',frontier)
    grid=source('../protected_service/results/grid.csv')
    log=source('../protected_service/results/weeks.csv')
    def key(row):
        return tuple(int(row[k]) for k in ('budget','teach_h','floor','relief_h','loss_h','target'))
    logs=defaultdict(list)
    for r in log:
        logs[key(r)].append(r)
    by_id = {p.abc:p for p in menu}
    central=(1400,8,1,20,8,64)
    for r in grid:
        b,t,f,relief,loss,target=key(r)
        floor=by_id[(f,f,f)]
        cap=[paid+relief-need-t-loss*(w in FIXED) for w,paid,need,added in weeks]
        possible=floor.price<=b and floor.hours<=min(16,min(cap))
        done=queue=0
        if possible:
            for h,(_,_,_,new) in zip(cap,weeks):
                queue+=new
                n=min(queue,(h-floor.hours)//4)
                done+=n
                queue-=n
            require(done==int(r['max_blocks']),'max blocks')
        fits=possible and done>=target
        require(fits==bool(int(r['feasible'])),'prior feasibility')
        if not fits:
            require(key(r) not in logs,'invalid prior plan')
            continue
        entries=logs.pop(key(r))
        require(len(entries)==13,'quarter')
        queue=assigned=slots=cash=waiting=0
        for h,(w,paid,need,new),a in zip(cap,weeks,entries):
            v=by_id[tuple(int(a[k]) for k in 'ABC')]
            n=int(a['research_blocks'])
            queue+=new-n
            slack=h-v.hours-4*n
            fields=('week','paid_h','coverage_h','research_in','backlog','visits',
                    'visit_h','visit_usd','slack_h')
            require(tuple(int(a[k]) for k in fields)==
                    (w,h+need+t,need,new,queue,v.n,v.hours,v.price,slack),'prior ledger')
            require(min(queue,slack,n)>=0 and min(v.abc)>=f and v.price<=b and v.hours<=16,'plan')
            slots+=v.n
            cash+=v.price
            assigned+=n
            waiting+=queue
        require(assigned>=target and (slots,assigned,cash,waiting)==
                tuple(int(r[k]) for k in ('visits','blocks','visit_usd','backlog_sum')),'sums')
        if key(r)==central:
            # Historical changing service vector: maximize slots by exact ending backlog.
            dp={0:0}
            for h,(_,_,_,new) in zip(cap,weeks):
                nxt={}
                for q,score in dp.items():
                    for v in menu:
                        if min(v.abc)<f or v.price>b or v.hours>min(h,16):
                            continue
                        z=max(0,q+new-(h-v.hours)//4)
                        nxt[z]=max(nxt.get(z,-1),score+v.n)
                dp=nxt
            require(dp[0]==slots==126,'prior optimal total')
    require(not logs,'unmatched week')
    out.extend([dict(source='protected grid',rows=len(grid),checked='feasibility and available maxima',disagreements=0),
                dict(source='protected weeks',rows=len(log),checked='resources and totals',disagreements=0),
                dict(source='protected central',rows=1,checked='optimal total slots',disagreements=0)])
    return out


def plan(weeks,work,risk,style):
    """Return pre-committed relief hours or an infeasibility reason."""
    require(risk in FORMATS and style in ('flat','pooled'),'rule')
    base=[paid-needed-work for _,paid,needed,_ in weeks]
    shocks=[int(risk=='any3' or risk=='fixed' and w in FIXED) for w,*_ in weeks]
    baseline=[max(0,ceil(F(8*loss-b,4))) for b,loss in zip(base,shocks)]
    u=[5]*len(weeks) if style=='flat' else baseline.copy()
    if max(baseline)> (5 if style=='flat' else 7):
        return (), 'weekly_hours'
    if sum(u)>65:
        return (), 'mandatory_pool'
    for i in reversed(range(len(weeks))):
        lost=min(3,sum(shocks[i:]))
        required=sum(w[3] for w in weeks[i:])+2*lost
        shortage=required-sum(b//4+h for b,h in zip(base[i:],u[i:]))
        if shortage<=0:
            continue
        if style=='flat':
            return (), 'research'
        for j in reversed(range(i,len(weeks))):
            add=min(shortage,7-u[j])
            u[j]+=add
            shortage-=add
        if shortage>0:
            return (), 'suffix_cap'
        if sum(u)>65:
            return (), 'research_pool'
    while sum(u)<65:
        j=min(range(len(u)),key=lambda x:(u[x],x))
        require(u[j]<7,'spill')
        u[j]+=1
    return tuple(4*x for x in u),'ok'


def evaluate(weeks,p,t,hours,losses):
    q=0
    log=[]
    for (w,paid,mandatory,new),h in zip(weeks,hours):
        lost=8*(w in losses)
        free=paid+h-lost-mandatory-p.hours-t
        if free<0:
            return 'weekly_hours',w,log
        used=min(q+new,free//4)
        q+=new-used
        log.append(dict(week=w,base_h=paid,relief_h=h,lost_h=lost,coverage_h=mandatory,
                        service_h=p.hours,teaching_h=t,released=new,assigned=used,backlog=q,
                        unused_h=free-4*used))
    return ('research',13,log) if q else ('ok','',log)


def support(best,options):
    lower=F(0)
    upper=None
    for p in options:
        if p.share==best.share:
            require(p.n<=best.n,'selection')
            continue
        limit=F(p.n-best.n)/(best.share-p.share)
        if p.share<best.share:
            lower=max(lower,limit)
        elif upper is None or upper>limit:
            upper=limit
    return str(lower),('open' if upper is None else str(upper)),int(upper is None or upper>=lower)


def external():
    checks=[]
    for row in source('hours.csv'):
        weekday=sum(int(row[k]) for k in ('mon','tue','wed','thu','fri'))
        weekend=int(row['sat'])+int(row['sun'])
        units=weekday+weekend
        score=7*weekday+7000*weekend
        require((units,score)==(int(row['printed_actual']),int(row['printed_weighted'])),'Table 8')
        checks.append(dict(row=row['table8_row'],weekday_h=weekday,weekend_h=weekend,
                           actual_h=units,objective=score))
    return checks


def build():
    districts,weeks=load()
    menu=list(catalog(districts))
    caps=[int(r['capacity']) for r in districts]
    fractions=sorted(set(q.share for q in menu))
    out={'controls':controls(menu,weeks),'hours':external(),
         'limits':[],'decisions':[],'timings':[],'weeks':[]}
    @lru_cache(None)
    def solve(work,risk,style):
        return plan(weeks,work,risk,style)
    for t,risk,style in product(TEACH,FORMATS,('flat','pooled')):
        feasible={}
        for h in range(17):
            relief,reason=solve(t+h,risk,style)
            out['limits'].append(dict(teach=t,risk=risk,style=style,service_h=h,
                                      status=reason,relief=' '.join(map(str,relief))))
            if relief:
                feasible[h]=relief
        candidates=[p for p in menu if p.hours in feasible and p.price<=1400]
        for q in fractions:
            key=dict(teach=t,risk=risk,style=style,floor=str(q))
            required=tuple(ceil(q*c) for c in caps)
            low=next(p for p in menu if p.abc==required)
            status=('time_ceiling' if low.hours>16 else 'money' if low.price>1400 else
                    solve(low.hours+t,risk,style)[1])
            p=max((x for x in candidates if x.share>=q),
                  key=lambda x:(x.n,x.share,-x.price,-x.hours,x.abc),default=None)
            require((status=='ok')==(p is not None),'eligibility')
            bound=support(p,candidates) if p else ('','','')
            row=dict(**key,minA=required[0],minB=required[1],minC=required[2],
                     status=status,weekly_slots=p.n if p else '',quarter_slots=13*p.n if p else '',
                     A=p.abc[0] if p else '',B=p.abc[1] if p else '',C=p.abc[2] if p else '',
                     share=str(p.share) if p else '',weekly_usd=p.price if p else '',
                     service_h=p.hours if p else '',lambda_low=bound[0],lambda_high=bound[1],
                     supported=bound[2],placements_ok='',relief='')
            if p:
                vector=feasible[p.hours]
                row['relief']=' '.join(map(str,vector))
                pattern=() if risk=='none' else FIXED
                status,_,log=evaluate(weeks,p,t,vector,pattern)
                require(status=='ok' and len(log)==13,'witness')
                if t==8:
                    out['weeks'] += [dict(**key,example='normal' if not pattern else '4 8 12',
                                         **a) for a in log]
                if risk!='none':
                    ok=0
                    for loss in DATES:
                        result,w,detail=evaluate(weeks,p,t,vector,loss)
                        ok+=result=='ok'
                        if t==8 and risk=='fixed':
                            out['timings'].append(dict(**key,loss1=loss[0],loss2=loss[1],loss3=loss[2],
                                status=result,failed_week=w,end_queue=detail[-1]['backlog']
                                if len(detail)==13 else ''))
                    row['placements_ok']=ok
                    require(risk!='any3' or ok==len(DATES),'guarantee')
            out['decisions'].append(row)
    return out


def generate(path):
    tables=build()
    path.mkdir(exist_ok=False)
    for name,rows in tables.items():
        with (path/(name+'.csv')).open('w',encoding='utf8',newline='') as handle:
            w=csv.DictWriter(handle,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)


if __name__=='__main__':
    if len(sys.argv)!=2 or Path(sys.argv[1]).name!=sys.argv[1] or sys.argv[1] in ('','..'):
        sys.exit('Specify a new local directory name.')
    generate(HERE/sys.argv[1])
