"""Private fictional office calendars. Standard library only."""
from collections import Counter, defaultdict
from itertools import product
import csv
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1]/"researchoffice"
DOCS = ("protocol_day","rights_day","route_day")


def csv_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def read(project,table):
    rows = csv_rows(SOURCE/project/"inputs"/(table+".csv"))
    return [{k:v if k=="packet" else int(v) for k,v in r.items()} for r in rows]


def verify():
    for entry in (ROOT/"inputs.sha256").read_text().splitlines():
        digest,path = entry.split("  ",1)
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError("Changed input "+path)


def check(table,rows):
    reference = csv_rows(SOURCE/"results"/(table+".csv"))
    if sorted(tuple(r.values()) for r in reference)!=sorted(tuple(map(str,r)) for r in rows):
        raise ValueError("Pilot mismatch "+table)
    return dict(table=table,records=len(rows),differences=0)


def intake():
    jobs = read("RA-01","startups")
    records = read("RA-04","documents")
    workload = read("RA-03","quarter")
    index = {(r["packet"],r["version"]):r for r in records}
    if len(index)!=len(records) or len({r["packet"] for r in jobs})!=12:
        raise ValueError("Duplicate ID or changed count")
    for j in jobs:
        v1 = index[j["packet"],1]
        if v1["active_day"]!=1 or any(j[k]!=v1[k] for k in DOCS):
            raise ValueError("Inconsistent version one")
    if [r["week"] for r in workload]!=list(range(1,14)):
        raise ValueError("Changed weeks")
    return jobs,index,workload


def dates(row,lag):
    return tuple(row[k]+lag if k=="rights_day" and row[k] else row[k] for k in DOCS)


def timeline(index,lag):
    if lag<0:
        raise ValueError("Negative delay")
    log = {}
    for day in range(1,31):
        records = defaultdict(list)
        for (p,v),r in sorted(index.items()):
            if r["active_day"]<=day:
                records[p].append((v,dates(r,lag)))
        state = {}
        for p,values in records.items():
            v,active = values[-1]
            flags = [int(x==0 or x>day) for x in active]
            stale = all(any(0<d[i]<=day for _,d in values) for i in range(3))
            state[p] = dict(version=v,protocol_gap=flags[0],rights_gap=flags[1],route_gap=flags[2],
                            first_hold=1+flags.index(1) if any(flags) else 0,
                            false_route=int(stale and any(flags)))
        log[day] = state
    return log


