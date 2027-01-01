"""Deterministic demonstrations of three fictional escalation policies."""
import argparse,csv,hashlib
from fractions import Fraction
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def require(ok,detail):
    if not ok: raise ValueError(detail)

def rows(project,name,key,text):
    with (ROOT/project/"inputs"/(name+".csv")).open() as f:
        table=list(csv.DictReader(f))
    require(table and len(set(r[key] for r in table))==len(table),"duplicate or missing rows")
    for r in table:
        for k,v in r.items():
            if k in text: require(v,"empty text")
            elif name=="backlogs" and not v: r[k]=None
            else:
                require(v.isdigit(),(k,v))
                r[k]=int(v)
    return table

def queue(project,filename,ident):
    data=rows(project,filename,ident,{ident,"unit"})
    require(all(x["unit"] in "AB" and x["budget"]>0 for x in data),"route")
    return sorted(data,key=lambda x:(x["opened"],x[ident]))

def appointments(tickets,roster,delay,lead,backup):
    require(lead in (0,90,240) and backup in (0,60) and delay in (None,0,30),"setting")
    free={k:max(row["start"],{"leadA":lead,"cover":backup}.get(k,0)) for k,row in roster.items()}
    trace=[]
    for t in tickets:
        options=[]
        for role,row in roster.items():
            extra=role=="cover"
            if (extra and delay is None) or row["unit"] not in ("both",t["unit"]): continue
            start=max(free[role],t["opened"]+(delay if extra else 0))
            finish=start+row["minutes"]
            if finish<=row["end"]: options.append((finish,extra,role,start))
        due=t["opened"]+t["budget"]
        if options:
            finish,_,role,start=min(options)
            free[role]=finish
            disposition="late" if finish>due else "on time"
        else:
            start=finish=None
            role=disposition="unassigned"
        trace.append(dict(**t,due=due,owner=role,start=start,accepted=finish,state=disposition))
    return trace

def ownership():
    tickets=queue("HQ-02","reports","ticket")
    roster={r["role"]:r for r in rows("HQ-02","roster","role",{"role","unit"})}
    require(len(tickets)==10 and set(roster)=={"leadA","leadB","cover"},"inventory")
    summary,trace=[],[]
    for lead,backup,delay in product((0,90,240),(0,60),(None,0,30)):
        if delay is None and backup:continue
        setting=f"A returns {lead}, "+("lead only" if delay is None else f"cover starts {backup}, lag {delay}")
        logs=appointments(tickets,roster,delay,lead,backup)
        trace.extend(dict(setting=setting,**r) for r in logs)
        late=sum(r["state"]=="late" for r in logs)
        unresolved=sum(r["owner"]=="unassigned" for r in logs)
        used=sum(r["accepted"]-r["start"] for r in logs if r["accepted"] is not None)
        require(used==sum(roster[r["owner"]]["minutes"] for r in logs if r["accepted"] is not None),"service")
        summary.append(dict(setting=setting,missed_pct=(late+unresolved)*10,on_time=10-late-unresolved,
                            late=late,unassigned=unresolved,cover_count=sum(r["owner"]=="cover" for r in logs),
                            B_missed=sum(r["unit"]=="B" and r["state"]!="on time" for r in logs),active_min=used))
    return summary,trace

def desk(cases,policy,away,extra):
    require(policy in ("unit","central","rescue") and away in (0,60,120) and extra in (0,15,30),"setting")
    free={"A":away,"B":0}
    log=[]
    for r in cases:
        local=r["unit"]
        due=r["opened"]+r["budget"]
        require(r["minutes"]>0,"zero service")
        options={}
        for agent in free:
            start=max(free[agent],r["opened"])
            options[agent]=(start+r["minutes"]+extra*(agent!=local),int(agent!=local),agent,start)
        finish,changed,owner,start=(options[local] if policy=="unit" or
             (policy=="rescue" and options[local][0]<=due) else min(options.values()))
        free[owner]=finish
        log.append(dict(**r,assigned=owner,redirected=changed,start=start,due=due,response=finish,
                        elapsed=finish-r["opened"],late_min=max(0,finish-due)))
    return log

