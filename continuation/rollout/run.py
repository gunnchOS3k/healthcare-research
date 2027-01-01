"""Synthetic exercises. Use a fresh output directory."""
from pathlib import Path
import csv, hashlib, argparse
from itertools import product
from collections import deque
ROOT=Path(__file__).resolve().parent

def require(ok,reason):
    if not ok: raise ValueError(reason)
def get(project,file):
    with (ROOT/project/"inputs"/(file+".csv")).open() as f:
        return list(csv.DictReader(f))

def queue(week,team,minutes,outage):
    require(team in (1,2,3) and minutes in (5,6) and outage in (0,2,4),"setting")
    pending=deque()
    daily=[]
    completed=total=0
    for day in range(1,22):
        w=week[(day-1)%7]
        n=int(w["generated"])
        other=int(w["other_minutes_per_person"])
        require(0<=other<=240 and n>=0,"input")
        slots=0 if day<=outage else team*((240-other)//minutes)
        start=len(pending)
        pending.extend([day]*n)
        done=min(len(pending),slots)
        waits=[day-pending.popleft() for _ in range(done)]
        total+=n
        completed+=done
        require(total==completed+len(pending),"conservation")
        daily.append(dict(day=day,opening=start,added=n,capacity=slots,handled=done,closing=len(pending),
                     max_wait_completed_days=max(waits,default=-1),max_age_pending_days=day-pending[0] if pending else -1))
    return daily

def monitoring():
    week=get("DH-03","week")
    require([int(d["day"]) for d in week]==list(range(1,8)),"week")
    summary,trace=[],[]
    for team,minutes,outage in product((1,2,3),(5,6),(0,2,4)):
        label=f"{team} staff {minutes}min {outage}d offline"
        rows=queue(week,team,minutes,outage)
        cleared=next((r["day"]-outage for r in rows[outage:] if r["closing"]==0),-1) if outage else 0
        summary.append(dict(setting=label,recovery_days=cleared,handled=sum(r["handled"] for r in rows),
                    peak_close=max(r["closing"] for r in rows),pending=rows[-1]["closing"],
                    longest_wait_days=max(r["max_wait_completed_days"] for r in rows),
                    subsequent_positive_days=sum(r["closing"]>0 for r in rows[outage+cleared:]) if cleared>=0 else -1))
        trace.extend(dict(setting=label,**r) for r in rows)
    return summary,trace

def assess(f,limit):
    n=int(f["required"] or 0)
    ok=int(f["passed"] or 0)
    require(0<=ok<=n,"script count")
    known=bool(f["acceptance"] and f["script"] and n>0)
    complete=known and ok==n
    return dict(test_missing=int(not known),test_short=int(known and not complete),
                owner_missing=int(not f["owner"]),date_gap=int(not 1<=int(f["check_day"] or 0)<=limit))

def requirements():
    changes=get("DH-05","changes")
    summary,trace=[],[]
    for roles,checks,limit in product((0,1),(0,1),(30,14)):
        label=f"owners {roles} verification {checks} day {limit}"
        records={r["id"]:r for r in get("DH-05","features")}
        require(len(records)==6,"feature inventory")
        for row in changes:
            if {"ownership":roles,"verification":checks}[row["batch"]]:
                records[row["id"]].update({k:v for k,v in row.items() if k not in ("id","batch") and v})
        scripts=[r["script"] for r in records.values() if r["script"]]
        require(len(scripts)==len(set(scripts)),"reused script")
        details=[]
        for row in records.values():
            flags=assess(row,limit)
            details.append(dict(setting=label,**row,**flags,traceable=int(not any(flags.values()))))
        trace.extend(details)
        summary.append(dict(setting=label,**{k:sum(f[k] for f in details)
                       for k in ("traceable","test_missing","test_short","owner_missing","date_gap")}))
    return summary,trace

def evaluate(records,day,limit):
    seen=set()
    latest={}
    for r in records:
        d=int(r["review_day"])
        key=(r["gate"],d)
        require(key not in seen and d>=0,"ambiguous gate date")
        seen.add(key)
        if d<=day and (r["gate"] not in latest or int(latest[r["gate"]]["review_day"])<d):
            latest[r["gate"]]=r
    require(set(latest)=={f"G{i}" for i in range(1,7)},"incomplete gate inventory")
    trace=[]
    for k,r in sorted(latest.items()):
        age=day-int(r["review_day"])
        reason=[]
        if not r["record"]:reason.append("no record")
        if not r["steward"]:reason.append("no owner")
        if r["result"]!="verified": reason.append(r["result"] or "unrated")
        if age>limit:reason.append("stale")
        trace.append(dict(**r,age=age,gap=" / ".join(reason),passed=int(not reason)))
    return trace

def gates():
    summary,trace=[],[]
    for use,day,limit in product((0,1),(15,25,45,55),(30,60)):
        label=f"updates {use} day {day} valid {limit}d"
        records=get("RA-05","dossier")
        if use:records+=get("RA-05","additions")
        log=evaluate(records,day,limit)
        n=sum(r["passed"] for r in log)
        summary.append(dict(setting=label,open_gates=6-n,discussion_only=int(n==6),
                       stale=sum(r["age"]>limit for r in log),rights_gap=1-log[1]["passed"],
                       access_gap=1-log[4]["passed"]))
        trace.extend(dict(setting=label,**r) for r in log)
    return summary,trace

def chart(folder,trace):
    options=[(1,"#a04015","7 4"),(2,"#006862","none"),(3,"#574799","3 4")]
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 362" role="img">',
         '<title>Fictional unreviewed reports by day</title><rect width="720" height="362" fill="white"/>',
         '<g font-family="Arial,sans-serif" font-size="14" fill="#152e35">',
         '<text x="40" y="30" font-size="19" font-weight="bold">Reports waiting at close · two-day outage · six minutes each</text>']
    for v in (0,250,500,750):
        y=300-v*0.28
        svg.append(f'<path d="M70 {y}h600" stroke="#abbac0"/><text x="60" y="{y+5}" text-anchor="end">{v}</text>')
    for j,col,dashes in options:
        rows=[r for r in trace if r["setting"]==f"{j} staff 6min 2d offline"]
        require(len(rows)==21 and max(r["closing"] for r in rows)<=750,"chart")
        pts=" ".join(f'{40+30*r["day"]},{300-r["closing"]*0.28:.2f}' for r in rows)
        svg.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3" stroke-dasharray="{dashes}"/>')
        svg.append(f'<path d="M{190*j-105} 60h38" stroke="{col}" stroke-width="3" stroke-dasharray="{dashes}"/><text x="{190*j-57}" y="65">{j} staff</text>')
    for d in (1,3,7,14,21):svg.append(f'<text x="{40+30*d}" y="325" text-anchor="middle">{d}</text>')
    svg.append('<text x="370" y="350" text-anchor="middle">Day of replay</text></g></svg>')
    (folder/"queue.svg").write_text("\n".join(svg)+"\n")

def build(out):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)
    out.mkdir(parents=True,exist_ok=False)
    for label,fn in (("DH-03",monitoring),("DH-05",requirements),("RA-05",gates)):
        summary,detail=fn()
        require(len(set(r["setting"] for r in summary))==len(summary),"duplicate")
        for suffix,rows in (("",summary),("-trace",detail)):
            with (out/(label+suffix+".csv")).open("w",newline="") as f:
                w=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
        print(label,len(summary),len(detail))
        if label=="DH-03":chart(out,detail)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    build(p.parse_args().folder)