def launch(jobs,index,versions,lag,order,closure,plan,earlier="base",end=30):
    if (plan not in ("one","two","day3","day7","day12") or order not in ("target","ready")
            or versions not in ("v1","active") or earlier not in ("base","docs","funds")):
        raise ValueError("Invalid coordinator setting")
    opens = [d for d in range(1,end+1) if not (closure and d==9)]
    seats = {1:opens}
    if plan=="two":
        seats[2] = opens
    elif plan.startswith("day"):
        seats[2] = [d for d in opens if d>=int(plan[3:])][:8]
    start = defaultdict(list)
    history = {}
    for j in jobs:
        p = j["packet"]
        for v in (1,2):
            if (v==2 and versions=="v1") or (p,v) not in index:
                continue
            r = index[p,v]
            date = dates(r,lag)
            paper = max(1,max(date)-3*(earlier=="docs")) if min(date)>0 else 0
            funds = max(1,j["worksheet_day"]-3*(earlier=="funds"))
            ready = max(r["active_day"],paper,funds) if paper and j["worksheet_day"] else 0
            rec = dict(packet=p,version=v,active_day=r["active_day"],document_day=paper,worksheet_day=funds,
                       ready=ready,deadline=j["deadline"],required=j["setup_days"],coordinator=0,start=0,
                       finish=0,worked=0,queue=0,pause=0,retired_day=0,deadline_state="")
            start[rec["active_day"]].append(rec)
            history[p,v] = rec
    active,working,shifts = {},{},[]
    for day in range(1,end+1):
        for rec in start[day]:
            p = rec["packet"]
            if p in active:
                old = active[p]
                old["retired_day"] = day
                if old["start"] and not old["finish"]:
                    del working[old["coordinator"]]
            active[p] = rec
        for seat,days in seats.items():
            if day not in days:
                continue
            if seat not in working:
                left = sum(t>=day for t in days)
                pending = [r for r in active.values() if not r["start"] and 0<r["ready"]<=day
                           and (seat==1 or plan=="two" or r["required"]<=left)]
                priority = "deadline" if order=="target" else "ready"
                if pending:
                    job = min(pending,key=lambda r:(r[priority],r["packet"]))
                    job.update(start=day,coordinator=seat)
                    working[seat] = job
            job = working.get(seat)
            shifts.append(dict(day=day,seat=seat,packet=job["packet"] if job else "",
                               version=job["version"] if job else 0,hours=6 if job else 0))
            if job:
                job["worked"]+=1
                if job["worked"]==job["required"]:
                    job["finish"] = day
                    del working[seat]
        for r in active.values():
            if 0<r["ready"]<=day and not r["start"]:
                r["queue"]+=1
            if day not in opens and r["start"] and not r["finish"]:
                r["pause"]+=1
            if day==r["deadline"]:
                last = opens[:opens.index(day)+1] if day in opens else [d for d in opens if d<=day]
                cutoff = last[-r["required"]] if len(last)>=r["required"] else 0
                if r["finish"]:
                    label = "timely"
                elif cutoff<r["active_day"]:
                    label = "activation"
                elif not 0<r["document_day"]<=cutoff:
                    label = "documents"
                elif not 0<r["worksheet_day"]<=cutoff:
                    label = "worksheet"
                else:
                    label = "competition"
                r["deadline_state"] = label
    detail = list(history.values())
    reasons = Counter(r["deadline_state"] for r in detail)
    current = list(active.values())
    done = sum(bool(r["finish"]) for r in current)
    held = sum(not 0<r["ready"]<=end for r in current)
    hours = sum(r["hours"] for r in shifts)
    summary = dict(on_time=reasons["timely"],activation_miss=reasons["activation"],
                   document_miss=reasons["documents"],worksheet_miss=reasons["worksheet"],
                   seat_miss=reasons["competition"],complete_now=done,held_now=held,
                   unfinished_now=len(current)-done-held,queue_days=sum(r["queue"] for r in detail),
                   closure_days=sum(r["pause"] for r in detail),capacity_h=6*len(shifts),work_h=hours,
                   retired_h=6*sum(r["worked"] for r in detail if r["retired_day"]),idle_h=6*len(shifts)-hours)
    return summary,detail,shifts


def startup_tables(jobs,index):
    scores,trace = [],[]
    for seats,order,closure in product((1,2),("target","ready"),(0,1)):
        for earlier in ("base","docs","funds"):
            key = f"{seats}-{order}-{closure}-{earlier}"
            s,records,_ = launch(jobs,index,"v1",0,order,closure,("one","two")[seats-1],earlier,end=60)
            docs = funds = 0
            for r in records:
                if not r["ready"]:
                    trace.append([key,r["packet"],"hold",*([""]*12)])
                    continue
                a,b = r["document_day"],r["worksheet_day"]
                docs += max(0,a-b)
                funds += max(0,b-a)
                trace.append([key,r["packet"],"on_time" if r["finish"]<=r["deadline"] else "late",
                              r["deadline"],r["ready"],r["coordinator"],r["start"],r["finish"],min(a,b)-1,
                              max(0,a-b),max(0,b-a),r["queue"],r["pause"],r["required"],6*r["worked"]])
            if earlier=="base":
                ref = s["on_time"]
            scores.append([key,s["on_time"],s["complete_now"]-s["on_time"],s["held_now"],s["on_time"]-ref,
                           docs,funds,s["queue_days"],s["closure_days"],s["work_h"],max(r["finish"] for r in records)])
    controls = [check("RA-01",scores),check("launch",trace)]
    rows,versions,shifts = [],[],[]
    for values in product(("v1","active"),(0,5),("target","ready"),(0,1),("one","day3","day7","day12","two")):
        keys = dict(zip(("versions","rights_delay","order","close_day9","plan"),values))
        summary,detail,staff = launch(jobs,index,*values)
        rows.append(dict(**keys,**summary))
        versions.extend(dict(**keys,**r) for r in detail)
        shifts.extend(dict(**keys,**r) for r in staff)
    return {"RA-01":rows,"setups":versions,"shifts":shifts},controls