def complaints():
    cases=queue("PE-04","complaints","case")
    require(len(cases)==12,"case count")
    summary,trace=[],[]
    def misses(log):return {r["case"] for r in log if r["late_min"]>0}
    for away,extra,policy in product((0,60,120),(0,15,30),("unit","central","rescue")):
        if policy=="unit" and extra:continue
        setting=f"{policy} A starts {away} transfer {extra}"
        baseline=misses(desk(cases,"unit",away,0))
        log=desk(cases,policy,away,extra)
        late=misses(log)
        saved=baseline-late
        harmed=late-baseline
        for r in log:
            state="saved" if r["case"] in saved else "new miss" if r["case"] in harmed else "unchanged"
            trace.append(dict(setting=setting,change=state,**r))
        staff=sum(r["response"]-r["start"] for r in log)
        moves=sum(r["redirected"] for r in log)
        require(staff==sum(r["minutes"] for r in cases)+moves*extra,"labor")
        summary.append(dict(setting=setting,late_cases=len(late),late_A=sum(r["case"] in late and r["unit"]=="A" for r in log),
                       recovered=len(saved),new_misses=len(harmed),excess_min=sum(r["late_min"] for r in log),
                       longest_min=max(r["elapsed"] for r in log),redirected=moves,staff_min=staff))
    return summary,trace

def flags(backlog,volume,view,length,rule):
    require(view in ("count","rate") and rule in ("spike","persistent","either") and length in (2,3,4),"rule")
    streak=0
    for week in range(1,9):
        k="w"+str(week)
        n=volume[k]
        y=backlog[k]
        valid=n>0 and y is not None
        score=Fraction(y*100,n) if valid and view=="rate" else y if valid else None
        streak=streak+1 if valid and score>=12 else 0
        high=int(valid and score>=16)
        lasting=int(streak>=length)
        flag={"spike":high,"persistent":lasting,"either":max(high,lasting)}[rule]
        yield dict(week=week,backlog=y,volume=n,exception=int(not valid),
                   metric=str(score) if valid else "",run=streak,review=flag)

def dashboard():
    def indexed(name,extra=()):
        return {r["series"]:r for r in rows("HS-05",name,"series",{"series",*extra})}
    ys=indexed("backlogs")
    ns=indexed("volumes")
    oracle=indexed("context",("workload_event",))
    require(ys.keys()==ns.keys()==oracle.keys() and len(ys)==8,"series linkage")
    summary,trace=[],[]
    for view,rule,length in product(("count","rate"),("spike","persistent","either"),(3,2,4)):
        if rule=="spike" and length!=3:continue
        setting=f"{view} {rule}"+("" if rule=="spike" else f" {length} weeks")
        reviews=detected=outside=controls=episodes=delay=errors=0
        for site in ys:
            notices=list(flags(ys[site],ns[site],view,length,rule))
            a,b=oracle[site]["first_week"],oracle[site]["last_week"]
            require((a==b==0) or 1<=a<=b<=8,"oracle")
            episodes+=int(a>0)
            hits=[]
            for row in notices:
                within=a<=row["week"]<=b
                trace.append(dict(setting=setting,series=site,**row,in_window=int(within)))
                errors+=row["exception"]
                if row["review"]:
                    reviews+=1
                    if within:hits.append(row["week"])
                    else:outside+=1
            controls+=int(a==0 and any(r["review"] for r in notices))
            if hits:
                detected+=1
                delay+=hits[0]-a
        summary.append(dict(setting=setting,detected=detected,missed=episodes-detected,
                      reviews=reviews,outside=outside,controls_flagged=controls,
                      first_lag_sum_weeks=delay,exceptions=errors))
    return summary,trace

def build(folder):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        digest,file=line.split("  ",1)
        require(hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==digest,file)
    folder.mkdir(parents=True,exist_ok=False)
    for code,model in (("HQ-02",ownership),("PE-04",complaints),("HS-05",dashboard)):
        summary,detail=model()
        require(len(summary)==len(set(r["setting"] for r in summary)),"duplicate setting")
        for tag,data in (("",summary),("-trace",detail)):
            with (folder/(code+tag+".csv")).open("w",newline="") as f:
                writer=csv.DictWriter(f,list(data[0]),lineterminator="\n")
                writer.writeheader()
                writer.writerows(data)
        print(code,len(summary),"settings",len(detail),"detail rows")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    build(parser.parse_args().folder)
