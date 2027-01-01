"""Independent replay of service, teaching and research pilots."""
from csv import DictReader
from hashlib import sha256
from itertools import product
from pathlib import Path
from collections import defaultdict

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ALLOC=ROOT/'planning'/'results'
OFFICE=ROOT/'researchoffice'/'results'
LATER=HERE.parent/'office_limits'/'results'
PACKET={'districts.csv':ROOT/'planning/HF-05/inputs/districts.csv',
        'quarter.csv':ROOT/'researchoffice/RA-03/inputs/quarter.csv'}


def check(ok,why):
    if not ok:
        raise ValueError(why)


def read(path):
    with path.open(newline='',encoding='utf-8') as stream:
        return list(DictReader(stream))


def load():
    sha=lambda f:sha256(f.read_bytes()).hexdigest()
    check(sha(HERE/'inputs.sha256')==(HERE/'frozen.txt').read_text().splitlines()[1].split()[0],'Manifest changed')
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split(maxsplit=1)
        check(sha(HERE/name)==digest,'Changed '+name)
    districts,weeks=map(read,PACKET.values())
    check([r['district'] for r in districts]==list('ABC'),'Districts')
    rows=[tuple(map(int,r.values())) for r in weeks]
    check([r[0] for r in rows]==list(range(1,14)) and all(min(r)>=0 for r in rows),'Invalid weekly resource')
    check(sum(r[3] for r in rows)==64,'Request count')
    return districts,rows


def equal(row,expected):
    check(list(row.values())==list(map(str,expected)),f'Historical row {row} vs {expected}')


def district_controls():
    catalog=[]
    for a,b,c in product(range(9),range(7),range(6)):
        catalog.append((a,b,c,a+b+c,min(a,b,c),100*a+200*b+150*c,a+2*b+2*c+(c>0)))
    source=read(ALLOC/'allocations.csv')
    check(len(catalog)==len(source),'Catalog length')
    for r,x in zip(source,catalog):
        equal(r,x)
    front=[]
    for teach,floor in product((0,3,6),range(4)):
        eligible=[x for x in catalog if x[4]>=floor and x[6]+teach<=16]
        for visits in sorted({x[3] for x in eligible}):
            winner=min((x for x in eligible if x[3]==visits),key=lambda x:(x[5],-x[4],-x[0],-x[1]))
            front.append([teach,floor,winner[5],visits,*winner[:3]])
    original=read(ALLOC/'frontier.csv')
    check(len(front)==len(original),'Frontier count')
    for row,values in zip(original,front):
        equal(row,values)
    pilot=read(ALLOC/'HF-05.csv')
    for r in pilot:
        tag,cost,_,teach,_,floor=r['setting'].split()
        choices=[x for x in catalog if x[5]<=int(cost) and x[6]+int(teach)<=16]
        best=max((x for x in choices if x[4]>=int(floor)),key=lambda x:(x[3],x[4],-x[5],x[:3]),default=None)
        if best:
            a,b,c,v,_,usd,h=best
            equal(r,[r['setting'],1,v,a,b,c,usd,h,max(x[3] for x in choices)-v])
        else:
            equal(r,[r['setting'],0,-1,0,0,0,0,0,-1])
    later=read(HERE.parent/'allocation/results/HF-05.csv')
    for r in later:
        cap,t,f,loss=map(int,list(r.values())[:4])
        enforce=r['window']=='weekly'
        menu=[x for x in catalog if x[5]<=cap and x[6]+t<=16]
        second=[x for x in menu if x[6]+t+loss<=16]
        maximum=max(x[3] for x in menu)+max(x[3] for x in second)
        best=details=None
        for a,b in product(menu,second):
            worst=min(a[4],b[4])
            coverage=worst if enforce else min(u+v for u,v in zip(a[:3],b[:3]))//2
            if coverage<f:
                continue
            rank=(a[3]+b[3],worst,-a[5]-b[5],-abs(a[3]-b[3]),a[:3],b[:3])
            if best is None or rank>best:
                missed=[max(0,f-v) for v in (*a[:3],*b[:3])]
                best=rank
                details=[1,rank[0],maximum-rank[0],sum(m>0 for m in missed),max(missed),-rank[2],
                         *a[:3],a[5],a[6],*b[:3],b[5],b[6]]
        equal(r,[cap,t,f,loss,r['window'],*(details or [0]+['']*15)])
    check(len(pilot)==48 and len(later)==192 and pilot==read(ROOT/'labs/HF-05/comparison.csv'),'HF-05 controls')
    return dict(pilot='HF-05',settings=len(pilot),lab=len(pilot),details=len(source)+len(front),
                later=len(later),weeks=0)


def roster(calendar,teach,extra,loss):
    issued=[]
    consumed=0
    for (week,paid,mandatory,blocks),added in zip(calendar,extra):
        issued.extend([week]*blocks)
        available=paid+added-loss*(week in (4,8,12))
        service=min(mandatory,available)
        teaching=min(teach,available-service)
        residual=available-service-teaching
        work=min(residual//4,len(issued)-consumed)
        consumed+=work
        backlog=len(issued)-consumed
        age=week-issued[consumed]+1 if backlog else 0
        yield [week,available,service,mandatory-service,teaching,teach-teaching,residual,
               work*4,residual%4,residual//4-work,backlog,age]


def quarter_summary(rows,relief):
    totals=[sum(r[k] for r in rows) for k in range(1,9)]
    return [*totals,rows[-1][10],relief*45,int(totals[2]+totals[4]==0)]


def office_controls(calendar):
    pilot=read(OFFICE/'RA-03.csv')
    archived=read(OFFICE/'calendar.csv')
    for idx,r in enumerate(pilot):
        t,h,s=map(int,r['setting'].split('-'))
        log=list(roster(calendar,t,[h]*13,s*8))
        equal(r,[r['setting'],*quarter_summary(log,h*13)])
        for old,counts in zip(archived[13*idx:13*idx+13],log):
            equal(old,[r['setting'],*counts])
    later=read(LATER/'RA-03.csv')
    weeks=read(LATER/'weeks.csv')
    by_case=defaultdict(list)
    fixed={}
    for r in weeks:
        by_case[tuple(r.values())[:4]].append(r)
    for r in later:
        k=tuple(r.values())[:4]
        rows=by_case[k]
        extra=[int(a['added_h']) for a in rows]
        check(len(rows)==13 and sum(extra)==int(k[1]) and
              all(0<=q<=28 and q%4==0 for q in extra),'Relief hours')
        check(fixed.setdefault(k[:3],extra)==extra,'Relief recourse in old controls')
        log=list(roster(calendar,int(k[0]),extra,8*(k[3]=='stress')))
        for old,counts,h in zip(rows,log,extra):
            equal(old,[*k,*counts,h])
        equal(r,[*k,*quarter_summary(log,sum(extra)),sum(a[10] for a in log),
                 sum(a[9] for a in log)*4,max(extra)])
    check(pilot==read(ROOT/'labs/RA-03/comparison.csv') and
          (len(pilot),len(archived),len(later),len(weeks))==(12,156,108,1404),'Office lengths')
    return dict(pilot='RA-03',settings=len(pilot),lab=len(pilot),details=len(archived),
                later=len(later),weeks=len(weeks))