def handoff(calendar,scan,travel,slots,cleanup):
    if min(scan,slots)<=0 or travel<0 or cleanup not in ("arrival","daily"):
        raise ValueError("Invalid desk")
    entries = {}
    waiting = set()
    elapsed = 0
    for day,current in calendar.items():
        for p,r in current.items():
            key = p,r["version"]
            if key not in entries:
                entries[key] = dict(packet=p,version=r["version"],active_day=day,complete=0,queued=0,
                                    due=0,resolved=0,action="none",retired=0,waiting_days=0)
                old = entries.get((p,r["version"]-1))
                if old:
                    old["retired"] = day
            if not r["first_hold"] and not entries[key]["complete"]:
                entries[key]["complete"] = day
        if cleanup=="daily":
            for key in list(waiting):
                if entries[key]["retired"]:
                    entries[key].update(action="removed",resolved=day)
                    waiting.remove(key)
        if day%scan==0:
            for p,r in current.items():
                key = p,r["version"]
                item = entries[key]
                if item["complete"] and not item["queued"]:
                    item.update(queued=day,due=day+travel,action="pending")
                    waiting.add(key)
        eligible = sorted((entries[k]["due"],k) for k in waiting if entries[k]["due"]<=day)
        for _,key in eligible[:slots]:
            item = entries[key]
            if item["retired"]:
                item.update(action="blocked",resolved=day)
            else:
                item.update(action="sent",resolved=day)
            waiting.remove(key)
        for p,r in current.items():
            item = entries[p,r["version"]]
            if item["complete"] and item["action"]!="sent":
                item["waiting_days"] += 1
                elapsed += 1
    counts = Counter()
    for r in entries.values():
        if r["retired"]:
            state = "retired"
        elif not r["complete"]:
            state = "held"
        elif not r["queued"]:
            state = "unscanned"
        elif r["action"]=="sent":
            state = "sent"
        elif r["due"]>day:
            state = "transit"
        else:
            state = "queued"
        counts[state]+=1
        r["end_state"] = state
    actions = Counter(r["action"] for r in entries.values())
    stale = sum(bool(r["retired"]) and r["action"]=="pending" for r in entries.values())
    return dict(current_sent=counts["sent"],held=counts["held"],await_scan=counts["unscanned"],
                in_transit=counts["transit"],await_slot=counts["queued"],wait_packet_days=elapsed,
                used_slots=actions["sent"]+actions["blocked"],stale_blocked=actions["blocked"],
                early_removed=actions["removed"],retired_sent=actions["sent"]-counts["sent"],old_pending=stale),list(entries.values())


