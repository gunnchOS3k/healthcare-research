"""Two independent, deterministic fictional exercises. No worker identifiers."""
import csv
import hashlib
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import product,combinations,accumulate
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PREV=ROOT.parent/"workforce"
COHORT=ROOT/"../../../projects/HW-01/cohorts.csv"
VACANCIES=ROOT/"../../growth/HW-03/inputs/openings.csv"


def verify():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        digest,file=line.split("  ",1)
        if hashlib.sha256((ROOT/file).read_bytes()).hexdigest()!=digest:
            raise ValueError("Changed input "+file)


def read(path):
    with path.open(newline="") as f:
        return list(csv.reader(f))[1:]


def save(out,name,columns,data):
    with (out/(name+".csv")).open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(columns.split())
        for row in data:
            if len(row)!=len(columns.split()):
                raise ValueError((name,row))
            w.writerow([display(v) if isinstance(v,F) else v for v in row])


def compare(file,actual):
    expected=Counter(tuple(row) for row in read(file))
    got=Counter(tuple(map(str,row)) for row in actual)
    if expected!=got:
        raise ValueError((file,list((expected-got).items())[:1],list((got-expected).items())[:1]))
    return [str(file.relative_to(ROOT.parent.parent)) if file.is_relative_to(ROOT.parent.parent) else file.name,len(actual),0]


def display(value,places=8):
    return f"{float(value):.{places}f}"


def sources():
    groups=[]
    for unit,band,n,e,r,y in read(COHORT):
        groups.append((unit+" "+band,int(n),int(e),int(r),int(y)))
    if [r[0] for r in groups]!=["North 0-4","North 5+","South 0-4","South 5+"]:
        raise ValueError("Unknown stratum order")
    posts={k:(int(w),reason,int(c)) for k,w,reason,c in read(VACANCIES)}
    if len(posts)!=8:
        raise ValueError("Missing post")
    return groups,posts


def support(groups,extra):
    for key,n,e,r,y in groups:
        # Both known-answer classes must each be able to absorb all events.
        if not 0<=e<=e+extra<=min(y,r-y) or r>n:
            raise ValueError("Insufficient guaranteed capacity for "+key)
    return tuple(map(sum,zip(*(g[1:] for g in groups))))


def gap(n,e,k,j):
    if not (0<k<n and 0<=j<=k and 0<=e-j<=n-k):
        raise ValueError("Infeasible joint table")
    return 100*(F(j,k)-F(e-j,n-k))


def direction(a,b):
    return "positive" if a>0 else "negative" if b<0 else "unresolved"


def historical_people(groups):
    n,e,r,y=support(groups,0)
    upper=y+n-r
    margins,bounds,extrema=[],[],[]
    for label,N,E,R,Y in [*groups,("all staff",n,e,r,y)]:
        lo,hi=Y,Y+N-R
        for k in range(lo,hi+1):
            margins.append([label,N,E,k,0,E,display(gap(N,E,k,0),6),display(gap(N,E,k,E),6)])
        a,b=gap(N,E,hi,0),gap(N,E,lo,E)
        bounds.append([label,display(a,6),display(b,6),hi,0,lo,E])
        if label!="all staff":
            extrema.append((a,b))
    bounds.append(["equal stratum weights",*[display(sum(v)/4,6) for v in zip(*extrema)],"","","",""])
    totals=[[k,display(gap(n,e,k,0)),display(gap(n,e,k,e))] for k in range(y,upper+1)]
    exits=[]
    for q in range(e+1):
        for s in range(q+1):
            a,b=gap(n,e,upper,s),gap(n,e,y,e-q+s)
            exits.append([q,s,display(a),display(b),direction(a,b)])
    witnesses=[]
    for k in (369,370):
        remaining=k-y
        left=24
        for name,N,E,R,Y in groups:
            added=min(N-R,remaining)
            joint=min(E,left)
            left-=joint
            remaining-=added
            witnesses.append([k,name,N,E,R,Y,added,Y+added,joint,E-joint,display(gap(n,e,k,24))])
    return [compare(PREV/(prefix+"results/"+name+".csv"),table)
            for prefix,name,table in (("","margins",margins),("","bounds",bounds),
                   ("linkage/","totals",totals),("linkage/","exits",exits),("linkage/","witness",witnesses))]


