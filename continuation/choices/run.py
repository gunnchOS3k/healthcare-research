"""Fictional inventory comparisons."""
import argparse,csv,hashlib
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(key,file,*columns):
    with (ROOT/key/"inputs"/(file+".csv")).open() as f: data=list(csv.DictReader(f))
    mapping={tuple(r[k] for k in columns):r for r in data}
    require(data and len(mapping)==len(data),"key")
    return mapping

def wording(r,policy):
    text=r["wording"].lower().split()
    needs={"count"}
    if policy!="count":
        if "exactly" in text:needs.add("accuracy")
        if "disorder" in text:needs.update(("purpose","accuracy"))
        if policy=="broad" or r["audience"]=="team":needs.add("audience")
    return needs

def claims():
    rows=list(read("HP-02","copy","id").values())
    summary,trace=[],[]
    for policy,lost in product(("count","full","broad"),("none","accuracy")):
        name=policy+" lost "+lost
        log=[]
        for r in rows:
            needs=wording(r,policy)
            gaps=needs-(set(r["proof"].split())-{lost})
            log.append(dict(setting=name,**r,requests=" ".join(sorted(needs)),missing=" ".join(sorted(gaps))))
        trace.extend(log)
        summary.append(dict(setting=name,incomplete=sum(bool(x["missing"]) for x in log),
                       gaps=sum(len(x["missing"].split()) for x in log),
                       questions=sum(len(x["requests"].split()) for x in log)))
    return summary,trace

def notice():
    rows=list(read("HP-03","notices","id").values())
    summary,trace=[],[]
    for restore,phone,down in product((0,1),(0,1),("none","phone","web")):
        name=f"recover {restore} add-phone {phone} down {down}"
        log=[]
        for r in rows:
            shown=(r["recorded"] if restore and r["recorded"] else r["shown"])
            valid=shown==r["recorded"] and shown in ("full","time")
            channels=set(r["channels"].split())
            if phone:channels.add("phone")
            good=(channels-{down}) & set(r["usable"].split())
            log.append(dict(setting=name,**r,final_reason=shown,reached=" ".join(sorted(good)),
                          reason_gap=int(not valid),channel_gap=int(not good),either=int(not good or not valid)))
        trace.extend(log)
        summary.append(dict(setting=name,deficient=sum(x["either"] for x in log),
                       bad_reasons=sum(x["reason_gap"] for x in log),unreachable=sum(x["channel_gap"] for x in log),
                       phone_only_unreachable=sum(x["channel_gap"] for x in log if x["usable"]=="phone")))
    return summary,trace

def latest(events,key,t):
    return max(((m,v) for (k,m),v in events.items() if key==k and m<=t),default=(-1,"unknown"))[1]

def consent():
    history=read("HP-05","history","person","minute")
    events={(k,int(t)):r["choice"] for (k,t),r in history.items()}
    require(len(events)==len(history) and set(events.values())<={"allow","decline","withdraw"},"event")
    jobs=list(read("HP-05","jobs","job").values())
    summary,trace=[],[]
    for steps,lag in product((1,2,3),(0,5,10)):
        name=f"{steps} checks lag {lag}"
        log=[]
        for r in jobs:
            times=[int(r[k]) for k in ("queued","sent","used")]
            require(sorted(times)==times and times[0]>=0,"order")
            live=[latest(events,r["person"],t) for t in times]
            seen=[latest(events,r["person"],t-lag) for t in times]
            send=all(s=="allow" for s in seen[:min(steps,2)])
            use=send and (steps<3 or seen[2]=="allow")
            log.append(dict(setting=name,**r,truth=" ".join(live),cached=" ".join(seen),
                       send=int(send),use=int(use),wrong_send=int(send and live[1]!="allow"),
                       wrong_use=int(use and live[2]!="allow"),blocked=int(not use and live==["allow"]*3)))
        trace.extend(log)
        summary.append(dict(setting=name,**{k:sum(x[k] for x in log) for k in ("wrong_send","wrong_use","send","use","blocked")}))
    return summary,trace

def build(out):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)
    out.mkdir(parents=True,exist_ok=False)
    for project,fn in (("HP-02",claims),("HP-03",notice),("HP-05",consent)):
        main,trace=fn()
        require(len(set(r["setting"] for r in main))==len(main),"duplicate")
        for tag,rows in (("",main),("-trace",trace)):
            with (out/(project+tag+".csv")).open("w",newline="") as f:
                w=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
        print(project,len(main),len(trace))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    build(p.parse_args().folder)