def document_tables(index):
    scores,trace,tracker,rows,events = [],[],[],[],[]
    for lag in (0,5):
        calendar = timeline(index,lag)
        for day,current in calendar.items():
            tracker.extend(dict(rights_delay=lag,day=day,packet=p,**r) for p,r in current.items())
            if day not in (5,10,15,20,30):
                continue
            key = f"{day}-{lag}"
            trace.extend([key,p,*r.values()] for p,r in current.items())
            holds = Counter(r["first_hold"] for r in current.values())
            scores.append([key,*(holds[i] for i in range(4)),
                           sum(r["protocol_gap"]+r["rights_gap"]+r["route_gap"] for r in current.values()),
                           sum(r["false_route"] for r in current.values())])
        for values in product((1,5,10),(0,3,7),(1,2,12),("arrival","daily")):
            keys = dict(rights_delay=lag,scan_days=values[0],travel_days=values[1],daily_slots=values[2],cleanup=values[3])
            score,detail = handoff(calendar,*values)
            rows.append(dict(**keys,**score))
            events.extend(dict(**keys,**r) for r in detail)
    return {"RA-04":rows,"tracker":tracker,"handoffs":events},[check("RA-04",scores),check("documents",trace)]


def allocation(r,teach,h,absent):
    if min(h,teach,r["requested_blocks"])<0:
        raise ValueError("Negative allocation")
    paid = r["paid_h"]+h-8*int(absent and r["week"] in (4,8,12))
    service = min(paid,r["coverage_h"])
    teaching = min(teach,paid-service)
    free = paid-service-teaching
    return paid,service,r["coverage_h"]-service,teaching,teach-teaching,free


