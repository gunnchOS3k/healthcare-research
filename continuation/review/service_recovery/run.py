"""Finite offline exercises on three fictional administrative calendars."""
from collections import Counter,defaultdict
from itertools import combinations,product
from pathlib import Path
import csv
import hashlib
import math
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1]/"transport"
FIELDS = "SLVA"
SHAPES = ("Burst","Spread")


def verify():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        digest,name = line.split("  ",1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Modified source "+name)


def read(path):
    with path.open(newline="") as stream:
        return list(csv.reader(stream))[1:]


def fixture(name,table):
    return read(SOURCE/name/"inputs"/(table+".csv"))


def control(name,observed):
    prior = read(SOURCE/"results"/(name+".csv"))
    if sorted(prior)!=sorted([list(map(str,r)) for r in observed]):
        raise ValueError("Original difference "+name)
    return dict(table=name,records=len(prior),differences=0)


def frame():
    groups = {code:set(map(int,ids.split())) for code,ids in fixture("HC-01","report")}
    if [len(g) for g in groups.values()]!=[4]*3 or set.union(*groups.values())!=set(range(12)):
        raise ValueError("Invalid frame")
    return groups


def loss(k,shape,offset):
    if not 0<=k<=6 or shape not in SHAPES or not 0<=offset<12:
        raise ValueError("Invalid loss")
    stride = 2 if shape=="Spread" else 1
    return {(offset+stride*j)%12 for j in range(k)}


def restore(groups,dropped,history,grace,rule):
    if history not in (4,8,12) or grace not in (8,12) or rule not in ("oldest","finish"):
        raise ValueError("Bad replay")
    available = set(range(12-history,12))
    gaps = {report:ids&dropped for report,ids in groups.items()}
    due = {report:max(ids)+grace for report,ids in groups.items()}
    initial = sum(not values for values in gaps.values())
    completed = {}
    attempts = []
    for tick in (12,13):
        if rule=="oldest":
            eligible = [(p,r) for r,need in gaps.items() if due[r]>=tick for p in need&available]
        else:
            feasible = [(len(need),due[r],r) for r,need in gaps.items() if need and need<=available
                        and tick+len(need)-1<=min(13,due[r])]
            eligible = []
            if feasible:
                _,_,chosen = min(feasible)
                eligible = [(min(gaps[chosen]),chosen)]
        if eligible:
            packet,report = min(eligible)
            gaps[report].remove(packet)
            if not gaps[report]:
                completed[report] = tick
            attempts.append((packet,report))
        else:
            attempts.append((-1,""))
    return dict(dropped="|".join(str(i) for i in sorted(dropped)),initial_complete=initial,
                tick12=attempts[0][0],tick13=attempts[1][0],on_time=initial+len(completed),
                recovered="|".join(sorted(completed)),used=sum(p!=-1 for p,r in attempts),
                unfinished_retries=sum(bool(r) and bool(gaps[r]) for p,r in attempts),
                delay_ticks=sum(t-max(groups[r]) for r,t in completed.items()))


def telemetry():
    groups = frame()
    pilot,curves,scores,records = [],[],[],[]
    for lost,minimum in product(range(7),(4,3,2)):
        n = lambda mask,k:sum(len(values-mask)>=k for values in groups.values())
        uniform = sum(n(set(mask),minimum) for mask in combinations(range(12),lost))/math.comb(12,lost)
        for shape in SHAPES:
            successes = []
            for start in range(12):
                positions = loss(lost,shape,start)
                successes.append(n(positions,minimum))
                pilot.append([f"{shape} lost {lost} start {start} need {minimum}",successes[-1],n(positions,4),lost,12-lost])
            curves.append([lost,minimum,shape,min(successes),max(successes),sum(successes)/12,uniform])
    for lost,shape,history,grace,rule in product(range(7),SHAPES,(4,8,12),(8,12),("oldest","finish")):
        key = dict(lost=lost,pattern=shape,retention=history,grace_ticks=grace,rule=rule)
        batch = [dict(start=s,**restore(groups,loss(lost,shape,s),history,grace,rule)) for s in range(12)]
        records.extend(dict(**key,**r) for r in batch)
        total = lambda k:sum(r[k] for r in batch)
        scores.append(dict(**key,alignments=12,initial_mean=total("initial_complete")/12,
                           complete_mean=total("on_time")/12,worst_complete=min(r["on_time"] for r in batch),
                           rescues=total("on_time")-total("initial_complete"),retries=total("used"),
                           unfinished_retries=total("unfinished_retries"),delay_ticks=total("delay_ticks")))
    return {"HC-01":scores,"frames":records},[control("HC-01",pilot),control("curves",curves)]


def baseline(start,arrivals,capacity,penalty):
    if min(start,arrivals,capacity-penalty,penalty)<0:
        raise ValueError("Negative capacity")
    levels = [start]
    for i in range(6):
        levels.append(max(0,levels[-1]+arrivals-capacity+penalty*int(i==0)))
    if 0 in levels:
        first = levels.index(0)
    elif capacity<=arrivals:
        first = -1
    else:
        first = 6+(levels[-1]+capacity-arrivals-1)//(capacity-arrivals)
    return first,levels


PROFILES = {"base":(0,)*6,"front":(10,10,10,0,0,0),"even":(5,)*6,"back":(0,0,0,10,10,10)}


def calendar(demand,arrivals,penalty,duration,profile,queue):
    if (profile not in PROFILES or queue not in ("oldest","current") or
            demand<=0 or not 0<duration<=60 or not 0<arrivals<15 or not 0<=penalty<=15):
        raise ValueError("Unsupported shift")
    waiting = [(minute,j) for minute in range(-duration,0) for j in range(1,demand+1)]
    completed,log = [],[]
    for block in range(1,101):
        start = 10*(block-1)
        extra = PROFILES[profile][block-1] if block<=6 else 0
        capacity = 15+extra-(penalty if block==1 else 0)
        incoming = [(start,j) for j in range(1,arrivals+1)]
        opening = len(waiting)
        waiting.extend(incoming)
        waiting.sort(key=lambda q:(int(queue=="current" and q[0]!=start),*q))
        work = waiting[:capacity]
        waiting = waiting[capacity:]
        for t,i in work:
            completed.append(dict(minute=t,sequence=i,origin="outage" if t<0 else "new" if t<60 else "later",
                                  completed=start+10,age_min=start+10-t))
        overdue = lambda target:sum(start+10-t>target for t,i in waiting)
        log.append(dict(block=block,minute=start+10,opening=opening,arrived=arrivals,extra=extra,
                        capacity=capacity,served=len(work),unused=capacity-len(work),closing=len(waiting),
                        still_outage=sum(t<0 for t,i in waiting),oldest_age=max((start+10-t for t,i in waiting),default=0),
                        waiting_over30=overdue(30),waiting_over60=overdue(60)))
        if not waiting and block>=6:
            break
    if waiting:
        raise ValueError("Drain did not finish")
    return log,completed


def backlog():
    pilot,timeline,scores,ledger,joblog = [],[],[],[],[]
    shifts = [(name,int(rate),int(new),int(cost)) for name,rate,new,cost in fixture("HC-02","shifts")]
    for (name,rate,new,cost),duration,cap,penalty in product(shifts,(10,30,60),(10,15,20),(0,1)):
        key = f"{name} outage {duration} rate {cap} penalty {penalty}"
        first,levels = baseline(rate*duration,new,cap,cost*penalty)
        pilot.append([key,levels[0],first,levels[-1],max(levels)])
        timeline.append([key,*levels])
    for (name,rate,new,cost),duration,profile,rule in product(shifts,(10,30,60),PROFILES,("oldest","current")):
        key = dict(shift=name,downtime_min=duration,relief=profile,priority=rule)
        paths,done = calendar(rate,new,cost,duration,profile,rule)
        ledger.extend(dict(**key,**event) for event in paths)
        joblog.extend(dict(**key,**event) for event in done)
        fixed = [r for r in done if r["minute"]<60]
        for target in (30,60):
            missed = [r for r in fixed if r["age_min"]>target]
            scores.append(dict(**key,target_min=target,restart=duration*rate,cohort=len(fixed),
                               extra=sum(PROFILES[profile]),first_zero_min=next(r["minute"] for r in paths if not r["closing"]),
                               closing60=paths[5]["closing"],positive_blocks60=sum(r["closing"]>0 for r in paths[:6]),
                               unused60=sum(r["unused"] for r in paths[:6]),late_outage=sum(r["minute"]<0 for r in missed),
                               late_new=sum(r["minute"]>=0 for r in missed),late_total=len(missed),
                               oldest_min=max(r["age_min"] for r in fixed),total_age_min=sum(r["age_min"] for r in fixed)))
    return {"HC-02":scores,"blocks":ledger,"corrections":joblog},[control("HC-02",pilot),control("timeline",timeline)]


def messages():
    data = [tuple(r) for r in fixture("HC-03","changes")]
    if (len({r[:3] for r in data})!=4 or len(data)!=4 or any(
            tuple(map(len,r))!=(1,2,1,1) or not "".join(r).isascii() or
            not r[1].isdigit() or not r[2].isdigit() or r[3] not in ("R","C") for r in data)):
        raise ValueError("Bad event list")
    return data


def project(row,fields):
    return "".join(v for c,v in zip(FIELDS,row) if c in fields)


def original(batch,fields):
    observed = defaultdict(set)
    exact = defaultdict(set)
    for row in batch:
        observed[project(row[:3],fields)].add(row[3] if "A" in fields else "")
        exact[row[:3]].add(row[3])
    credited = [k for k in exact if fields==FIELDS and len(observed["".join(k)])==1]
    return [len(credited),len(exact)-len(credited),len(batch)-len(set(batch)),
            sum(len(exact[k])>1 for k in credited),sum(len(project(r,fields)) for r in batch),len(exact)-len(observed)]


def worlds(keys,coverage):
    for dispositions in product(("R","C","RC","-"),repeat=len(keys)):
        if dispositions.count("-")>int(coverage=="optional"):
            continue
        raw = [(*k,v) for k,actions in zip(keys,dispositions) if actions!="-" for v in actions]
        if len(raw)>6 or len(raw)<3:
            continue
        yield raw,dispositions
        if len(raw)<6:
            for copied in raw:
                yield raw+[copied],dispositions


def fingerprint(batch,fields):
    return tuple(sorted(project(row,fields) for row in batch))


def explain(batch,keys,fields,coverage,pool):
    view = fingerprint(batch,fields)
    consistent = [state for rows,state in pool if len(rows)==len(batch) and fingerprint(rows,fields)==view]
    if not consistent:
        raise ValueError("No possible source")
    possible = [set(x) for x in zip(*consistent)]
    records = []
    for pos,(k,candidates) in enumerate(zip(keys,possible)):
        action = next(iter(candidates)) if len(candidates)==1 else "?"
        state = {"RC":"conflict","-":"absent","?":"uncertain","R":"resolved","C":"resolved"}[action]
        records.append(dict(site=k[0],slot=k[1],revision=k[2],possible="|".join(sorted(candidates)),decision=state,
                            inferred=action))
    return records,len(consistent),view


def bookings():
    data = messages()
    keys = [r[:3] for r in data]
    pilot,decisions,record = [],[],[]
    def copies(repeat,conflict):
        return data+data[:repeat]+[(*data[0][:3],"C")]*conflict
    for removed,repeat,conflict,reverse in product(("none","site","slot","revision","action"),(0,1),(0,1),(0,1)):
        key = f"Omit {removed} repeat {repeat} conflict {conflict} reverse {reverse}"
        batch = copies(repeat,conflict)
        omitted = dict(zip(("site","slot","revision","action"),FIELDS)).get(removed,"")
        pilot.append([key,*original(batch[::-1] if reverse else batch,FIELDS.replace(omitted,""))])
    for coverage in ("all","optional"):
        pool = list(worlds(keys,coverage))
        for repeat,conflict in product((0,1),(0,1)):
            batch = copies(repeat,conflict)
            rows = []
            for n in range(4,-1,-1):
                for chars in combinations(FIELDS,n):
                    fields = "".join(chars)
                    key = dict(catalog=coverage,duplicate=repeat,conflict=conflict,fields=fields or "empty")
                    outcomes,total,visible = explain(batch,keys,fields,coverage,pool)
                    # Scoring comes only after all possible alternatives have been collected.
                    wrong = 0
                    for k,result in zip(keys,outcomes):
                        truth = "".join(c for c in "RC" if (*k,c) in batch)
                        if result["inferred"] not in ("?",truth):
                            wrong+=1
                        record.append(dict(**key,**result,truth=truth))
                    tally = Counter(r["decision"] for r in outcomes)
                    rows.append(dict(**key,copies=len(batch),bytes=sum(map(len,visible)),explanations=total,
                                     reconciled=tally["resolved"],certain_conflicts=tally["conflict"],
                                     certain_absent=tally["absent"],ambiguous=tally["uncertain"],wrong=wrong,
                                     exact=int(not wrong and not tally["uncertain"])))
            cost = min(r["bytes"] for r in rows if r["exact"])
            decisions.extend(dict(**r,minimum=int(r["exact"] and r["bytes"]==cost)) for r in rows)
    return {"HC-03":decisions,"events":record},[control("HC-03",pilot)]


class Chart:
    def __init__(self,title,desc,h):
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {h}" width="1100" height="{h}" role="img">',
                      f'<title>{title}</title><desc>{desc}</desc>',
                      f'<rect width="1100" height="{h}" fill="#ffffff"/>','<g font-family="Arial,sans-serif" fill="#18354a">']
        self.label(30,40,title,24,"start")
        self.label(30,69,desc,16,"start")
    def label(self,x,y,txt,size=15,anchor="middle"):
        self.parts.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}">{txt}</text>')
    def path(self,points,color="#d6e2e6",width=1,dash="none"):
        xy=" ".join(f"{x:.2f},{y:.2f}" for x,y in points)
        self.parts.append(f'<polyline points="{xy}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
    def series(self,items):
        for points,color,dash in items:
            self.path(points,color,3,dash)
            for x,y in points:
                self.parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.4" fill="{color}"/>')
    def svg(self):
        return "\n".join(self.parts+["</g></svg>",""])


def curves(data):
    g = Chart("Which lost readings can still complete a report?",
              "Mean complete reports out of three across 12 starts. Retain all positions. Grace is 12 ticks. Two retry opportunities.",584)
    styles = (("initial_mean","oldest","#667987","3 5"),("complete_mean","oldest","#b74817","9 5"),
              ("complete_mean","finish","#036c61","none"))
    for j,name in enumerate(SHAPES):
        x = 78+534*j
        g.label(x+210,121,"Consecutive losses" if j==0 else "Every second reading lost",18)
        for n in range(4):
            g.path([(x,449-95*n),(x+420,449-95*n)])
            g.label(x-16,454-95*n,n)
        for n in range(7):
            g.label(x+70*n,478,n)
        subset = {(r["lost"],r["rule"]):r for r in data if r["pattern"]==name and r["retention"]==r["grace_ticks"]==12}
        g.series([([(x+70*n,449-95*subset[n,rule][metric]) for n in range(7)],color,dash)
                  for metric,rule,color,dash in styles])
    g.label(550,509,"Lost positions out of twelve",16)
    for j,(text,(_,_,color,dash)) in enumerate(zip(("No retry","Oldest first","Finish first"),styles)):
        x=222+250*j
        g.path([(x,545),(x+45,545)],color,3,dash)
        g.label(x+56,550,text,15,"start")
    return g.svg()


def dashboard(data):
    g = Chart("When does the backlog clear, and how old are the corrections?",
              "30 minutes offline. Oldest first. Each relief plan adds 30 places. Ages include time before restart. Target 30 minutes.",682)
    styles = (("front","Front","#026a5e","none"),("even","Even","#304892","10 4"),("back","Back","#af4117","3 4"))
    for i,name in enumerate(("midday","change")):
        x = 72+540*i
        g.label(x+210,121,"Midday" if not i else "Shift change",18)
        for v in (0,15,30,45,60):
            g.path([(x,399-4*v),(x+420,399-4*v)])
            g.label(x-15,404-4*v,v,14)
        for j in range(8):
            g.label(x+60*j,422,10*j,14)
        g.label(x+210,453,"Minutes since restoration")
        lines = []
        for j,(profile,title,color,dash) in enumerate(styles):
            row, = [r for r in data["HC-02"] if (r["shift"],r["downtime_min"],r["priority"],r["target_min"],r["relief"])
                    ==(name,30,"oldest",30,profile)]
            daily = {r["minute"]:r["closing"] for r in data["blocks"] if (r["shift"],r["downtime_min"],r["priority"],r["relief"])
                     ==(name,30,"oldest",profile)}
            lines.append(([(x,399-4*row["restart"])]+[(x+6*t,399-4*daily[t]) for t in sorted(daily)],color,dash))
            y = 521+37*j
            g.path([(x,y),(x+38,y)],color,3,dash)
            g.label(x+48,y+5,title,15,"start")
            g.label(x+170,y+5,row["first_zero_min"])
            g.label(x+305,y+5,f"{row['late_total']} / {row['cohort']}")
            g.label(x+414,y+5,row["oldest_min"])
        g.series(lines)
        for x1,heading in ((55,"Relief"),(170,"Clear min"),(305,"Late / total"),(414,"Max age")):
            g.label(x+x1,491,heading,14)
    g.label(550,645,"Vertical scale counts corrections pending at restart and each block end. Table times are minutes.",15)
    return g.svg()


def main(out):
    verify()
    tables,checks = {},[]
    for fn in (telemetry,backlog,bookings):
        data,c = fn()
        tables.update(data)
        checks.extend(c)
    tables["controls"] = checks
    out.mkdir(exist_ok=False,parents=True)
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",newline="") as f:
            writer = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows({k:round(v,8) if isinstance(v,float) else v for k,v in r.items()} for r in rows)
    (out/"completeness.svg").write_text(curves(tables["HC-01"]))
    (out/"recovery.svg").write_text(dashboard(tables))


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
