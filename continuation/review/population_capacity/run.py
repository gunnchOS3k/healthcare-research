"""Fictional route, inventory and administrative desk exercises."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
import csv
import hashlib
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1]/"populations"
SITES = ("Central","North","West")


def verify():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        digest,path = line.split("  ",1)
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError("Changed source "+path)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def fixtures(project,item="schedule"):
    return [{k:(int(v) if k not in ("zone","shift") else v) for k,v in row.items()}
            for row in read(SOURCE/project/"inputs"/(item+".csv"))]


def compare(name,rows):
    old = read(SOURCE/"results"/(name+".csv"))
    if sorted(tuple(r.values()) for r in old)!=sorted(tuple(map(str,r)) for r in rows):
        raise ValueError("Pilot mismatch "+name)
    return dict(table=name,records=len(rows),differences=0)


def routes(rows,site,delay,limit):
    if len({r["zone"] for r in rows})!=len(rows):
        raise ValueError("Ambiguous zone")
    out = []
    for r in rows:
        if min(r["requests"],r[site])<1 or min(delay,limit,r["alternate"])<0:
            raise ValueError("Bad route")
        extra = delay if r["y"]==0 else 0
        alt = r["alternate"]+extra if r["alternate"] else 0
        out.append(dict(zone=r["zone"],x=r["x"],y=r["y"],requests=r["requests"],priority=int(not alt),
                        trip=r[site]+extra,alternate=alt,via_alternate=r["requests"] if 0<alt<=limit else 0))
    return out


def distribute(rows,limit,slots,rule):
    if slots<0 or rule not in ("nearest","floor"):
        raise ValueError("Invalid outreach")
    eligible = sorted([r for r in rows if not r["via_alternate"] and r["trip"]<=limit],
                      key=lambda r:(-r["priority"],r["trip"],r["zone"]))
    priority = [r for r in eligible if r["priority"]]
    assigned = Counter()
    if rule=="floor" and priority:
        candidates = {F(i,r["requests"]) for r in priority for i in range(r["requests"]+1)}
        minimum = max(f for f in candidates if sum(math.ceil(f*r["requests"]) for r in priority)<=slots)
        assigned.update({r["zone"]:math.ceil(minimum*r["requests"]) for r in priority})
    left = slots-sum(assigned.values())
    for r in eligible:
        extra = min(r["requests"]-assigned[r["zone"]],left)
        assigned[r["zone"]]+=extra
        left-=extra
    detail = []
    for r in rows:
        n = assigned[r["zone"]]
        unserved = r["requests"]-r["via_alternate"]-n
        detail.append(dict(**r,outreach=n,distance_gap=unserved if r["trip"]>limit else 0,
                           capacity_gap=unserved if r["trip"]<=limit else 0,
                           travel_min=r["alternate"]*r["via_alternate"]+n*r["trip"]))
    def fraction(items):
        return round(100*float(min(F(assigned[r["zone"]],r["requests"]) for r in items)),6) if items else ""
    total = lambda k:sum(r[k] for r in detail)
    all_priority = [r for r in detail if r["priority"]]
    metrics = dict(priority_requests=sum(r["requests"] for r in all_priority),reachable_priority=sum(r["requests"] for r in priority),
                   priority_served=sum(r["outreach"] for r in all_priority),
                   priority_zones=sum(r["outreach"]>0 for r in all_priority),
                   reachable_floor_pct=fraction(priority),all_floor_pct=fraction(all_priority),
                   priority_travel_min=sum(r["travel_min"] for r in all_priority),all_requests=total("requests"),
                   via_alternate=total("via_alternate"),via_session=total("outreach"),idle_slots=left,
                   distance_gap=total("distance_gap"),capacity_gap=total("capacity_gap"),travel_min=total("travel_min"))
    return metrics,detail


def outreach():
    source = fixtures("SP-01","routes")
    original,trace,ui,ledger = [],[],[],[]
    for site,delay,limit in product(SITES,(0,20),(30,45,60)):
        current = routes(source,site,delay,limit)
        if limit<=45:
            code = f"{site}-{delay}-{limit}"
            pilot = []
            for r,c in zip(current,routes(source,"Central",delay,limit)):
                fastest = lambda z:min(z["trip"],z["alternate"] or z["trip"])
                trip = fastest(r)
                pilot.append([code,r["zone"],r["x"],r["y"],r["requests"],r["priority"],trip,int(trip<=limit),trip-fastest(c)])
            trace.extend(pilot)
            original.append([code,max(v[6] for v in pilot if v[5]),sum(v[4] for v in pilot if v[5] and v[7]),
                             sum(v[4] for v in pilot if v[5]),round(sum(v[4]*v[6] for v in pilot)/sum(v[4] for v in pilot),5),
                             sum(v[4] for v in pilot if v[-1]>0)])
        for slots,rule in product((20,36,60,108),("nearest","floor")):
            key = dict(site=site,north_delay=delay,limit_min=limit,slots=slots,rule=rule)
            score,cells = distribute(current,limit,slots,rule)
            if rule=="nearest":
                reference = score
                original_assign = {r["zone"]:r["outreach"] for r in cells}
            moves = [r["outreach"]-original_assign[r["zone"]] for r in cells]
            ui.append(dict(**key,**score,added_min=score["travel_min"]-reference["travel_min"],
                           reassigned=sum(max(0,d) for d in moves)))
            ledger.extend(dict(**key,**r,change_assigned=d) for r,d in zip(cells,moves))
    return {"SP-01":ui,"zones":ledger},[compare("SP-01",original),compare("zones",trace)]


def inventory(data,roster,closed):
    if len(roster)!=120 or min(roster)<0 or max(roster)>16 or closed not in (0,6):
        raise ValueError("Bad capacity")
    due = Counter({k:2 for k in range(2,6)})
    census = 8
    log = []
    for day in range(1,125):
        staffed = roster[day-1] if day<=120 else roster[-1]
        physical = 16-int(51<=day<=60)*closed
        cap = min(staffed,physical)
        discharged = due.pop(day,0)
        prior = census-discharged
        free = max(0,cap-prior)
        requests = data.get(day,[])
        if any(n not in (2,3,4) for n in requests):
            raise ValueError("Invalid duration")
        for nights in requests[:free]:
            due[day+nights]+=1
        accepted = min(free,len(requests))
        census = prior+accepted
        log.append(dict(day=day,released=discharged,retained=prior,cap=cap,unavailable=16-cap,
                        above_limit=max(0,prior-cap),free=free,requests=len(requests),admitted=accepted,
                        unmet=len(requests)-accepted,closing=census,staffed=staffed,physical=physical,
                        blocked_extra=max(0,staffed-max(12,physical))))
    if census or due:
        raise ValueError("Unfinished drain")
    return log


def seasonal():
    data = defaultdict(list)
    for r in fixtures("SP-02"):
        group = data[r["day"]]
        if r["request"]!=len(group)+1:
            raise ValueError("Request order")
        group.append(r["nights"])
    if set(data)!=set(range(1,121)):
        raise ValueError("Incomplete calendar")
    summary,trace,ui,history = [],[],[],[]
    for staffed,closed in product((12,15),(0,6)):
        pilot = inventory(data,[staffed]*120,closed)
        key = f"{staffed}-{closed}"
        trace.extend([key,*list(r.values())[:11]] for r in pilot)
        summary.append([key,*(sum(r[k] for r in pilot[40:80]) for k in ("unavailable","above_limit","free","requests","admitted","unmet")),
                        sum(r["unmet"]>0 for r in pilot[40:80]),sum(r["unmet"] for r in pilot)])
    patterns = {"base":[0]*40,"spread1":[1,2]*20,"spread2":[2,1]*20}
    for day in range(41,62):
        patterns["start"+str(day)] = [3 if day<=d<day+20 else 0 for d in range(41,81)]
    for closed in (0,6):
        alternatives = []
        for label,extra in patterns.items():
            key = dict(closed=closed,plan=label)
            book = inventory(data,[12]*40+[12+x for x in extra]+[12]*40,closed)
            if label=="base":
                ref = book
            for row,baseline in zip(book,ref):
                delta = row["admitted"]-baseline["admitted"]
                # Each day both admit a prefix of the same request list.
                row.update(base_admitted=baseline["admitted"],regained=max(delta,0),displaced=max(-delta,0))
                history.append(dict(**key,**row))
            peak = book[40:80]
            total = lambda k:sum(r[k] for r in peak)
            alternatives.append(dict(**key,added_days=sum(extra),blocked_extra=total("blocked_extra"),
                        unavailable=total("unavailable"),above_peak=total("above_limit"),peak_free=total("free"),
                        peak_requests=total("requests"),peak_admitted=total("admitted"),peak_unplaced=total("unmet"),
                        peak_gap_days=sum(r["unmet"]>0 for r in peak),later_unplaced=sum(r["unmet"] for r in book[80:120]),
                        all_unplaced=sum(r["unmet"] for r in book[:120]),above_all=sum(r["above_limit"] for r in book[:120]),
                        regained=sum(r["regained"] for r in book),displaced=sum(r["displaced"] for r in book)))
        rank = lambda r:(r["all_unplaced"],r["peak_unplaced"],r["above_all"])
        best = min(map(rank,alternatives[1:]))
        ui.extend(dict(**r,preferred=int(r["plan"]!="base" and rank(r)==best)) for r in alternatives)
    changes = []
    for r in history:
        before,after = r["base_admitted"],r["admitted"]
        for i in range(min(before,after)+1,max(before,after)+1):
            changes.append(dict(closed=r["closed"],plan=r["plan"],day=r["day"],request=i,
                                nights=data[r["day"]][i-1],change="regained" if i>before else "displaced"))
    return {"SP-02":ui,"inventory":history,"changed_requests":changes},[compare("SP-02",summary),compare("census",trace)]


def place(free,need):
    if need<=0:
        raise ValueError("Invalid effort")
    if not free or max(free)<need:
        return 0
    worker = free.index(max(free))
    free[worker]-=need
    return worker+1


def shifts(tasks,early,late,extra,policy,charge):
    if min(early,late,extra,charge)<0 or policy not in ("none","early_first","late_first"):
        raise ValueError("Bad roster")
    free = {"early":[90]*early,"late":[90]*late}
    log = {}
    for shift in ("early","late"):
        for i,t in enumerate(tasks[shift],1):
            log[shift,i] = dict(origin=shift,task=i,required=t+extra,desk="gap",owner=0,handoff_min=0)
    def assign(row,desk,cost):
        owner = place(free[desk],row["required"]+cost)
        if owner:
            row.update(desk=desk,owner=owner,handoff_min=cost)
    for r in log.values():
        if r["origin"]=="early":
            assign(r,"early",0)
    for origin in (("late",) if policy=="none" else ("late","early") if policy=="late_first" else ("early","late")):
        for row in log.values():
            if row["origin"]==origin and not row["owner"]:
                assign(row,"late",charge if origin=="early" else 0)
    return list(log.values()),sum(sum(x) for x in free.values())


def support():
    tasks = defaultdict(lambda:defaultdict(list))
    away = {}
    for row in fixtures("SP-04"):
        d,s = row["day"],row["shift"]
        if (away.setdefault((d,s),row["absent"])!=row["absent"] or not 0<=row["absent"]<=2 or
            row["task"]!=len(tasks[d][s])+1 or row["minutes"]<=0):
            raise ValueError("Bad shift")
        tasks[d][s].append(row["minutes"])
    if set(away)!=set(product(range(1,85),("early","late"))):
        raise ValueError("Calendar mismatch")
    summary,detail,ui,log = [],[],[],[]
    rules = [("none",0),*product(("early_first","late_first"),(0,10,20))]
    for early,loss,doc in product((3,2),("listed","none","paired"),(0,15)):
        pilot = f"{early}-{loss}-{doc}"
        for policy,cost in rules:
            key = dict(early_staff=early,loss=loss,doc_min=doc,policy=policy,receive_min=cost)
            totals = Counter()
            for d,pair in tasks.items():
                affected = max(away[d,"early"],away[d,"late"])>0
                def available(size,shift):
                    absent = 0 if loss=="none" else max(away[d,shift],int(loss=="paired" and affected))
                    return max(0,size-absent)
                a,b = available(early,"early"),available(4-early,"late")
                original,_ = shifts(pair,a,b,doc,"none",0)
                work,left = shifts(pair,a,b,doc,policy,cost)
                totals["capacity"]+=90*(a+b)
                totals["free"]+=left
                totals["days"]+=int(any(not r["owner"] for r in work))
                for r,base in zip(work,original):
                    if r["owner"]:
                        totals["assigned"]+=r["required"]
                        totals["fees"]+=r["handoff_min"]
                    else:
                        totals[r["origin"]]+=1
                        totals["minutes"]+=r["required"]
                    tag = "same"
                    if not base["owner"] and r["owner"]:
                        tag = "rescued" if r["origin"]=="early" else "added_late"
                    elif base["owner"] and not r["owner"]:
                        tag = "displaced"
                    totals[tag]+=1
                    if policy=="none":
                        detail.append([pilot,d,r["origin"],r["task"],a if r["origin"]=="early" else b,r["required"],r["owner"]])
                    log.append(dict(**key,day=d,early_available=a,late_available=b,**r,base_owner=base["owner"],change=tag))
            misses = totals["early"]+totals["late"]
            if policy=="none":
                summary.append([pilot,totals["days"],round(totals["days"]/84,6),totals["early"],totals["late"],misses,totals["minutes"]])
            ui.append(dict(**key,gap_days=totals["days"],early_missed=totals["early"],late_missed=totals["late"],
                           missed_tasks=misses,missed_min=totals["minutes"],rescued_early=totals["rescued"],
                           displaced_late=totals["displaced"],added_late=totals["added_late"],capacity_min=totals["capacity"],
                           assigned_min=totals["assigned"],receiving_min=totals["fees"],unused_min=totals["free"]))
    return {"SP-04":ui,"tasks":log},[compare("SP-04",summary),compare("support",detail)]


class Figure:
    def __init__(self,title,subtitle,height):
        self.body = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1150 {height}" width="1150" height="{height}" role="img">',
                     f'<title>{title}</title><desc>{subtitle}</desc>',
                     f'<rect width="1150" height="{height}" fill="white"/>','<g font-family="Arial,sans-serif">']
        self.label(30,36,title,24,"start")
        self.label(30,64,subtitle,16,"start")

    def label(self,x,y,text,size=15,anchor="middle",color="#163950"):
        self.body.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" fill="{color}" font-size="{size}">{text}</text>')

    def line(self,x1,y1,x2,y2,color="#c0d0de",width=1,dash="none"):
        self.body.append(f'<path d="M{x1:.2f} {y1:.2f} L{x2:.2f} {y2:.2f}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def svg(self):
        return "\n".join([*self.body,"</g></svg>",""])


def mapping(data):
    g = Figure("How many priority zones receive one of the 36 slots?",
               "Illustrative grid. One-way travel limit 45 minutes. No added delay. Numbers show allocated slots / requests.",760)
    shades = {"Alternate":"#e9eef4","Too far":"#f7cec2","No slot":"#ffe7a8","Allocated":"#b2e4d8"}
    for i,site in enumerate(SITES):
        x = 31+i*372
        g.label(x+165,104,site,20)
        for j,rule in enumerate(("nearest","floor")):
            y = 158+j*265
            cells = [r for r in data if (r["site"],r["north_delay"],r["limit_min"],r["slots"],r["rule"])==(site,0,45,36,rule)]
            count = sum(bool(r["outreach"]) for r in cells if r["priority"])
            policy = "Shortest first" if rule=="nearest" else "Zone minimum"
            g.label(x+165,y-13,f"{policy}   ·   {count} of 6 priority zones",16)
            for r in cells:
                a,b = x+r["x"]*85,y+r["y"]*68
                tag = "Alternate" if r["via_alternate"] else "Too far" if r["distance_gap"] else "No slot" if not r["outreach"] else "Allocated"
                color = shades[tag]
                g.body.append(f'<rect x="{a}" y="{b}" width="81" height="64" rx="5" fill="{color}"/>')
                g.label(a+40,b+18,r["zone"],15)
                g.label(a+40,b+37,"Alternate" if tag=="Alternate" else f"{r['outreach']} / {r['requests']}",14)
                g.label(a+40,b+55,str(r["alternate"] if tag=="Alternate" else r["trip"])+" min",13)
    for j,(tag,color) in enumerate(shades.items()):
        x = 175+j*220
        g.body.append(f'<rect x="{x}" y="665" width="25" height="18" fill="{color}"/>')
        g.label(x+35,680,tag,15,"start")
    g.label(575,720,"Green means at least one assignment. Gray shows the separate alternative and its travel time.")
    return g.svg()


def chart(data):
    g = Figure("When should a 20-day increase in inventory begin?",
               "Each added roster supplies 60 staffed bed-days. Unplaced requests count once. Lower values mean fewer unplaced requests.",645)
    for i,(closed,caption) in enumerate(((0,"No physical closure"),(6,"Six physical places closed on days 51–60"))):
        x = 75+i*555
        rows = {r["plan"]:r for r in data if r["closed"]==closed}
        g.label(x+225,118,caption,18)
        g.label(x+225,145,f"Base unplaced    ·    peak {rows['base']['peak_unplaced']}    ·    full season {rows['base']['all_unplaced']}",14)
        y = lambda n:500-(n-45)*6
        for tick in range(50,101,10):
            g.line(x,y(tick),x+450,y(tick))
            g.label(x-14,y(tick)+5,tick,14,"end")
        for label in range(41,62,4):
            g.label(x+22.5*(label-41),524,label,14)
        for name,key,color in (("Peak","peak_unplaced","#057063"),("Full season","all_unplaced","#92421a")):
            for plan,dash in (("spread1","8 5"),("spread2","2 5")):
                level = y(rows[plan][key])
                g.line(x,level,x+450,level,color,1.6,dash)
            values = [rows[f"start{j}"][key] for j in range(41,62)]
            path = " ".join(f"{x+j*22.5:.2f},{y(v):.2f}" for j,v in enumerate(values))
            g.body.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2.6"/>')
            for j,v in enumerate(values):
                g.body.append(f'<circle cx="{x+j*22.5:.2f}" cy="{y(v)}" r="3.3" fill="{color}"><title>{name}, start day {j+41}, {v} requests unplaced</title></circle>')
    g.label(575,556,"Start day of 20 consecutive days with three additional staffed places",15)
    g.line(128,590,163,590,"#057063",3)
    g.label(173,595,"Peak days 41–80",15,"start")
    g.line(397,590,432,590,"#92421a",3)
    g.label(442,595,"Full season",15,"start")
    for j,(txt,dash) in enumerate((("+1 then +2","8 5"),("+2 then +1","2 5"))):
        a = 670+j*188
        g.line(a,590,a+35,590,"#163950",2,dash)
        g.label(a+46,595,txt,15,"start")
    g.label(575,625,"Horizontal references alternate added places throughout the peak. The vertical axis counts unplaced requests.",14)
    return g.svg()


def main(out):
    verify()
    tables,checks = {},[]
    for fn in (outreach,seasonal,support):
        data,comparison = fn()
        tables.update(data)
        checks.extend(comparison)
    tables["controls"] = checks
    out.mkdir(exist_ok=False,parents=True)
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",newline="") as stream:
            writer = csv.DictWriter(stream,list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    (out/"coverage.svg").write_text(mapping(tables["zones"]))
    (out/"season.svg").write_text(chart(tables["SP-02"]))


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
