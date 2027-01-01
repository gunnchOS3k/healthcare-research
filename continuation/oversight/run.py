"""Synthetic oversight lab. Use a new directory for results."""
import argparse,csv,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def require(ok,msg):
    if not ok:raise ValueError(msg)
def table(project,file,*keys):
    with (ROOT/project/"inputs"/(file+".csv")).open(newline="") as f:
        rows=list(csv.DictReader(f))
    indexed={tuple(r[k] for k in keys):r for r in rows}
    require(len(rows)==len(indexed) and all(all(k) for k in indexed),"key inventory")
    return indexed

def defects(source,brief):
    n=int(source["scheduled"])
    late=int(source["late"])
    require(n>0 and 0<=late<=n,"denominator")
    expected="review" if late*5>=n else "monitor"
    fields=[k for k in ("scheduled","late") if int(brief[k])!=int(source[k])]
    require(source["scope"] in ("pilot","partial","complete"),"source category")
    if source["scope"]!=brief["scope"]:fields.append("scope")
    if expected!=brief["recommendation"]:fields.append("rule")
    return fields,expected

def inventory(project):
    source=table(project,"register","period","area")
    texts=table(project,"briefs","brief")
    require(len(source)==len(texts)==12 and set(source)=={(b["period"],b["area"]) for b in texts.values()},"record mapping")
    for (ident,),row in sorted(texts.items()):
        truth=source[row["period"],row["area"]]
        errors,expected=defects(truth,row)
        yield ident,row,truth,errors,expected

def error_audit():
    outputs=[]
    trace=[]
    for group in ("all","East","West"):
        for gate,check in (("numbers",{"scheduled","late"}),("plus scope",{"scheduled","late","scope"}),
                           ("full",{"scheduled","late","scope","rule"})):
            label=f"{group} {gate}"
            log=[]
            for k,r,t,errors,expected in inventory("AI-04"):
                if group!="all" and r["area"]!=group: continue
                log.append(dict(setting=label,brief=k,errors=" ".join(errors),expected=expected,
                        faulty=int(bool(errors)),number_errors=len(set(errors)&{"scheduled","late"}),
                        scope_errors=int("scope" in errors),decision_errors=int("rule" in errors),
                        caught=int(bool(check&set(errors))),missed=int(bool(errors) and not check&set(errors))))
            outputs.append(dict(setting=label,briefs=len(log),
                           **{m:sum(r[m] for r in log) for m in ("faulty","number_errors","scope_errors","decision_errors","caught","missed")}))
            trace.extend(log)
    return outputs,trace

def reviewers():
    cards=table("AI-05","cards","brief")
    outcomes=list(inventory("AI-05"))
    require(set(cards)=={(q[0],) for q in outcomes},"panel")
    summary,trace=[],[]
    policies=[("none","none",0)]+[(route,role,cap) for route in ("high","all")
                    for role in ("peer","specialist") for cap in (3,12)]
    for route,role,cap in policies:
        label="first only" if not cap else f"{route} {role} up to {cap}"
        log=[]
        used=0
        for k,_,t,errors,_ in outcomes:
            p=cards[k,]
            require(all(p[r] in ("hold","pass") for r in ("first","peer","specialist")),"invalid card")
            high=t["priority"]=="high"
            read=used<cap and (route=="all" or high)
            used+=int(read)
            second=p[role] if read else "unread"
            hold="hold" in (p["first"],second)
            log.append(dict(setting=label,brief=k,high=int(high),faulty=int(bool(errors)),
                first=p["first"],second=second,held=int(hold),escaped=int(bool(errors) and not hold),
                false_hold=int(hold and not errors),disagree=int(read and second!=p["first"])))
        summary.append(dict(setting=label,high_missed=sum(x["high"]*x["escaped"] for x in log),
                    all_missed=sum(x["escaped"] for x in log),false_holds=sum(x["false_hold"] for x in log),
                    second_reads=used,extra_minutes=4*used,high_defects=sum(x["high"]*x["faulty"] for x in log)))
        trace.extend(log)
    return summary,trace

def gaps(r,ref):
    source=bool(ref and r["snapshot"] and ref["snapshot"]==r["snapshot"])
    build=bool(ref and r["build"] and ref["build"]==r["build"]==ref["authorized"])
    owner=r["reviewer"] in ("Desk","Lead")
    resolved=r["disposition"]=="accept" or (r["disposition"]=="correct" and bool(r["reason"].strip()))
    return dict(source_gap=int(not source),build_gap=int(not build),owner_gap=int(not owner),action_gap=int(not resolved))

def governance():
    actions=table("HG-05","decisions","brief")
    summary,trace=[],[]
    for full in (True,False):
        ref=table("HG-05","history","period")
        if not full:del ref["M04",]
        for stage in range(1,5):
            label=("complete" if full else "M04 offline")+f" stage {stage}"
            log=[]
            for (k,),row in actions.items():
                problems=gaps(row,ref.get((row["period"],)))
                allowed=not any(list(problems.values())[:stage])
                log.append(dict(setting=label,brief=k,**problems,passes=int(allowed),
                           passes_with_gap=int(allowed and any(problems.values()))))
            trace.extend(log)
            summary.append(dict(setting=label,**{m:sum(x[m] for x in log) for m in ("passes","passes_with_gap",
                        "source_gap","build_gap","owner_gap","action_gap")}))
    return summary,trace

def build(out):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)
    require(list(inventory("AI-04"))==list(inventory("AI-05")),"fixture diverged")
    out.mkdir(parents=True,exist_ok=False)
    for project,fn in (("AI-04",error_audit),("AI-05",reviewers),("HG-05",governance)):
        main,trace=fn()
        require(len(set(r["setting"] for r in main))==len(main),"names")
        for tag,rows in (("",main),("-trace",trace)):
            with (out/(project+tag+".csv")).open("w",newline="") as f:
                w=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
        print(project,len(main),len(trace))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("folder",type=Path)
    build(p.parse_args().folder)
