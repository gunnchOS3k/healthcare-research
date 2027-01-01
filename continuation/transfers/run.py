"""Read synthetic CSV inputs only. Pass a fresh output folder as the first argument."""
from pathlib import Path
import csv, hashlib, sys
from decimal import Decimal as D, ROUND_HALF_UP
from itertools import product

ROOT=Path(__file__).resolve().parent

def check(ok,context):
    if not ok: raise ValueError(context)

def load(folder,name):
    with (ROOT/folder/"inputs"/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))

def save(out,filename,table):
    with (out/(filename+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,list(table[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(table)

def key(rows,*names):
    result={tuple(r[n] for n in names):r for r in rows}
    check(len(rows)==len(result),"repeated key")
    return result

def leg(reg,event,end,lag):
    gaps=[]
    conflicts=[]
    for field in ("task","language","due","owner"):
        official=reg[field if field!="owner" else "owner_"+event["to"]]
        if not event[field]: gaps.append(field)
        elif event[field]!=official: conflicts.append(field)
    ack=event["ack_minute"]
    if not ack: gaps.append("ack")
    elif int(ack)<int(event["minute"]): conflicts.append("premature")
    elif int(ack)+lag>end: conflicts.append("late")
    return gaps,conflicts

def handoffs():
    source=key(load("HQ-04","register"),"case")
    events=key(load("HQ-04","events"),"case","to")
    check(len(source)==8 and set(events)=={(k,u) for k, in source for u in "BC"},"leg missing")
    totals=[]
    audit=[]
    for mode,delay in (("free",0),("required",0),("verified",0),("verified",5),("verified",15)):
        setting=f"{mode} +{delay} min"
        accepted=false=possible=lost=missing=leg_fail=0
        for (case,),reg in source.items():
            check(all(reg.values()),"incomplete register")
            legs=[events[case,u] for u in "BC"]
            check(0<=int(legs[0]["minute"])<int(legs[1]["minute"]),"chronology")
            chain=truth=instant=True
            for i,e in enumerate(legs):
                end=min(int(reg["due"]),int(legs[1]["minute"])) if i==0 else int(reg["due"])
                gaps,conflicts=leg(reg,e,end,delay)
                local=not gaps and not conflicts
                original=not any(leg(reg,e,end,0))
                local_pass=mode=="free" or (not gaps if mode=="required" else local)
                missing+=len(gaps)
                leg_fail+=int(not local)
                prior=chain
                chain=chain and local_pass
                truth=truth and local
                instant=instant and original
                audit.append(dict(setting=setting,case=case,to=e["to"],absent=" ".join(gaps),conflict=" ".join(conflicts),
                                  cutoff_min=end,source_valid=int(local),policy_pass=int(local_pass),
                                  prior_pass=int(prior),chain_clear=int(chain)))
            accepted+=chain
            false+=int(chain and not truth)
            possible+=truth
            lost+=int(instant and not truth)
        totals.append(dict(setting=setting,cleared_chains=accepted,false_clears=false,held=8-accepted,valid_chains=possible,
                           missed_fields=missing,invalid_legs=leg_fail,delay_losses=lost,review_min=delay*16))
    return totals,audit

def documentary(proofs,bids,age):
    controls=("privacy","support","exit")
    proof=key(proofs,"bid","control")
    check(set(proof)==set(product(bids,controls)),"incomplete control matrix")
    docs=[r["artifact"] for r in proofs if r["artifact"]]
    check(len(set(docs))==len(docs),"duplicate evidence ID")
    failures={b:[] for b in bids}
    for (bid,field),r in proof.items():
        check(int(r["age_days"])>=0,"negative evidence age")
        if r["promise"]!="yes" or not r["artifact"] or r["review"]!="verified" or int(r["age_days"])>age:
            failures[bid].append(field)
    return failures

def pv(b,y,m):
    start,fee,maint,exit_cost=[D(b[k+"_usd"]) for k in ("start","annual","maintenance","exit")]
    check(min(start,fee,maint,exit_cost)>=0,"negative fee")
    return start+sum((fee+maint*m)/D("1.05")**j for j in range(1,y+1))+exit_cost/D("1.05")**y

def money(x,unit="0.01"):return x.quantize(D(unit),rounding=ROUND_HALF_UP)

def selection(eligible):
    return min(eligible,key=lambda k:(-eligible[k][0],eligible[k][1],k)) if eligible else "hold"

def offers():
    bids={k[0]:v for k,v in key(load("DH-02","bids"),"bid").items()}
    proofs=load("DH-02","evidence")
    totals=[]
    detail=[]
    for age,years,mult,weight in product((90,60,30),(2,5),(D("1"),D("1.5")),(0,25,50,75,100)):
        setting=f"{age}d {years}y maint {mult}x price {weight}%"
        failures=documentary(proofs,bids,age)
        raw={}
        for k,b in bids.items():
            value=pv(b,years,mult)
            price=100*max(D(0),1-value/120000)
            good,n=int(b["scripted_successes"]),int(b["attempts"])
            check(0<=good<=n and n==20,"task count")
            ease=D(100*good)/n
            total=(weight*price+(100-weight)*ease)/100
            raw[k]=(total,value)
            detail.append(dict(setting=setting,bid=k,failed_controls=" ".join(failures[k]),cost_usd=money(value),
                              price_points=money(price,".0001"),ease_pct=ease,points=money(total,".0001")))
        eligible={k:v for k,v in raw.items() if not failures[k]}
        reg,overall=selection(eligible),selection(raw)
        pts,cost=eligible.get(reg,(D(-1),D(0)))
        totals.append(dict(setting=setting,qualified=len(eligible),choice=reg,points=money(pts,".0001"),
                           selected_cost_usd=money(cost),ungated=overall,ungated_fails=int(bool(failures[overall]))))
    return totals,detail

def build(out):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        sha,name=line.split("  ",1)
        check(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha,name)
    out.mkdir(parents=True,exist_ok=False)
    for label,model,details in (("HQ-04",handoffs,"handoff-audit"),("DH-02",offers,"bid-audit")):
        rows,trace=model()
        key(rows,"setting")
        save(out,label,rows)
        save(out,details,trace)
        print(label,len(rows),"settings",len(trace),"audit rows")

if __name__=="__main__": build(Path(sys.argv[1]))
