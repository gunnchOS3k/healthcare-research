"""Private synthetic center. Freeze operations before comparing settlement timing."""
import csv
import hashlib
import itertools
from collections import Counter,defaultdict
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
SRC=HERE.parent/"intake"
DESK=HERE.parent/"desk_window"/"results"
GATES=("linked","separate")
PLANS=("base","cart","relief")
BUDGETS=(1800,2400,3000)
DEPOSITS=(0,600)
# trigger, inclusive minute of day, lag, count banking days only
TERMS={
 "booking_end":("arrival",1439,2,True),
 "booking_16":("arrival",960,2,True),
 "post_end":("post",1439,2,True),
 "post_16":("post",960,2,True),
 "post_15":("post",900,2,True),
 "prior_0":("post",1439,0,False),
 "prior_30":("post",1439,30,False)}
AMOUNT=100
INITIAL=1800
FLOOR=500
CHECK_SEEDS=(0,255,256,511)


def require(ok,tag):
    if not ok:
        raise ValueError(tag)


def check_inputs():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        expected,filename=line.split("  ",1)
        require(hashlib.sha256((HERE/filename).read_bytes()).hexdigest()==expected,filename)
    require(__debug__, "Intake controls require normal Python assertions")


def read(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def index(table,fields):
    result={}
    for r in table:
        k=tuple(r[f] for f in fields.split())
        require(k not in result,k)
        result[k]=r
    return result


def save(path,rows):
    with path.open("x",newline="") as f:
        w=csv.DictWriter(f,rows[0],lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def settlement(stamp,cut,lag,bank):
    """Absolute timestamp in minutes. Return one-based acceptance and credit day."""
    require(stamp>=0 and 0<=cut<1440 and lag>=0,"invalid clock")
    day,minute=divmod(stamp,1440)
    day+=int(minute>cut)
    if not bank:
        return day+1,day+lag+1
    if day%7>=5:
        day+=7-day%7
    credit=day
    for _ in range(lag):
        credit+=1
        if credit%7==5:
            credit+=2
    return day+1,credit+1


def make_ops():
    """Reopen frozen operating engine, never write its outputs."""
    check_inputs()
    spec=spec_from_file_location("intake_cash_source",SRC/"model.py")
    engine=module_from_spec(spec)
    spec.loader.exec_module(engine)
    opening=engine.load()[engine.case(16)]
    prior=[r for r in read(DESK/"daily.csv") if r["case"]==engine.case(16)]
    early=[int(r["spend_usd"]) for r in prior]
    require(early==[1145,1074] and opening[1]==[(1145,7),(1074,12)],"opening")
    def selected(f):
        return [r for r in read(SRC/"results"/(f+".csv")) if r["early"]=="16" and r["n"]=="10"]
    key="gate plan seed"
    old=index(selected("runs"),key)
    days=index(selected("days"),key+" day")
    visits=index(selected("visits"),key+" visit")
    training=index(read(SRC/"results"/"arrivals.csv"),"seed visit")
    cohorts=index([r for r in read(SRC/"evaluation"/"streams.csv") if r["plan"]!="cart" or r["width"]=="30"],key)
    opdays=[]; extracts=[]; control=[]; summaries=[]; flows=[]; invoices=[]
    def prior_check(row,data):
        require(all(row[k]==str(v) for k,v in data.items()),"intake mismatch")
    for seed in range(512):
        wave=engine.intake(seed)
        if seed<256:
            for v in wave:
                prior_check(training.pop((str(seed),v.visit)),{k:getattr(v,k) for k in ("arrival","stay","forms","transport")})
        requests=engine.select(wave,10)
        require(len(requests)==30,"volume")
        ids=None
        for g,p in itertools.product(GATES,PLANS):
            arm=(g,p,str(seed))
            tags=dict(gate=g,plan=p,seed=seed)
            totals,working,patients=engine.run(opening,requests,g,p)
            require(len(patients)==len({v.visit for v in patients})==58,"episode identity")
            shape=sorted((x.visit,x.arrival,x.stay,x.forms,x.transport) for x in patients)
            if ids is None:
                ids=shape
            require(ids==shape,"unmatched demand")
            if seed<256:
                prior_check(old.pop(arm),totals)
            ref=cohorts.pop(arm)
            prior_check(ref,dict(cost=totals["total_cost"],wait=totals["new_total"],
                advance=totals["advance30"],deadline=1-totals["by168"]))
            full=early+[row["total_usd"] for row in working]
            require(sum(full)==totals["total_cost"] and totals["audited"]==58,"work and spend")
            bydate=defaultdict(Counter)
            for v in patients:
                if seed in (0,255):
                    prior_check(visits.pop(arm+(v.visit,)),vars(v))
                if seed in CHECK_SEEDS:
                    extracts.append(dict(**tags,visit=v.visit,arrival=v.arrival,placed=v.placed,clean=v.clean,post=v.post,audit=v.audit))
                for name in ("arrival","post","clean","audit"):
                    day,t=divmod(getattr(v,name),1440)
                    bydate[day+1][name]+=1
                    if name in ("arrival","post"):
                        for cut in (900,960):
                            bydate[day+1][name+str(cut)]+=int(t<=cut)
            require(max(bydate)<=len(full),"tail event")
            for day,cost in enumerate(full,1):
                z=bydate[day]
                if day<=2:
                    x=prior[day-1]
                    require(int(x["shared_usd"])+int(x["direct_usd"])==cost and
                            z["post"]*15==int(x["post_min"]) and z["audit"]*30==int(x["audit_min"]),"opening work")
                else:
                    x=working[day-3]
                    require(day==x["day"] and (z["clean"],z["post"],z["audit"])==(x["kits"],x["post"],x["audit"]),"daily activity")
                    require(5*z["clean"]+8*z["audit"]==x["direct_usd"] and
                            sum(x[k+"_usd"] for k in ("office","terminal","crew","carts","upgrade","direct"))==cost,"daily cost")
                    if seed in (0,255):
                        prior_check(days.pop(arm+(str(day),)),x)
                opdays.append(dict(**tags,day=day,operating=cost,arrivals=z["arrival"],
                    arrivals_by16=z["arrival960"],posts=z["post"],posts_by15=z["post900"],
                    posts_by16=z["post960"],clean=z["clean"],audits=z["audit"]))
            for term,condition in TERMS.items():
                retain=seed in CHECK_SEEDS
                r,cash,bills=price(patients,full,condition,retain)
                require(r["settled"]==totals["settled"] and r["eligible"]==58,"cohort close")
                if term.startswith("prior_"):
                    require(r["need0"]==totals["advance"+term[6:]],"advance control")
                summaries.append(dict(**tags,term=term,wait_total=totals["new_total"],last_audit=totals["last_min"],cost=totals["total_cost"],**r))
                if retain:
                    flows.extend(dict(**tags,term=term,**d) for d in cash)
                    invoices.extend(dict(**tags,term=term,**x) for x in bills)
    require(not old and not days and not visits and not training and not cohorts,"unmatched prior rows")
    return dict(operations=opdays,events=extracts,streams=summaries,balances=flows,receipts=invoices)


def price(visits,spending,condition,keep=False):
    trigger,cut,lag,bank=condition
    require(len({v.visit for v in visits})==len(visits) and len(spending)>=3,"unique visits and opening days")
    credits=Counter();posts=Counter();released=Counter();unposted=Counter();bills=[]
    for v in visits:
        require(0<=v.arrival<=v.post<=v.audit,"visit chronology")
        t=getattr(v,trigger)
        accepted,due=settlement(t,cut,lag,bank)
        posted=v.post//1440+1
        credits[due]+=1
        posts[posted]+=1
        released[t//1440+1]+=1
        if due<posted:
            unposted[due]+=1;unposted[posted]-=1
        if keep:
            bills.append(dict(visit=v.visit,trigger_min=t,post_day=posted,accepted=accepted,credit_day=due,usd=AMOUNT))
    running=INITIAL
    open_unposted=visible=posted_n=paid_n=0
    troughs=[];ledger=[]
    for i in range(1,max(len(spending),max(credits))+1):
        expense=spending[i-1] if i<=len(spending) else 0
        before=running-expense
        running=before+AMOUNT*credits[i]
        troughs.append(before)
        visible+=released[i];paid_n+=credits[i];posted_n+=posts[i];open_unposted+=unposted[i]
        receivable=posted_n-(paid_n-open_unposted)
        require(min(open_unposted,receivable,visible-paid_n)>=0,"unbalanced receipts")
        if keep:
            ledger.append(dict(day=i,cost=expense,triggered=released[i],posted=posts[i],paid=credits[i],
                    trigger_unpaid=visible-paid_n,posted_unpaid=receivable,paid_unposted=open_unposted,
                    before=before,receipts=AMOUNT*credits[i],close=running,workshop=600*int(i==3),
                    before600=before-600*int(i>=3),close600=running-600*int(i>=3)))
    require(paid_n==visible==posted_n==len(visits) and receivable==open_unposted==0,"incomplete payment")
    require(running==INITIAL+paid_n*AMOUNT-sum(spending),"reconciliation")
    pre=min(troughs[:2]);post=min(troughs[2:])
    charged=[x-600*int(i>=3) for i,x in enumerate(troughs,1)]
    return dict(eligible=visible,last_receipt=max(credits),settled=running,
                low_before_day3=pre,low_from_day3=post,need0=max(0,-min(pre,post)),
                need600=max(0,-min(charged)),peak_day600=charged.index(min(charged))+1),ledger,bills


def headroom(runs,limit):
    require(len(runs)==256 and len({r["seed"] for r in runs})==256,"incomplete sample")
    if any(r["last_audit"]>7*1440 or r["low_before_day3"] < -limit for r in runs):
        return None
    amount=min(min(r["settled"]-FLOOR,limit+r["low_from_day3"]) for r in runs)
    return amount if amount>=0 else None


def choose(arms,limit,charge):
    eligible=[]
    for plan,rows in arms.items():
        ceiling=headroom(rows,limit)
        if ceiling is not None and charge<=ceiling:
            eligible.append((sum(x["cost"] for x in rows),sum(x["wait_total"] for x in rows),plan))
    if not eligible:
        return "hold"
    cutoff=min(x[1] for x in eligible)+256*30*15
    return min(x for x in eligible if x[1]<=cutoff)[2]


def stats(rows,limit,charge):
    def invalid(r):
        return r["last_audit"]>10080 or r["need"+str(charge)]>limit or r["settled"]-charge<FLOOR
    peak=max(r["need"+str(charge)] for r in rows)
    witness=min((r["seed"] for r in rows if r["need"+str(charge)]==peak))
    return dict(mean_wait=f'{sum(r["wait_total"] for r in rows)/7680:.8f}',
        mean_cost=f'{sum(r["cost"] for r in rows)/256:.8f}',peak_need=peak,witness=witness,
        over_limit=sum(r["need"+str(charge)]>limit for r in rows),
        worst_excess=max(0,peak-limit),floor_breach=sum(r["settled"]-charge<FLOOR for r in rows),
        min_final=min(r["settled"]-charge for r in rows),late=sum(r["last_audit"]>10080 for r in rows),
        failures=sum(invalid(r) for r in rows))


def decisions(streams):
    pool=defaultdict(list)
    for r in streams:
        pool[r["gate"],r["term"],r["plan"],r["seed"]//256].append(r)
    rows=[];limits=[];transfers=[];checks=[]
    for gate,term,limit in itertools.product(GATES,TERMS,BUDGETS):
        fit={p:pool[gate,term,p,0] for p in PLANS}
        for p,arm in fit.items():
            maximum=headroom(arm,limit)
            limits.append(dict(gate=gate,term=term,reserve=limit,plan=p,
                max_deposit=maximum if maximum is not None else "",
                bridge_cap=min(r["low_from_day3"] for r in arm)+limit,
                floor_cap=min(r["settled"] for r in arm)-FLOOR,
                pre_need=max(0,-min(r["low_before_day3"] for r in arm)),
                miss168=sum(r["last_audit"]>10080 for r in arm)))
        for amount in DEPOSITS:
            key=dict(gate=gate,term=term,reserve=limit,deposit=amount)
            p=choose(fit,limit,amount)
            dummy=stats(fit["base"],limit,amount)
            extra={prefix+k:"" for prefix in ("fit_","test_") for k in dummy}
            if p!="hold":
                for j,prefix in enumerate(("fit_","test_")):
                    s=stats(pool[gate,term,p,j],limit,amount)
                    extra.update({prefix+k:v for k,v in s.items()})
                require(extra["fit_failures"]==0,"invalid choice")
                if term.startswith("booking"):
                    alt=term.replace("booking","post")
                    for j,split in enumerate(("development","transfer")):
                        s=stats(pool[gate,alt,p,j],limit,amount)
                        transfers.append(dict(**key,plan=p,actual=alt,sample=split,**s))
            rows.append(dict(**key,choice=p,**extra))
    for old in read(SRC/"evaluation/choices.csv"):
        if old["width"]!="30":
            continue
        g=old["gate"];b=int(old["reserve"])
        arm={p:pool[g,"prior_30",p,0] for p in PLANS}
        decision=choose(arm,b,0)
        require(old["choice"]==decision,"prior policy")
        checks.append(dict(gate=g,reserve=b,prior=old["choice"],replayed=decision))
    return dict(choices=rows,limits=limits,misclassification=transfers,controls=checks)


def build(folder):
    tables=make_ops()
    tables.update(decisions(tables["streams"]))
    folder.mkdir()
    for k,r in tables.items():
        save(folder/(k+".csv"),r)
    print({k:len(r) for k,r in tables.items()})


if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"results")