def optimize(weeks,teach,absent,budget=260,weekly_limit=28):
    if budget%4 or weekly_limit%4 or min(budget,weekly_limit)<0:
        raise ValueError("Relief must be in whole blocks")
    # For each (hours paid, remaining blocks) retain the lexicographically best prefix.
    states = {(0,0):(0,0,0,0,())}
    for r in weeks:
        choices = []
        for h in range(0,weekly_limit+1,4):
            _,_,gap,_,miss,free = allocation(r,teach,h,absent)
            choices.append((h,gap,miss,r["requested_blocks"]-free//4))
        updated = {}
        for (paid,remaining),(sg,tg,delay,squares,path) in states.items():
            for h,gap,miss,delta in choices:
                if paid+h>budget:
                    break
                left = max(0,remaining+delta)
                key = paid+h,left
                score = sg+gap,tg+miss,delay+left,squares+h*h,path+(h,)
                if key not in updated or score<updated[key]:
                    updated[key] = score
        states = updated
    final = {}
    for (paid,left),(sg,tg,delay,squares,path) in states.items():
        score = sg,tg,left,delay,squares,path
        if paid not in final or score<final[paid]:
            final[paid] = score
    return final


def roster(weeks,teach,relief,absent):
    if len(weeks)!=len(relief):
        raise ValueError("Relief schedule length mismatch")
    queue,ledger = [],[]
    for r,h in zip(weeks,relief):
        paid,service,gap,teaching,miss,free = allocation(r,teach,h,absent)
        week = r["week"]
        queue.extend([week]*r["requested_blocks"])
        assigned = min(free//4,len(queue))
        queue = queue[assigned:]
        ledger.append(dict(week=week,paid_h=paid,coverage_h=service,service_gap_h=gap,teach_h=teaching,
                           teach_gap_h=miss,available_h=free,research_h=assigned*4,fragment_h=free%4,
                           idle_blocks=free//4-assigned,backlog_blocks=len(queue),
                           oldest_weeks=week-queue[0]+1 if queue else 0,added_h=h))
    totals = {k:sum(r[k] for r in ledger) for k in list(ledger[0])[1:9]}
    totals.update(backlog_blocks=len(queue),relief_usd=45*sum(relief),
                  feasible=int(totals["service_gap_h"]+totals["teach_gap_h"]==0),
                  backlog_weeks=sum(r["backlog_blocks"] for r in ledger),
                  idle_h=4*sum(r["idle_blocks"] for r in ledger),peak_added_h=max(relief))
    return totals,ledger


def roster_tables(weeks):
    original,detail,rows,log = [],[],[],[]
    for teach in (8,16,24):
        plans = {p:optimize(weeks,teach,p=="stress") for p in ("normal","stress")}
        for budget,plan,actual in product((0,52,104,156,208,260),("even","normal","stress"),("normal","stress")):
            keys = dict(weekly_teaching_h=teach,relief_h=budget,plan=plan,attendance=actual)
            schedule = (budget//13,)*13 if plan=="even" else plans[plan][budget][-1]
            totals,ledger = roster(weeks,teach,schedule,actual=="stress")
            rows.append(dict(**keys,**totals))
            log.extend(dict(**keys,**r) for r in ledger)
            if plan=="even" and budget in (0,156):
                key = f"{teach}-{budget//13}-{int(actual=='stress')}"
                original.append([key,*list(totals.values())[:11]])
                detail.extend([key,*list(r.values())[:-1]] for r in ledger)
    return {"RA-03":rows,"weeks":log},[check("RA-03",original),check("calendar",detail)]


def main(out):
    verify()
    jobs,index,weeks = intake()
    data,controls = {},[]
    for tables,results in (startup_tables(jobs,index),roster_tables(weeks),document_tables(index)):
        data.update(tables)
        controls.extend(results)
    data["controls"] = controls
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in data.items():
        with (out/(name+".csv")).open("x",newline="") as f:
            writer = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    (out/"tradeoff.svg").write_text(plot(data["RA-03"]))


def plot(rows):
    """Two fixed attendance scenarios. Each point is one actual plan at 156 hours."""
    body = ['<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="562" role="img" viewBox="0 0 1050 562">',
            '<title>Research work and teaching protection at 156 relief hours</title>',
            '<desc>Three scheduling policies under ordinary or disrupted attendance. Full markers meet both mandatory obligations.</desc>',
            '<rect width="1050" height="562" fill="#fff"/>','<g font-family="Arial,sans-serif" fill="#193552">']
    def text(x,y,label,size=15,anchor="middle"):
        body.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}">{label}</text>')
    text(30,38,"How much research work fits after teaching and service?",25,"start")
    text(30,68,"13 weeks    ·    156 relief hours in each timetable    ·    $7,020 additional cost",16,"start")
    text(32,106,"Assigned research hours for the quarter",15,"start")
    text(995,106,"Hollow markers show a service or teaching gap",15,"end")
    y = lambda h:455-275*h/280
    for i,(plan,label) in enumerate((("even","Even every week"),("normal","Plan for normal weeks"),("stress","Plan for absences"))):
        x0 = 105+320*i
        text(x0+108,145,label,18)
        for value in (0,64,128,192,256):
            body.append(f'<path d="M{x0-7} {y(value):.2f}h230" stroke="#d9e2e8"/>')
            text(x0-16,y(value)+5,value,13,"end")
        for j,t in enumerate((8,16,24)):
            text(x0+j*108,483,t)
        for actual,color,offset,dash in (("normal","#164b78",-5,"none"),("stress","#b44924",5,"7 5")):
            points = [r for r in rows if (r["relief_h"],r["plan"],r["attendance"])==(156,plan,actual)]
            coords = [(x0+j*108+offset,y(r["research_h"])) for j,r in enumerate(points)]
            path = " ".join(f"{a:.2f},{b:.2f}" for a,b in coords)
            body.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2.8" stroke-dasharray="{dash}"/>')
            for (cx,cy),point in zip(coords,points):
                fill = color if point["feasible"] else "white"
                body.append(f'<circle cx="{cx}" cy="{cy:.2f}" r="4" fill="{fill}" stroke="{color}" stroke-width="2"/>')
    text(525,510,"Weekly teaching target in hours",16)
    body.extend(['<path d="M285 537h30" stroke="#164b78" stroke-width="3"/>',
                 '<path d="M535 537h30" stroke="#b44924" stroke-width="3" stroke-dasharray="7 5"/>'])
    text(322,542,"Normal attendance",15,"start")
    text(572,542,"Absences in weeks 4, 8 and 12",15,"start")
    body.extend(["</g></svg>",""])
    return "\n".join(body)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
