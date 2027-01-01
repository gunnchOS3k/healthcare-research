"""HA-02 event scheduling and HA-05 bounded counts. Synthetic exercises only."""
import csv
import hashlib
import itertools
from collections import defaultdict,deque
from fractions import Fraction as F
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1]/"accessflow"
BURSTS = ("none",*range(8))
PROMOTE = ("never",120,240)
CLASSES = ("priority","routine")
TYPES = ("simple","complex")


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def verify():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        digest,name = line.split("  ",1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Changed source "+name)


def arrivals(row,burst):
    groups = [list(map(int,row[k].split())) for k in CLASSES]
    if any(len(g)!=8 or min(g)<0 or not sum(g) for g in groups) or burst not in BURSTS:
        raise ValueError("Invalid day")
    if burst!="none":
        groups[0][burst] += 2
    return groups


def dispatch(counts,start,length,promotion):
    if (start,length) not in [("none",0),*itertools.product(range(5),(60,75))] or promotion not in PROMOTE:
        raise ValueError("Invalid policy")
    pending = [deque(),deque()]
    end = 0 if start=="none" else (start+4)*60
    release = [0,end-240 if end else 0]
    events = []
    now = 0
    while now<480 or any(pending):
        if now<480 and now%60==0:
            for c in range(2):
                pending[c].extend([now]*counts[c][now//60])
        for desk,work in enumerate((60,length)):
            if now<release[desk] or not any(pending) or desk and (not length or now+work>end):
                continue
            jump = promotion!="never" and pending[1] and now-pending[1][0]>=promotion
            c = 0 if pending[0] and not jump else 1
            arrived = pending[c].popleft()
            release[desk] = now+work
            events.append(dict(sequence=len(events)+1,group=CLASSES[c],arrival=arrived,start=now,
                               desk=desk,finish=now+work,wait=now-arrived))
        future = [t for t in release if t>now]
        if now<480:
            future.append((now//60+1)*60)
        if not future:
            break
        now = min(future)
    if len(events)!=sum(map(sum,counts)):
        raise ValueError("Lost task")
    return events


def summarize(paths,duration):
    jobs = [e for path in paths for e in path]
    metrics = dict(tasks=len(jobs),wait_min=sum(e["wait"] for e in jobs))
    for prefix,kind in zip(("p","r"),CLASSES):
        delays = sorted(e["wait"] for e in jobs if e["group"]==kind)
        n = len(delays)
        metrics.update({prefix+"_n":n,prefix+"_mean_min":f"{sum(delays)/n:.6f}",
                        prefix+"_p95_min":delays[(95*n-1)//100],prefix+"_max_min":delays[-1],
                        prefix+"_over2":sum(t>120 for t in delays)})
    paid = len(paths)*240 if duration else 0
    busy = duration*sum(e["desk"] for e in jobs)
    metrics.update(unfinished_at_close=sum(e["finish"]>480 for e in jobs),
                   starts_after_cut=sum(e["start"]>=480 for e in jobs),
                   overtime_min=sum(max(0,max(e["finish"] for e in path)-480) for path in paths),
                   relief_paid_min=paid,relief_busy_min=busy,relief_idle_min=paid-busy,cost_usd=paid*40//60)
    return metrics


def choose(rows,routine=False):
    fields = ("p_p95_min","r_p95_min")
    if routine:
        fields = fields[::-1]
    by_start = defaultdict(list)
    for r in rows:
        by_start[r["start_hour"]].append(r)
    score = min((*[max(row[k] for row in items) for k in (*fields,"wait_min")],start)
                for start,items in by_start.items())
    return dict(order="routine" if routine else "priority",start_hour=score[3],
                worst_first_min=score[0],worst_second_min=score[1],worst_wait_min=score[2])


def service(days):
    if [int(r["day"]) for r in days]!=list(range(1,13)):
        raise ValueError("Expected twelve ordered days")
    ui,events,robust = [],[],[]
    for promotion in PROMOTE:
        for burst in BURSTS:
            base = None
            for start,length in [("none",0),*itertools.product(range(5),(60,75))]:
                keys = dict(burst_hour=burst,promote_min=promotion,relief_task_min=length,start_hour=start)
                label = "-".join(map(str,keys.values()))
                paths = [dispatch(arrivals(r,burst),start,length,promotion) for r in days]
                row = dict(**keys,**summarize(paths,length),case=label)
                if not length:
                    base = row
                row.update(saved_min=base["wait_min"]-row["wait_min"],priority_first=0,routine_first=0)
                ui.append(row)
                for day,path in enumerate(paths,1):
                    events.extend(dict(case=label,day=day,**e) for e in path)
            for duration in (60,75):
                group = [r for r in ui[-10:] if r["relief_task_min"]==duration]
                for routine in (False,True):
                    best = choose(group,routine)
                    group[best["start_hour"]][best["order"]+"_first"] = 1
        for duration,routine in itertools.product((60,75),(False,True)):
            sample = [r for r in ui if r["promote_min"]==promotion and r["relief_task_min"]==duration]
            robust.append(dict(promote_min=promotion,relief_task_min=duration,**choose(sample,routine)))
    return {"HA-02":ui,"events":events,"timings":robust}


def strata(rows):
    index = {}
    for r in rows:
        for name in TYPES:
            k = r["unit"],int(r["week"]),name
            n,t,u = [int(r[name+suffix]) for suffix in ("","_timely","_unknown")]
            if k in index or min(n,t,u)<0 or t+u>n or n==u:
                raise ValueError("Invalid task stratum")
            index[k] = n,t,u
    if set(index)!=set(itertools.product("ABC",range(1,5),TYPES)):
        raise ValueError("Incomplete table")
    return index


def pool(records,weeks):
    return {unit+"_"+t:tuple(map(sum,zip(*(records[unit,w,t] for w in weeks))))
            for unit,t in itertools.product("ABC",TYPES)}


def rate(table,unit,simple,mode):
    groups = []
    for task in TYPES:
        n,t,u = table[unit+"_"+task]
        groups.append((t+u*(mode=="Timely"),n-u*(mode=="Known")))
    if simple is None:
        return F(100*sum(t for t,n in groups),sum(n for t,n in groups))
    return sum(F(weight*t,n) for weight,(t,n) in zip((simple,100-simple),groups))


def allocation(table,weights,k,high):
    if k<0 or k>sum(table[group][2] for group in weights):
        raise ValueError("Infeasible count")
    amounts = {}
    for group in sorted(weights,key=weights.get,reverse=high):
        amount = min(k,table[group][2])
        amounts[group] = amount
        k -= amount
    gap = sum(weights[g]*(table[g][1]+amounts[g]) for g in weights)
    return gap,amounts


def possible_ties(table,weights):
    # Enumerate reachable count and gap states with exact fraction arithmetic.
    baseline = sum(weights[g]*table[g][1] for g in weights)
    reachable = {(0,baseline)}
    for g,coef in weights.items():
        if not coef:
            continue
        reachable = {(n+i,score+i*coef) for n,score in reachable for i in range(table[g][2]+1)}
    residual = sum(table[g][2] for g,w in weights.items() if not w)
    return {n+x for n,v in reachable if not v for x in range(residual+1)}


def comparisons(records):
    table = pool(records,range(1,5))
    decisions,witness = [],[]
    for scope,share in itertools.product(("AB","ABC"),(10,50,90)):
        weights = {key:F({"A":1,"B":-1,"C":0}[key[0]]*(share if key.endswith("simple") else 100-share),n)
                   for key,(n,t,u) in table.items() if key[0] in scope}
        possible = possible_ties(table,weights)
        unknown = sum(table[key][2] for key in weights)
        for k in range(unknown+1):
            keys = dict(scope=scope,simple_pct=share,recovered_timely=k)
            lower,upper = [allocation(table,weights,k,high) for high in (False,True)]
            low,high = lower[0],upper[0]
            decisions.append(dict(**keys,unknown=unknown,min_gap_pp=f"{float(low):.6f}",
                    max_gap_pp=f"{float(high):.6f}",strict_lead="A" if low>0 else "B" if high<0 else "open",
                    A_can_lead=int(high>0),B_can_lead=int(low<0),tie_possible=int(k in possible)))
            for bound,(value,w) in (("minimum",lower),("maximum",upper)):
                witness.append(dict(**keys,bound=bound,gap_fraction=str(value),**{g:w.get(g,"") for g in table}))
    return {"HA-05":decisions,"allocations":witness}


def controls(service_tables,data):
    old = SOURCE/"results"
    anchors = {r["case"]:r for r in service_tables["HA-02"]}
    cases = defaultdict(list)
    for row in service_tables["events"]:
        cases[row["case"],row["day"]].append(row)
    old_days = read(old/"days.csv")
    old_events = read(old/"events.csv")
    mapping = {}
    pilot = read(old/"HA-02.csv")
    for row in pilot:
        burst = "none" if row["setting"].startswith("Extra 0") else "4"
        start = row["setting"].split(", ")[-1]
        tag = "0-none" if start=="base" else "60-"+start[-1]
        k = f"{burst}-never-{tag}"
        mapping[row["setting"]] = k
        r = anchors[k]
        delays = []
        for day in range(1,13):
            jobs = cases[k,day]
            waits = sum(e["wait"] for e in jobs)
            base = sum(e["wait"] for e in cases[f"{burst}-never-0-none",day])
            delays.append((base-waits)/(60*len(jobs)))
        metrics = dict(wait_hours=r["wait_min"]/60,day_mean_saved_h=sum(delays)/12,
                       day_min_saved_h=min(delays),day_max_saved_h=max(delays),cost_usd=r["cost_usd"],
                       used_hours=r["relief_busy_min"]/60,
                       saved_per_paid_h=r["saved_min"]/r["relief_paid_min"] if r["relief_paid_min"] else 0,
                       priority_first=r["priority_first"],routine_first=r["routine_first"])
        for c in ("r","p"):
            metrics[c+"_over2"] = r[c+"_over2"]
            for stat in ("mean","p95","max"):
                metrics[c+"_"+stat+"_h"] = float(r[c+"_"+stat+"_min"])/60
        if any(abs(float(row[name])-value)>0.00000051 for name,value in metrics.items()):
            raise ValueError("Queue pilot mismatch")
    for d in old_days:
        k = mapping[d["setting"]]
        jobs = cases[k,int(d["day"])]
        base = cases[k.split("-")[0]+"-never-0-none",int(d["day"])]
        wait = sum(j["wait"] for j in jobs)
        reduction = (sum(j["wait"] for j in base)-wait)/(60*len(jobs))
        if (len(jobs)!=int(d["requests"]) or wait!=60*int(d["wait_hours"])
                or abs(reduction-float(d["mean_saved_h"]))>0.00000051):
            raise ValueError("Queue day mismatch")
    for e in old_events:
        j = cases[mapping[e["setting"]],int(e["day"])][int(e["sequence"])-1]
        if (j["group"],j["arrival"],j["start"],j["desk"],j["wait"])!=(
            CLASSES[int(e["class"])],60*int(e["arrival"]),60*int(e["start"]),int(e["desk"]),60*int(e["wait_h"])):
            raise ValueError("Queue event mismatch")
    previous = read(old/"HA-05.csv")
    for row in previous:
        period,mode,label = row["setting"].split(", ")
        weeks = [w for w in range(1,5) if (period!="Week 1" or w==1) and period!=f"Omit {w}"]
        table = pool(data,weeks)
        weight = None if label=="Raw" else int(label.split("%")[0])
        scores = {k:rate(table,k,weight,mode) for k in "ABC"}
        order = "".join(sorted("ABC",key=lambda k:-scores[k]))
        raw = "".join(sorted("ABC",key=lambda k:-rate(table,k,None,mode)))
        values = [*scores.values(),scores["A"]-scores["B"],
                  rate(table,"A",weight,"Late")-rate(table,"B",weight,"Timely"),
                  rate(table,"A",weight,"Timely")-rate(table,"B",weight,"Late"),
                  *(order.index(k)+1 for k in "ABC"),int(order!=raw),
                  int((order.index("A")<order.index("B"))!=(raw.index("A")<raw.index("B")))]
        if any(round(float(v),6)!=float(x) for v,x in zip(values,list(row.values())[1:])):
            raise ValueError("Scorecard mismatch")
    return [dict(table=k,records=len(v),differences=0) for k,v in
            (("HA-02",pilot),("days",old_days),("events",old_events),("HA-05",previous))]


def main(out):
    verify()
    desk = service(read(SOURCE/"HA-02/inputs/days.csv"))
    units = strata(read(SOURCE/"HA-05/inputs/units.csv"))
    tables = {**desk,**comparisons(units),"controls":controls(desk,units)}
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",newline="") as f:
            w = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"results")
