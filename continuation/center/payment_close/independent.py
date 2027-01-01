"""Independent receipt checks from original visit traces and daily counts. No model imports."""
from collections import defaultdict,Counter
from datetime import date,timedelta
from pathlib import Path
import csv

ROOT=Path(__file__).resolve().parent
INTAKE=ROOT.parent/"intake"
WORKDAYS=[i for i in range(1,61) if (date(2024,1,1)+timedelta(days=i-1)).weekday()<5]


def rows(p):
    with p.open(newline="") as f:
        yield from csv.DictReader(f)


def expect(ok,info):
    if not ok:
        raise ValueError(info)


def due(day,late,term):
    if term=="prior_0":
        return day
    if term=="prior_30":
        return day+30
    # Third acceptable weekday including today only when the cutoff has not passed.
    return [d for d in WORKDAYS if d>=day+int(late)][2]


def source_check(folder):
    def historical(r):
        return r["early"]=="16" and r["n"]=="10"
    prior={(r["gate"],r["plan"],r["seed"],r["visit"]):r
           for r in rows(INTAKE/"results/visits.csv") if historical(r)}
    spent={(r["gate"],r["plan"],r["seed"],int(r["day"])):int(r["total_usd"])
           for r in rows(INTAKE/"results/days.csv") if historical(r)}
    for x in rows(ROOT.parent/"desk_window/results/daily.csv"):
        if x["case"]=="16-16-60-0-60-60":
            for arm in {k[:3] for k in prior}:
                spent[arm+(1+int(x["day"]),)]=int(x["spend_usd"])
    traces=0
    by_arm=defaultdict(list)
    for r in rows(folder/"receipts.csv"):
        key=r["gate"],r["plan"],r["seed"],r["visit"]
        if key not in prior:
            continue
        v=prior[key]
        t=r["term"]
        stamp=int(v["arrival"] if t.startswith("booking") else v["post"])
        late=stamp%1440>({"16":960,"15":900}.get(t.split("_")[-1],1439))
        day=due(stamp//1440+1,late,t)
        expect((day,stamp,100)==tuple(int(r[f]) for f in ("credit_day","trigger_min","usd")),(key,t))
        by_arm[key[:3]+(t,)].append((v["visit"],day,int(v["post"])//1440+1))
        traces+=1
    expect(len(prior)==696 and traces==4872 and len(by_arm)==84,"source scope")
    for k,seq in by_arm.items():
        expect(len(set(v[0] for v in seq))==len(seq)==58,"identity")
    checked=0
    for r in rows(folder/"balances.csv"):
        key=r["gate"],r["plan"],r["seed"],r["term"]
        if key not in by_arm:
            continue
        d=int(r["day"]);logs=by_arm[key]
        debit=sum(spent.get(key[:3]+(i,),0) for i in range(1,d+1))
        low=1800-debit+100*sum(c<d for _,c,p in logs)
        end=1800-debit+100*sum(c<=d for _,c,p in logs)
        owed=sum(p<=d<c for _,c,p in logs)
        early=sum(c<=d<p for _,c,p in logs)
        expect((low,end,owed,early,low-600*(d>=3),end-600*(d>=3))==
               tuple(int(r[f]) for f in ("before","close","posted_unpaid","paid_unposted","before600","close600")),(key,d))
        checked+=1
    return traces,checked


def restate(folder):
    history=defaultdict(list)
    for r in rows(folder/"operations.csv"):
        history[r["gate"],r["plan"],r["seed"]].append(r)
    by=defaultdict(list)
    checked=0
    for r in rows(folder/"streams.csv"):
        key=r["gate"],r["plan"],r["seed"]
        t=r["term"];days=history[key];credits=Counter()
        col="arrivals" if t.startswith("booking") else "posts"
        for j,x in enumerate(days,1):
            n=int(x[col])
            eligible=int(x[col+"_by"+t.split("_")[1]]) if t.endswith(("_16","_15")) else n
            if eligible:
                credits[due(j,False,t)]+=100*eligible
            if n>eligible:
                credits[due(j,True,t)]+=100*(n-eligible)
        spend=sum(int(x["operating"]) for x in days)
        expect(max(credits)==int(r["last_receipt"]) and sum(credits.values())==5800,"receipts")
        expect(spend==int(r["cost"]) and 7600-spend==int(r["settled"]),"final cash")
        lows=[]
        for j in range(1,len(days)+1):
            lows.append(1800+sum(value for d,value in credits.items() if d<j)
                        -sum(int(x["operating"]) for x in days[:j]))
        expect((min(lows[:2]),min(lows[2:]))==(int(r["low_before_day3"]),int(r["low_from_day3"])),"low")
        for amount in (0,600):
            tmp=[v-amount*(j>=2) for j,v in enumerate(lows)]
            expect(int(r["need"+str(amount)])==max(0,-min(tmp)),"advance")
        by[key[0],t,key[1],int(key[2])<256].append(r)
        checked+=1
    expect(len(history)==3072 and checked==21504 and len(by)==84,"sample size")
    return by


def reselect(folder,by):
    checked=0
    for d in rows(folder/"choices.csv"):
        g,t=d["gate"],d["term"]
        fee=int(d["deposit"]);limit=int(d["reserve"])
        def failures(r):
            return int(r["need"+str(fee)])>limit or int(r["settled"])-fee<500 or int(r["last_audit"])>10080
        options=[]
        for p in ("base","relief","cart"):
            training=by[g,t,p,True]
            if any(map(failures,training)):
                continue
            options.append((sum(int(r["wait_total"]) for r in training),
                            sum(int(r["cost"]) for r in training),p))
        best="hold"
        if options:
            f=min(options)[0]
            best=min((c,w,p) for w,c,p in options if w-f<=115200)[2]
            test=by[g,t,best,False]
            expect(sum(map(failures,test))==int(d["test_failures"]),"transfer")
        expect(d["choice"]==best,(g,t,fee,limit))
        checked+=1
    expect(checked==84,"decision coverage")
    return checked


def audit(folder=ROOT/"results"):
    visits,n=source_check(folder)
    by=restate(folder)
    count=reselect(folder,by)
    return f"{visits} receipts and {n} balances against original event timestamps and charges. 21504 timing rows from daily counts. {count} choices reselected."


if __name__=="__main__":
    print(audit())