def contrasts(groups,changes):
    n=[r[1] for r in groups]
    e=[r[2]+m for r,m in zip(groups,changes)]
    if len(changes)!=4 or any(v<0 or t>size for v,t,size in zip(changes,e,n)):
        raise ValueError("Invalid moves")
    north,south=[100*(F(e[i+1],n[i+1])-F(e[i],n[i])) for i in (0,2)]
    pooled=100*(F(sum(e[1::2]),sum(n[1::2]))-F(sum(e[::2]),sum(n[::2])))
    return north,south,pooled


def standard(w,n,s):
    return (w*n+(100-w)*s)/100


def people(out,groups):
    n,e,r,y=support(groups,15)
    a,b,p=contrasts(groups,[0]*4)
    main,details,item=[],[],[]
    for m in range(16):
        for h,w in product(range(2*m+1),(25,50,75)):
            grid=[]
            for x in range(max(0,h-m),min(h,m)+1):
                moves=(m-x,x,m-h+x,h-x)
                north,south,pooled=contrasts(groups,moves)
                value=standard(w,north,south)
                grid.append((value,x))
                details.append([m,h,w,*moves,north,south,pooled,value])
            low,low_x=min(grid)
            high=max(val for val,x in grid)
            high_x=min(x for val,x in grid if val==high)
            ties=[x for val,x in grid if not val]
            main.append([m,h,w,len(grid),p,standard(w,a,b),pooled,low,high,low_x,high_x,
                         min(ties,default=-1),int(low<0),int(bool(ties)),int(high>0)])
        for j in (17,33):
            # Monotone in joint count and inverse in total affirmative count.
            lower,upper=gap(n,e,y+n-r,j),gap(n,e,y,j)
            left,right=gap(n,e+2*m,y+n-r,j),gap(n,e+2*m,y,j+2*m)
            item.append([m,j,e,e+2*m,lower,upper,direction(lower,upper),left,right,direction(left,right)])
    keys="per_unit high_moves north_pct "
    save(out,"A04",keys+"tables employer_pool_pp employer_std_pp job_pool_pp job_min_pp job_max_pp min_x max_x tie_x can_negative can_equal can_positive",main)
    save(out,"allocations",keys+"north_low north_high south_low south_high north_job_pp south_job_pp pooled_job_pp standard_job_pp",details)
    save(out,"item","per_unit hypothetical_yes_exits employer_events job_events employer_min_pp employer_max_pp employer_sign job_min_pp job_max_pp job_sign",item)


def shifts(posts,duration,omit=(),move=None):
    # One spell per opening. Each tuple is post, opening, fill, recruitment, external hire.
    if move:
        source,target,policy=move
        if (policy not in ("reuse","restart") or source in omit or target in omit or
            not posts[target][0]<posts[source][0]<posts[target][0]+duration):
            raise ValueError("No eligible transfer")
    result=[]
    for post,(start,reason,fee) in posts.items():
        if post in omit:
            continue
        finish=start+duration
        external=1
        if move and post==target:
            finish=posts[source][0]
            external=0
        if move and post==source and policy=="reuse":
            finish=posts[target][0]+duration
            fee=0
        result.append((post,start,finish,fee,external))
    return result


