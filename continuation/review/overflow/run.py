"""Bounded second-bed service rules on frozen, fictional operating lists."""
import csv
import hashlib
import itertools
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OR = HERE.parents[2]/"projects"/"OR-01"
OPS = HERE.parents[1]/"extensions"/"ops"
ACCESS = ("one","once","once_reserved","reserved","two")
BUFFERS = range(0,26,5)
MATCH = (("once","one"),("once_reserved","once"),("reserved","two"),
         ("reserved","once_reserved"),("two","one"))


def verify():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        wanted, name = line.split("  ",1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest() != wanted:
            raise ValueError("Input changed "+name)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def save(out,name,rows):
    with (out/(name+".csv")).open("x",newline="") as f:
        writer = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def lists():
    generated = runpy.run_path(str(OR/"generate.py"))["lists"]
    days = {}
    for day,pos,p,q in generated(9300000,400):
        days.setdefault(day,[]).append((f"{day}.{pos}",p,q))
    if len(days)!=400 or sum(map(len,days.values()))!=1995:
        raise ValueError("Inventory mismatch")
    return days


def choose(finish,need,free,access,used):
    choices = []
    for index,released in enumerate(free):
        if index and used and access in ("once","once_reserved"):
            continue
        t = max(finish,released)
        if index and access in ("once_reserved","reserved") and t<360 and t+need>240:
            t = 360
        priority = index if access in ("once","once_reserved") else released
        choices.append((t,priority,index))
    t,_,i = min(choices)
    return t,i


def simulate(visits,access,buffer,clean):
    if access not in (*ACCESS,"three") or buffer<0 or clean<=0:
        raise ValueError("Unknown setting")
    if len({v for v,_,_ in visits})!=len(visits):
        raise ValueError("Repeated original")
    free = [0]*({"one":1,"three":3}.get(access,2))
    events = []
    ready = used = 0
    for i,(visit,p,q) in enumerate(visits):
        if min(p,q)<=0:
            raise ValueError("Nonpositive duration")
        planned = i*(80+buffer)
        start = max(ready,planned)
        state = "cutoff" if start>410 else "late" if start-planned>45 else "done"
        row = dict(visit=visit,position=i+1,planned=planned,ready_before=ready,candidate=start,
                   procedure=p,recovery=q,status=state,finish="",bed="",transfer="",release="",
                   blocked="",delay="",clean_min=0)
        if state=="done":
            end = start+p
            entry,j = choose(end,q,free,access,used)
            used += int(j==1)
            free[j] = entry+q
            ready = entry+clean
            row.update(finish=end,bed=j+1,transfer=entry,release=free[j],blocked=entry-end,
                       delay=start-planned,clean_min=clean)
        events.append(dict(**row,ready_after=ready))
    done = [e for e in events if e["status"]=="done"]
    summary = dict(scheduled=len(events),completed=len(done),
                   late=sum(e["status"]=="late" for e in events),
                   cutoff=sum(e["status"]=="cutoff" for e in events),
                   cancelled=len(events)-len(done),overtime=max(0,ready-480),
                   blocked=sum(e["blocked"] for e in done),delay=sum(e["delay"] for e in done),
                   procedure_min=sum(e["procedure"] for e in done),cleaning_min=clean*len(done),
                   recovery_min=sum(e["recovery"] for e in done),
                   recovery_after480=sum(e["release"]>480 for e in done),
                   recovery_tail_min=sum(max(0,e["release"]-max(480,e["transfer"])) for e in done),
                   second_uses=used,second_min=sum(e["recovery"] for e in done if e["bed"]==2))
    return summary,events


def pair(first,second,access,buffer,clean,carry=True):
    original = {v for v,p,q in first+second}
    if len(original)!=len(first)+len(second):
        raise ValueError("Overlapping days")
    a,x = simulate(first,access,buffer,clean)
    retry = [v for v,e in zip(first,x) if e["status"]!="done"]
    b,y = simulate((retry if carry else [])+second,access,buffer,clean)
    completed = {e["visit"] for e in x+y if e["status"]=="done"}
    skipped = [e["visit"] for e in x+y if e["status"]!="done"]
    repeated = len(skipped)-len(set(skipped))
    unresolved = len(original-completed)
    keys = ("late","cutoff","overtime","blocked","delay","procedure_min","cleaning_min",
            "recovery_min","recovery_after480","recovery_tail_min","second_uses","second_min")
    stats = dict(original_cases=len(original),attempts=len(x+y),completed=len(completed),
                 first_deferrals=len(retry),retried=len(retry) if carry else 0,
                 repeat_deferrals=repeated,second_new_deferrals=b["cancelled"]-repeated,
                 distinct_deferred=len(set(skipped)),deferrals=len(skipped),unresolved=unresolved,
                 **{k:a[k]+b[k] for k in keys})
    return stats,x,y


def aggregate(rows):
    return {k:sum(row[k] for row in rows) for k in rows[0]}


def historical(days):
    """Match all original daily fields, original first-day events and prior paired counts."""
    grouped = {}
    for row in read(OR/"cases.csv"):
        grouped.setdefault(int(row["day"]),[]).append((row["position"],int(row["procedure_min"]),
                                                      int(row["recovery_min"])))
    held = {}
    old = read(OR/"results/daily.csv")
    for row in old:
        day,beds,buffer = map(int,(row["day"],row["beds"],row["buffer"]))
        visits = grouped[day]
        if row["pairing"]=="rotated":
            visits = [(v,p,n[2]) for (v,p,q),n in zip(visits,visits[1:]+visits[:1])]
        result,trace = simulate(visits,("one","two","three")[beds-1],buffer,10)
        if any(str(val)!=row[k] for k,val in result.items() if k in row):
            raise ValueError("Original daily mismatch")
        if day==1:
            for e in trace:
                held[row["pairing"],beds,buffer,e["position"]] = e
    examples = read(OR/"results/trace.csv")
    for row in examples:
        e = held[row["pairing"],int(row["beds"]),int(row["buffer"]),int(row["position"])]
        if any(str(val)!=row[k] for k,val in e.items() if k in row):
            raise ValueError("Original event mismatch")
    prev = read(OPS/"results/OR-01.csv")
    for row in prev:
        beds,carry,buffer = map(int,row["setting"].split("-"))
        results = [pair(days[d],days[d+1],("one","two")[beds-1],buffer,10,bool(carry))[0]
                   for d in range(1,400,2)]
        total = aggregate(results)
        if (any(total[k]!=int(row[k]) for k in ("original_cases","unresolved","deferrals"))
                or total["overtime"]!=int(row["overtime_min"])
                or round((total["overtime"]+60*total["deferrals"])/total["original_cases"],6)
                != float(row["score_min"])):
            raise ValueError("Paired reference mismatch")
    return [dict(control=name,compared=n,mismatches=0) for name,n in
            (("historical daily",len(old)),("historical first-day events",len(examples)),
             ("extension counts and score",len(prev)))]


def experiment(days):
    totals,paired,changes,choices,trace = [],[],[],[],[]
    for clean in (10,20):
        for buffer in BUFFERS:
            variants = {}
            for access in ACCESS:
                label = dict(clean_min=clean,buffer=buffer,access=access)
                sample = []
                for d in range(1,400,2):
                    result,x,y = pair(days[d],days[d+1],access,buffer,clean)
                    sample.append(result)
                    paired.append(dict(**label,pair=(d+1)//2,**result))
                    if d==1:
                        for day,rows in ((d,x),(d+1,y)):
                            for e in rows:
                                trace.append(dict(clean_setting=clean,buffer=buffer,access=access,day=day,**e))
                variants[access] = sample
                total = aggregate(sample)
                loss = total["overtime"]+60*total["deferrals"]
                totals.append(dict(**label,**total,loss=loss,score_min=f"{loss/total['original_cases']:.6f}",
                                   unresolved_pct=f"{100*total['unresolved']/total['original_cases']:.6f}"))
            for access,ref in MATCH:
                gaps = [{k:b[k]-a[k] for k in b} for a,b in zip(variants[ref],variants[access])]
                changes.append(dict(clean_min=clean,buffer=buffer,access=access,comparator=ref,
                                    fewer=sum(g["unresolved"]<0 for g in gaps),
                                    same=sum(g["unresolved"]==0 for g in gaps),
                                    more=sum(g["unresolved"]>0 for g in gaps),**aggregate(gaps)))
        for access in ACCESS:
            group = [r for r in totals if r["access"]==access and r["clean_min"]==clean]
            for objective,criteria in (("unresolved",("unresolved","overtime","buffer")),
                                       ("surrogate",("loss","unresolved","buffer"))):
                winner = min(group,key=lambda r:tuple(r[k] for k in criteria))
                choices.append(dict(objective=objective,**winner))
    return dict(totals=totals,pairs=paired,differences=changes,choices=choices,trace=trace)


def illustration(days):
    # Added after inspecting the contrast. First pair with fewer unresolved under the reservation.
    result = []
    for d in range(1,400,2):
        outcomes = {s:pair(days[d],days[d+1],s,15,10) for s in ("once","once_reserved")}
        if outcomes["once_reserved"][0]["unresolved"] < outcomes["once"][0]["unresolved"]:
            for key,(_,first,second) in outcomes.items():
                for day,events in ((d,first),(d+1,second)):
                    for e in events:
                        result.append(dict(pair=(d+1)//2,access=key,day=day,**e))
            break
    return result


def main(out):
    verify()
    days = lists()
    proof = historical(days)
    tables = experiment(days)
    out.mkdir(parents=True,exist_ok=False)
    save(out,"controls",proof)
    save(out,"illustration",illustration(days))
    for name,rows in tables.items():
        save(out,name,rows)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"results")
