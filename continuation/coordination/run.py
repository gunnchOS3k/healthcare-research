"""Fictional transfer, family scheduling and evidence checks."""
import argparse,csv,hashlib
from itertools import combinations,product
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def require(ok,why):
    if not ok: raise ValueError(why)
def read(project,file,key):
    with (ROOT/project/"inputs"/(file+".csv")).open() as f:
        rows=list(csv.DictReader(f))
    require(len(set(r[key] for r in rows))==len(rows) and rows,"keys")
    return rows

def acceptance(t,timeout,extra):
    reply=t["reply"]
    require(reply in ("yes","no","none") and bool(t["delay"])==(reply!="none"),"primary response")
    require(bool(t["backup_delay"])==bool(t["backup_owner"]),"backup")
    at=int(t["delay"]) if t["delay"] else None
    named=bool(t["owner"]) and "+" not in t["owner"]
    primary=reply=="yes" and named
    offers=[(at,0,t["owner"])] if primary else []
    requested=timeout
    if timeout is not None:
        if primary and at<=timeout:requested=None
        elif not primary and at is not None:requested=min(at,timeout)
        if requested is not None and t["backup_owner"]:
            offers.append((requested+int(t["backup_delay"])+extra,1,t["backup_owner"]))
    finish,_,owner=min(offers) if offers else (None,None,"")
    state="open" if finish is None else "late" if finish>int(t["due"]) else "on time"
    return dict(task=t["task"],case=t["case"],leg=t["transition"],backup_min=requested,
               owner=owner,accepted_min=finish,state=state,dual_reply=int(len(offers)==2))

def transfers():
    tasks=read("SP-03","tasks","task")
    require(len({(t["case"],t["transition"]) for t in tasks})==len(tasks)==10,"transition pairs")
    summary,trace=[],[]
    for timeout,extra in [(None,0),*product((30,60),(0,30))]:
        k="primary only" if timeout is None else f"backup {timeout} extra {extra}"
        log=[acceptance(t,timeout,extra) for t in tasks]
        late=[r for r in log if r["state"]!="on time"]
        summary.append(dict(setting=k,deadline_gaps=len(late),late=sum(r["state"]=="late" for r in log),
                       unresolved=sum(r["state"]=="open" for r in log),cases_with_gap=len({r["case"] for r in late}),
                       backup_requests=sum(r["backup_min"] is not None for r in log),
                       dual_reply=sum(r["dual_reply"] for r in log)))
        trace.extend(dict(setting=k,**r) for r in log)
    return summary,trace

def allocate(options,caps):
    def valid(a):return all(a.count(i)<=n for i,n in enumerate(caps))
    def rank(a):return (a.count(2),sum(choice==2 and transit for choice,(_,transit) in zip(a,options)),a)
    greedy=[]
    for slots,_ in options:
        greedy.append(next(i for i in [*slots,2] if valid(greedy+[i])))
    best=min((a for a in product(*[s+[2] for s,_ in options]) if valid(a)),key=rank)
    return tuple(greedy),best

def scheduling():
    people=sorted(read("SP-05","families","family"),key=lambda r:r["family"])
    times=read("SP-05","windows","slot")
    summary,trace=[],[]
    for pair,duration,delay in product(combinations(times,2),(45,60),(0,20,45)):
        label=f"{pair[0]['slot']} + {pair[1]['slot']} {duration}min bus +{delay}"
        caps=[int(x["capacity"]) for x in pair]
        options=[]
        for row in people:
            transit=row["mode"]=="bus"
            earliest=int(row["first_arrival"])+delay*transit
            latest=int(row["caregiver_home_by"])-int(row["return_minutes"])-duration
            possible=[i for i,w in enumerate(pair) if earliest<=int(w["start"])<=latest]
            options.append((possible,transit))
        greedy,best=allocate(options,caps)
        transit=sum(int(t and a!=2) for a,(_,t) in zip(best,options))
        summary.append(dict(setting=label,feasible=sum(bool(s) for s,t in options),greedy=len(people)-greedy.count(2),
                       placed=len(people)-best.count(2),bus_placed=transit,unplaced=best.count(2)))
        names=[x["slot"] for x in pair]+["unplaced"]
        for p,(opt,_),g,b in zip(people,options,greedy,best):
            trace.append(dict(setting=label,family=p["family"],mode=p["mode"],possible=" ".join(names[j] for j in opt),
                              greedy=names[g],assigned=names[b]))
    return summary,trace

def screen(gate,files,revision,stage):
    base=[r for r in files if int(r["stage"])<=stage and r["gate"]==gate["gate"]]
    assigned=[r for r in base if r["role"]==gate["required_role"]]
    verified=[r for r in assigned if r["verified"]=="yes"]
    valid=[r for r in verified if gate["version_bound"]=="no" or r["version"]==revision]
    reason="absent" if not base else "role" if not assigned else "unverified" if not verified else "version" if not valid else ""
    return verified,valid,reason

def evidence():
    gates=read("EX-04","rubric","gate")
    files=read("EX-04","files","record")
    require({r["gate"] for r in files}<={g["gate"] for g in gates},"unknown gate")
    summary,trace=[],[]
    for version,stage,bound in product(("v1","v2"),(1,2,3),(0,1)):
        label=f"{version} stage {stage} "+("versioned" if bound else "naive")
        supported=fragile=0
        for g in gates:
            verified,valid,why=screen(g,files,version,stage)
            chosen=valid if bound else verified
            supported+=int(bool(chosen))
            fragile+=int(bool(chosen and not valid))
            trace.append(dict(setting=label,gate=g["gate"],evidence=g["evidence"],
                              qualifying_records=" ".join(r["record"] for r in chosen),
                              passed=int(bool(chosen)),strict_gap=why))
        summary.append(dict(setting=label,supported=supported,missing=len(gates)-supported,
                            incompatible_passes=fragile,screen_complete=int(supported==len(gates))))
    return summary,trace

def build(out):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)
    out.mkdir(parents=True,exist_ok=False)
    for project,fn in (("SP-03",transfers),("SP-05",scheduling),("EX-04",evidence)):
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