def calendar(spells,end,pool,external,internal):
    rows=[]
    for w in range(1,end+1):
        open_posts=sorted((s,k) for k,s,f,c,ext in spells if s<=w<f)
        fees=sum(c for k,s,f,c,ext in spells if s==w)
        hires=sum(ext for k,s,f,c,ext in spells if f==w)
        transfers=sum(1-ext for k,s,f,c,ext in spells if f==w)
        units=len(open_posts)*40
        relief=min(units,pool)
        agency=units-relief
        training=45*(external*hires+internal*transfers)
        amount=fees+training+relief*25//2+agency*30
        ids="".join(k for s,k in open_posts)
        rows.append([w,ids[:pool//40],ids[pool//40:],hires,transfers,fees,training,relief,agency,amount])
    return rows


def historical_money(posts):
    summary,checks,pairs,ledger=[],[],[],[]
    for d,pool,ext in product((6,12),(40,120),(0,40)):
        end=max(t[0] for t in posts.values())+d
        base=calendar(shifts(posts,d),end,pool,ext,0)
        paths={}
        for k in range(9):
            for omit in combinations(sorted(posts),k):
                rows=calendar(shifts(posts,d,omit),end,pool,ext,0)
                paths["".join(omit)]=[0,*accumulate(r[-1] for r in rows)]
        for horizon,reason,price in product((52,end),("voluntary","all"),(16000,24000)):
            key=f"{d}-{pool}-{ext}-{'year' if horizon==52 else 'full'}-{reason}-{price}"
            costs=[sum(row[i] for row in base[:horizon]) for i in range(5,10)]
            allowed=[s for s in paths if reason=="all" or all(posts[k][1]==reason for k in s)]
            amounts=[[costs[-1]-paths[s][horizon] for s in allowed if len(s)==n]
                     for n in range(1+max(map(len,allowed)))]
            limits=[next((k for k,v in enumerate(amounts) if fn(v)>=price),-1) for fn in (max,min)]
            scores=[*limits,min(amounts[2])-price,max(amounts[2])-price]
            summary.append([key,*costs,*scores])
            checks.append([key,costs[-1],*scores])
            if (d,pool,ext,horizon,reason)!=(6,40,40,end,"voluntary"):
                continue
            for s in allowed:
                if len(s)!=2:
                    continue
                net=[]
                excess=[]
                for w in range(end+1):
                    gross=paths[""][w]-paths[s][w]
                    net.append(gross-price)
                    excess.append(sum(paths[""][w]-paths[j][w] for j in s)-gross)
                    ledger.append([s,price,w,net[-1],excess[-1]])
                first=next((i for i,v in enumerate(net) if v>=0),"unrecovered")
                pairs.append([s,price,net[52],net[-1],first,excess[52],excess[-1]])
    return [compare(ROOT.parent.parent/"growth/results/HW-03.csv",summary),
            compare(PREV/"results/check.csv",checks),compare(PREV/"results/pairs.csv",pairs),
            compare(PREV/"results/trace.csv",ledger)]


def funding(out,posts):
    all_rows,weekly,matches=[],[],[]
    voluntary=[s for s in posts if posts[s][1]=="voluntary"]
    for d,pool in product((6,12),(40,120)):
        end=max(t[0] for t in posts.values())+d
        base=calendar(shifts(posts,d),end,pool,40,0)
        for source,target,other in product(voluntary,posts,voluntary):
            if len({source,target,other})<3:
                continue
            if not posts[target][0]<posts[source][0]<posts[target][0]+d:
                continue
            for train in (0,40):
                keys=[source,target,other,d,pool,train]
                policies={"stay":shifts(posts,d,(source,other))}
                for mode in ("reuse","restart"):
                    policies[mode]=shifts(posts,d,(other,),(source,target,mode))
                schedules={"baseline":base,**{mode:calendar(spells,end,pool,40,train) for mode,spells in policies.items()}}
                for mode,rows in schedules.items():
                    if sum(r[3] for r in rows)!=(8 if mode=="baseline" else 6):
                        raise ValueError("External hire count")
                    weekly.extend([*keys,mode,*row] for row in rows)
                for price,horizon in product((16000,24000),(52,end)):
                    key=[*keys,price,horizon]
                    cost=sum(r[-1] for r in base[:horizon])
                    nets=[]
                    for mode in policies:
                        rows=schedules[mode][:horizon]
                        exposure=[sum(r[i] for r in rows) for i in range(3,10)]
                        saving=cost-exposure[-1]
                        net=saving-price
                        nets.append(net)
                        all_rows.append([*key,mode,2,2-int(mode!="stay"),*exposure,cost,saving,net,int(net>=0)])
                    stay,reuse,restart=nets
                    matches.append([*key,*nets,stay-reuse,reuse-restart,int(stay>=0>reuse),int(stay>=0>restart)])
    keys="source destination second weeks relief_h transfer_train_h "
    save(out,"calendar",keys+"policy week internal_posts agency_posts hires moves recruitment_usd training_usd internal_h agency_h spend_usd",weekly)
    controls=keys+"price_usd through_week "
    save(out,"G14",controls+"policy employer_exits_avoided job_exits_avoided hires moves recruitment_usd training_usd internal_h agency_h spend_usd baseline_usd gross_usd net_usd covered",all_rows)
    save(out,"matched",controls+"stay_net reuse_net restart_net transfer_cost_usd reset_cost_usd reuse_flip restart_flip",matches)


def run(out):
    verify()
    groups,posts=sources()
    control=historical_people(groups)+historical_money(posts)
    out.mkdir()
    save(out,"controls","prior matched differences",control)
    people(out,groups)
    funding(out,posts)


if __name__=="__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
