"""Finite fictional roster experiment. All accounting uses integer minutes."""
import csv
import hashlib
import itertools
import sys
from collections import deque
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
HW = HERE.parents[2]/"projects"/"HW-02"
OPS = HERE.parents[1]/"extensions"/"ops"
DEPTS = ("West","East")
ROLES = ("RN","PCT")
BREAKS = (5,6,7,8)
WAVES = ("usual","late")
SERVICES = {"cycle":(10,15,20),"fixed":(15,)}
METRICS = ("arrivals","new_min","completed","deferred","paid_min","break_min",
           "worked_min","idle_min","pay_usd")


def verify():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        digest, name = line.split("  ",1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest() != digest:
            raise ValueError("Changed input "+name)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def save(folder, name, rows):
    with (folder/(name+".csv")).open("x",newline="") as f:
        w = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def demand(records):
    by_time = {}
    for row in records:
        k = row["department"],int(row["day"]),int(row["hour"])
        counts = {r:int(row[r]) for r in ROLES}
        if k in by_time or min(counts.values()) < 0:
            raise ValueError("Duplicate or negative count")
        by_time[k] = counts
    if set(by_time) != set(itertools.product(DEPTS,range(1,15),range(1,13))):
        raise ValueError("Incomplete sequence")
    return by_time


def increments(data, dept, day, role, wave):
    if wave not in WAVES:
        raise ValueError("Unknown wave")
    return [data[dept,day,h][role] + (2 if wave=="late" and h>=11 else 0)
            for h in range(1,13)]


def break_pairs(rn,pct):
    if any(s < 1 or s > 9 for s in rn+pct):
        raise ValueError("Block outside day")
    return [(a,b) for a,b in itertools.permutations(BREAKS,2)
            if any(i<=a<i+4 for i in rn) and any(i<=b<i+4 for i in pct)]


def templates():
    for rn in range(1,10):
        for x,y in itertools.combinations_with_replacement(range(1,10),2):
            for a,b in break_pairs((rn,),(x,y)):
                yield rn,x,y,a,b


def screen():
    records = []
    for r in read(HW/"rosters.csv"):
        rn,pct = [tuple(map(int,r[k].split())) for k in ("rn_blocks","pct_blocks")]
        pay = (12+4*len(rn))*40 + (12+4*len(pct))*20
        same = len(rn)==1 and len(pct)==2
        pairs = break_pairs(rn,pct)
        reason = "eligible" if same and pairs else ("role minutes" if not same else "uncovered break")
        records.append(dict(roster=r["roster"],rn_min=720+240*len(rn),pct_min=720+240*len(pct),
                            paid_usd=pay,matched_minutes=int(same),break_pairs=len(pairs),
                            feasible=len(pairs) if same else 0,reason=reason))
    return records


def one_day(arrivals,starts,pause,role,mode,queue):
    if len(arrivals)!=12 or min(arrivals)<0 or role not in ROLES:
        raise ValueError("Invalid demand or role")
    if (len(starts)!=(1 if role=="RN" else 2) or any(s<1 or s>9 for s in starts)
            or pause not in BREAKS or not any(s<=pause<s+4 for s in starts)):
        raise ValueError("Invalid relief")
    entering, carry = len(queue), sum(queue)
    service = itertools.cycle(SERVICES[mode])
    paid = worked = deferred = new_min = 0
    for h,n in enumerate(arrivals,1):
        for _ in range(n):
            added = next(service)
            queue.append(added)
            new_min += added
        staffing = 1 + sum(s<=h<s+4 for s in starts)
        paid += 60*staffing
        for step in range(12):
            workers = staffing - int(h==pause and step<6)
            visits = [queue.popleft()-5 for _ in range(min(workers,len(queue)))]
            worked += 5*len(visits)
            queue.extendleft(x for x in reversed(visits) if x)
        deferred += len(queue)
    remaining = sum(queue)
    if carry + new_min != worked+remaining or paid < worked + 30:
        raise ValueError("Minute imbalance")
    return dict(entering=entering,carry_min=carry,arrivals=sum(arrivals),new_min=new_min,
                completed=entering+sum(arrivals)-len(queue),deferred=deferred,
                closing=len(queue),closing_min=remaining,paid_min=paid,break_min=30,
                worked_min=worked,idle_min=paid-30-worked,pay_usd=(paid//60)*(40 if role=="RN" else 20))


def options(t,role):
    r,x,y,a,b = t
    return ((r,),a) if role=="RN" else ((x,y),b)


def series(data,dept,role,starts,pause,wave,mode):
    queue = deque()
    daily = []
    for day in sorted({key[1] for key in data}):
        counts = increments(data,dept,day,role,wave)
        record = one_day(counts,starts,pause,role,mode,queue)
        daily.append(dict(day=day,**record))
    group = {m:sum(d[m] for d in daily) for m in METRICS}
    group.update(closing=daily[-1]["closing"],closing_min=daily[-1]["closing_min"])
    if len(daily)!=7 or group["arrivals"]==0:
        raise ValueError("Invalid seven day group")
    return group,daily


def template(t):
    r,x,y,a,b = t
    return dict(template="-".join(map(str,t)),rn_start=r,pct_start_1=x,pct_start_2=y,
                rn_break=a,pct_break=b)


def burden(d):
    return Fraction(d["deferred"],d["arrivals"])


def pooled(groups):
    sums = {k:sum(g[k] for g in groups) for k in (*METRICS,"closing","closing_min")}
    highest = max(groups,key=burden)
    return sums,burden(sums),burden(highest),highest["department"]+" "+highest["role"]


def scores(first):
    if {key[1] for key in first} != set(range(1,8)):
        raise ValueError("Use only first block")
    cache = {}
    report = {}
    for t in templates():
        pair = []
        for wave in WAVES:
            groups = []
            for dept,role in itertools.product(DEPTS,ROLES):
                key = (dept,role,*options(t,role),wave,"cycle")
                if key not in cache:
                    result,_ = series(first,*key)
                    cache[key] = dict(department=dept,role=role,**result)
                groups.append(cache[key])
            pair.append(pooled(groups))
        report[t] = max(p[1] for p in pair), max(p[2] for p in pair),sum(p[0]["closing_min"] for p in pair)
    return report


def choose(report):
    def order(t):
        pooled_max,group_max,left = report[t]
        return group_max,pooled_max,left,t
    middle = [t for t in report if t[:3]==(5,3,7)]
    choices = dict(aggregate=min(report,key=lambda t:(*report[t],t)),group=min(report,key=order))
    if middle:
        choices["middle"] = min(middle,key=order)
    return choices


def describe(t,score):
    mean,group,remaining = score
    return dict(**template(t),pooled_exact=str(mean),worst_exact=str(group),
                pooled_ratio=f"{float(mean):.6f}",worst_ratio=f"{float(group):.6f}",
                terminal_min_sum=remaining)


def evaluate(parts,choices):
    daily,groups,totals,contrasts = [],[],[],[]
    for period,wave,mode in itertools.product(parts,WAVES,SERVICES):
        items = {}
        for rule,t in choices.items():
            label = dict(period=period,wave=wave,service=mode,rule=rule,template=template(t)["template"])
            sample = []
            for dept,role in itertools.product(DEPTS,ROLES):
                result,path = series(parts[period],dept,role,*options(t,role),wave,mode)
                base = dict(**label,department=dept,role=role)
                daily.extend(dict(**base,**row) for row in path)
                group = dict(**base,**result,ratio=f"{float(burden(result)):.6f}")
                groups.append(group)
                sample.append(group)
            stats,mean,worst,location = pooled(sample)
            items[rule] = (stats,mean,worst)
            totals.append(dict(**label,**stats,pooled_ratio=f"{float(mean):.6f}",
                               worst_ratio=f"{float(worst):.6f}",worst_group=location))
        for rule in items:
            if rule=="aggregate":
                continue
            s,p,q = items[rule]
            a,b,c = items["aggregate"]
            contrasts.append(dict(period=period,wave=wave,service=mode,rule=rule,comparator="aggregate",
                                  pooled_delta=f"{float(p-b):.6f}",worst_delta=f"{float(q-c):.6f}",
                                  **{k:s[k]-a[k] for k in ("deferred","closing","closing_min","paid_min","pay_usd")}))
    return dict(daily=daily,groups=groups,totals=totals,differences=contrasts)


def main(out):
    verify()
    data = demand(read(HW/"arrivals.csv"))
    first = {k:v for k,v in data.items() if k[1]<=7}
    report = scores(first)
    choices = choose(report)
    out.mkdir(exist_ok=False,parents=True)
    save(out,"screen",screen())
    save(out,"selection",[describe(t,v) for t,v in report.items()])
    save(out,"choices",[dict(rule=name,**describe(t,report[t])) for name,t in choices.items()])
    second = {k:v for k,v in data.items() if k[1]>=8}
    for name,records in evaluate(dict(first=first,second=second),choices).items():
        save(out,name,records)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"results")
