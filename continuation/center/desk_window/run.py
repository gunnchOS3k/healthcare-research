"""Two-day integer-clock exercise with a protected desk block in each relief shift."""
import csv
import hashlib
import itertools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPS = HERE.parents[1]/"operations"
GROUPS = {"I":"initial","E":"early","L":"late"}
AXES = ((9,16),(16,19),(30,60),(0,120))
DAY = 1440
PRICE = {"desk":0,"post":0,"teach":40,"audit":8}


def verify():
    for s in (HERE/"inputs.sha256").read_text().splitlines():
        digest,name = s.split("  ",1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Changed input "+name)


def read(file):
    with file.open(newline="") as f:
        return list(csv.DictReader(f))


def save(out,name,rows):
    with (out/(name+".csv")).open("x",newline="") as f:
        w = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def offsets(length):
    if length not in (30,60):
        raise ValueError("Duty length")
    return range(0,121-length,15)


def room_record(person):
    return dict(visit=person["visit"],room=None,arrival=int(person.get("arrival",0)),
                placed=None,clear=None,depart=None,start=None,clean=None,release=None,post=None)


def admit(row,person,t,room):
    end = int(person["clear"]) if "clear" in person else t+int(person["stay"])
    row.update(room=room,placed=t,clear=end,depart=end+max(int(person["transport"]),int(person["forms"])))


def next_clean(at):
    for d in (0,DAY):
        for start,close in ((420,900),(900,1380)):
            t = max(d+start,at)
            if t+45<=d+close:
                return t
    return 2*DAY+1


def group_summary(rows,jobs,stop):
    result = []
    for prefix,name in GROUPS.items():
        selected = [r for v,r in rows.items() if v.startswith(prefix)]
        active = pending = turning = ready = posted = 0
        waits = []
        for r in selected:
            if r["placed"] is None or r["placed"]>stop:
                pending += 1
                waits.append(stop-r["arrival"])
                continue
            waits.append(r["placed"]-r["arrival"])
            if r["depart"]>stop:
                active += 1
            elif r["clean"] is None or r["clean"]>stop:
                turning += 1
            elif r["post"] is None or r["post"]>stop:
                ready += 1
            else:
                posted += 1
        work = [j for j in jobs if j["visit"].startswith(prefix) and j["end"]<=stop]
        audits = sum(j["job"]=="audit" for j in work)
        lessons = sum(j["job"]=="teach" for j in work)
        kits = sum(r["start"] is not None and r["start"]<stop for r in selected)
        if len(selected)!=active+pending+turning+ready+posted:
            raise ValueError("Unbalanced snapshot")
        result.append(dict(hour=stop//60,group=name,visits=len(selected),wait_min=sum(waits),
                           max_wait_min=max(waits),unplaced=pending,active=active,
                           awaiting_clean=turning,awaiting_post=ready,posted=posted,
                           unposted=len(selected)-posted,audits=audits,posted_unaudited=posted-audits,
                           audit_gap=len(selected)-audits,classes=lessons,
                           direct_usd=kits*5+lessons*40+audits*8))
    return result


def flags(early,wait,late,audits,unplaced,unposted):
    timely = not unplaced and wait<=600*(early+4)
    covered = audits>=13
    late_ok = late<=1000*4
    return dict(wait_ok=int(timely),audit_ok=int(covered),both_ok=int(timely and covered),
                late_ok=int(late_ok),complete_ok=int(not unposted),
                strict_ok=int(timely and covered and late_ok and not unposted))


def replay(stratum,first,second):
    n,hour,length,outage = stratum
    if any(x not in expected for x,expected in zip(stratum,AXES)) or any(
            a not in offsets(length) for a in (first,second)):
        raise ValueError("Off-grid setting")
    opening = read(OPS/"HA-04/discharges.csv")
    new = read(OPS/"HA-03/requests.csv")
    queue = sorted(new[:n]+new[16:],key=lambda p:(int(p["arrival"]),p["visit"]))
    records = {p["visit"]:room_record(p) for p in opening+queue}
    if len(records)!=n+12 or any(r["arrival"]%15 for r in records.values()):
        raise ValueError("Unexpected source inventory or arrival time")
    for person in opening:
        admit(records[person["visit"]],person,0,int(person["room"]))
    clean_free = 0
    jobs,days,posted = [],[],[]
    audited,taught = set(),set()
    for day,offset in enumerate((first,second)):
        base = day*DAY
        relief = hour*60
        desk = relief+offset
        lesson = True
        stop = len(jobs)
        office = set(range(480,960,15)) | set(range(relief,relief+120,15))
        office -= {720,735}
        if day==1:
            office -= set(range(540,540+outage,15))
        office -= set(range(desk,desk+length,15))
        for m in range(0,DAY,15):
            t = base+m
            # Room releases and arrivals lie on this grid. Cleaning may start between ticks.
            while True:
                item = min(((r["depart"],v) for v,r in records.items()
                           if r["depart"] is not None and r["start"] is None),default=None)
                if not item:
                    break
                when = next_clean(max(item[0],clean_free))
                if when>t:
                    break
                clean_free = when+45
                records[item[1]].update(start=when,clean=clean_free)
            while queue and int(queue[0]["arrival"])<=t:
                busy = {r["room"] for r in records.values() if r["placed"] is not None
                        and (r["release"] is None or r["release"]>t)}
                if len(busy)==8:
                    break
                person = queue.pop(0)
                admit(records[person["visit"]],person,t,min(set(range(1,9))-busy))
            if m==desk:
                jobs.append(dict(day=day,visit="",job="desk",start=t,end=t+length,fee_usd=0))
            if m not in office:
                continue
            teach = next((v for v in posted if v not in taught),None)
            audit = next((v for v in posted if v not in audited),None)
            waiting = min(((r["clean"],v) for v,r in records.items() if r["clean"] is not None
                           and r["clean"]<=t and r["post"] is None),default=None)
            if (lesson and teach and 780<=m<=840 and set(range(m,m+60,15))<=office):
                kind,v,duration = "teach",teach,60
                taught.add(v)
                lesson = False
            elif waiting:
                kind,v,duration = "post",waiting[1],15
                posted.append(v)
                records[v].update(release=t+15,post=t+15)
            elif audit and m+15 in office:
                kind,v,duration = "audit",audit,30
                audited.add(v)
            else:
                continue
            office -= set(range(m,m+duration,15))
            jobs.append(dict(day=day,visit=v,job=kind,start=t,end=t+duration,fee_usd=PRICE[kind]))
        actions = jobs[stop:]
        productive = {kind+"_min":sum(j["end"]-j["start"] for j in actions if j["job"]==kind)
                      for kind in PRICE}
        kits = sum(r["start"] is not None and r["start"]//DAY==day for r in records.values())
        shared = 897+(90 if day==0 else 0)
        direct = 5*kits+sum(j["fee_usd"] for j in actions)
        days.append(dict(day=day,desk_start=desk,desk_end=desk+length,office_paid_min=600,
                         clean_paid_min=960,cleaning_min=45*kits,break_min=30,outage_min=outage*day,
                         idle_min=len(office)*15,**productive,shared_usd=shared,direct_usd=direct,
                         spend_usd=shared+direct))
    groups = group_summary(records,jobs,DAY)+group_summary(records,jobs,2*DAY)
    a,b,c = groups[3:]
    def total(k):
        return sum(g[k] for g in (a,b,c))
    wait = total("wait_min")
    summary = dict(wait_min=wait,early_min=b["wait_min"],late_min=c["wait_min"],
                   unposted_at48=total("unposted"),audits48=total("audits"),academic_gap_at48=total("audit_gap"),
                   classes48=total("classes"),spend48_usd=sum(d["spend_usd"] for d in days),
                   unplaced24=sum(g["unplaced"] for g in groups[:3]),unplaced48=total("unplaced"),
                   active48=total("active"),awaiting_clean48=total("awaiting_clean"),
                   awaiting_post48=total("awaiting_post"),posted_unaudited48=total("posted_unaudited"),
                   mean_wait=f"{wait/(n+4):.3f}",late_mean=f"{c['wait_min']/4:.3f}",
                   **flags(n,wait,c["wait_min"],total("audits"),total("unplaced"),total("unposted")))
    return summary,groups,days,list(records.values()),jobs


def vector(row):
    return tuple(row[k] for k in ("wait_min","late_min","unposted_at48","academic_gap_at48"))


def frontier(selected):
    values = set(map(vector,selected))
    return {v for v in values if not any(u!=v and all(i<=j for i,j in zip(u,v)) for u in values)}


def report(keys,scope,choices):
    feasible = [r for r in choices if r["both_ok"]]
    winner = min(feasible,key=lambda r:(r["wait_min"],r["unposted_at48"],-r["audits48"],
                                       r["day1_offset"],r["day2_offset"]),default={})
    return dict(**keys,scope=scope,options=len(choices),eligible=len(feasible),
                strict=sum(r["strict_ok"] for r in choices),
                min_wait_if_audited=min((x["wait_min"] for x in choices if x["audit_ok"]),default=""),
                max_audits_if_timely=max((x["audits48"] for x in choices if x["wait_ok"]),default=""),
                best_wait=winner.get("wait_min",""),first=winner.get("day1_offset",""),
                second=winner.get("day2_offset",""),audits=winner.get("audits48",""),
                unposted=winner.get("unposted_at48",""))


def main(out):
    verify()
    data = {k:[] for k in ("decisions","pairs","groups","daily","episodes","office","bounds")}
    for axes in itertools.product(*AXES):
        keys = dict(zip(("early","relief_hour","duty_min","outage_min"),axes))
        starts = offsets(axes[2])
        combinations = []
        for x,y in itertools.product(starts,repeat=2):
            case = "-".join(map(str,(*axes,x,y)))
            outcome,groups,days,episodes,jobs = replay(axes,x,y)
            combinations.append(dict(**keys,day1_offset=x,day2_offset=y,**outcome,case=case))
            for name,rows in (("groups",groups),("daily",days),("episodes",episodes),("office",jobs)):
                data[name].extend(dict(case=case,**r) for r in rows)
        fixed = [r for r in combinations if r["day1_offset"]==r["day2_offset"]]
        endpoints = [fixed[0],fixed[-1]]
        fixed_best = frontier(fixed)
        all_best = frontier(combinations)
        for row in combinations:
            row["frontier_all"] = int(vector(row) in all_best)
            data["pairs"].append(row)
        for row in fixed:
            data["decisions"].append(dict(**keys,offset_min=row["day1_offset"],
                **{k:v for k,v in row.items() if k not in (*keys,"day1_offset","day2_offset")},
                frontier_fixed=int(vector(row) in fixed_best)))
        for scope,subset in (("endpoints",endpoints),("fixed",fixed),("pairs",combinations)):
            data["bounds"].append(report(keys,scope,subset))
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in data.items():
        save(out,name,rows)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"results")
