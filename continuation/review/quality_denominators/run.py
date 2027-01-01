"""Independent HQ-01 facility scorecard, HQ-02 transfer log and HQ-03 attrition exercise."""
import csv
from collections import Counter
from fractions import Fraction as F
import hashlib
import itertools
from pathlib import Path
from statistics import median
import sys

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT.parents[1]/"benchmark"
OFFICE = ROOT.parents[1]/"escalation"
FOLLOW = ROOT.parents[1]/"outcomes"


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def verify():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        wanted,file = line.split("  ",1)
        if hashlib.sha256((ROOT/file).read_bytes()).hexdigest()!=wanted:
            raise ValueError("Source changed "+file)


def check(table,expected,actual):
    if len(expected)!=len(actual):
        raise ValueError("Record count "+table)
    for old,new in zip(expected,actual):
        for k,v in old.items():
            observed = new[k]
            if v==str(observed) or (isinstance(observed,(int,F)) and round(float(observed),6)==float(v)):
                continue
            raise ValueError("Control mismatch "+table+" "+k)
    return dict(table=table,records=len(expected),differences=0)


def fmt(x,places=6):
    return f"{float(x):.{places}f}" if x is not None else ""


# Facility coverage is kept separate from both fictional exercises.
def screen(r,floor,partial):
    if r["State"]!="IN" or r["Measure ID"]!="READM_30_HF":
        return "other_scope"
    if (r["Start Date"],r["End Date"])!=("07/01/2023","06/30/2025"):
        return "other_window"
    tag = r["Footnote"]
    if tag in ("1","5"):
        return {"1":"small","5":"unavailable"}[tag]
    if tag=="29" and not partial:
        return "partial"
    if tag not in ("","29"):
        raise ValueError("Unknown footnote")
    if not r["Denominator"].isdigit() or int(r["Denominator"])<=0 or not 0<=F(r["Score"])<=100:
        raise ValueError("Invalid aggregate")
    return "included" if int(r["Denominator"])>=floor else "floor"


def extremes(numbers,k):
    values = sorted(numbers)
    if k<0:
        raise ValueError("Negative omission")
    if k>=len(values):
        return None,None
    return median(values[:len(values)-k]),median(values[k:])


def facilities():
    source = read(PUBLIC/"input.csv")
    sites = set(r["Facility ID"] for r in source)
    if (len(source)!=228 or len(sites)!=114 or {r["State"] for r in source}!={"IN"} or
            {(r["Facility ID"],r["Measure ID"]) for r in source}!=set(
                itertools.product(sites,("READM_30_HF","Hybrid_HWR")))):
        raise ValueError("Panel incomplete")
    cards,log,legacy,exclusions = [],[],[],[]
    anchors = {(1,0):"Strict",(1,1):"Partial",(100,0):"N100",(300,0):"N300"}
    for floor,partial in itertools.product((1,50,100,150,200,250,300,400),(0,1)):
        keys = dict(floor=floor,allow_partial=partial)
        legacy_name = anchors.get((floor,partial))
        counts = Counter()
        selected = []
        for r in source:
            flag = screen(r,floor,partial)
            counts[flag] += 1
            info = dict(facility=r["Facility ID"],measure=r["Measure ID"],footnote=r["Footnote"],disposition=flag)
            log.append(dict(**keys,**info))
            if legacy_name:
                exclusions.append(dict(setting=legacy_name,**info))
            if flag=="included":
                selected.append(r)
        scores = sorted(F(r["Score"]) for r in selected)
        complete = sum(all(r[field] not in ("Not Available","") for field in ("Lower Estimate","Higher Estimate"))
                       for r in selected)
        base = dict(included=len(scores),small=counts["small"],unavailable=counts["unavailable"],
                    partial=counts["partial"],below_floor=counts["floor"],other_measure=counts["other_scope"],
                    complete_intervals=complete,median_pct=median(scores),minimum_pct=scores[0],maximum_pct=scores[-1])
        if legacy_name:
            legacy.append(dict(setting=legacy_name,**base))
        for omit in (0,1,5,10):
            low,high = extremes(scores,omit)
            cards.append(dict(**keys,omit=omit,**{k:fmt(v,2) if isinstance(v,F) else v for k,v in base.items()},
                              wrong_window=counts["other_window"],target_sites=len(sites),
                              retained=len(scores)-omit,retained_pct=fmt(F(100*(len(scores)-omit),len(sites)),2),
                              low_median_pct=fmt(low,2),high_median_pct=fmt(high,2),
                              width_pp=fmt(high-low,2) if low is not None else "",
                              included_partial=sum(r["Footnote"]=="29" for r in selected)))
    prior = PUBLIC/"results"
    controls = [check("scorecards",read(prior/"HQ-01.csv"),legacy),
                check("dispositions",read(prior/"exclusions.csv"),exclusions)]
    return {"HQ-01":cards,"exclusions":log},controls


# Report ownership and second desk attempts.
def reports():
    folder = OFFICE/"HQ-02"/"inputs"
    tickets,staff = [read(folder/(file+".csv")) for file in ("reports","roster")]
    for row in tickets+staff:
        for field in set(row)-{"ticket","role","unit"}:
            row[field] = int(row[field])
    if len(tickets)!=len({r["ticket"] for r in tickets}) or any(r["budget"]<=0 for r in tickets):
        raise ValueError("Invalid ticket")
    return sorted(tickets,key=lambda r:(r["opened"],r["ticket"])),staff


def assign(tickets,roster,lead,cover,lag):
    free = {p["role"]:max(p["start"],{"leadA":lead,"cover":cover}.get(p["role"],0)) for p in roster}
    result = []
    for t in tickets:
        due = t["opened"]+t["budget"]
        options = []
        for p in roster:
            name = p["role"]
            shared = name=="cover"
            if p["unit"] not in ("both",t["unit"]) or shared and lag is None:
                continue
            start = max(free[name],t["opened"]+(lag if shared else 0))
            finish = start+p["minutes"]
            if finish<=p["end"]:
                options.append((finish,shared,name,start))
        if options:
            accepted,_,owner,start = min(options)
            state = "on time" if accepted<=due else "late"
            free[owner] = accepted
        else:
            accepted = start = ""
            state = owner = "unassigned"
        result.append(dict(**t,due=due,owner=owner,start=start,accepted=accepted,state=state))
    return result


def summary(rows):
    states = Counter(r["state"] for r in rows)
    return dict(missed_pct=F((len(rows)-states["on time"])*100,len(rows)),on_time=states["on time"],
                late=states["late"],unassigned=states["unassigned"],
                cover_count=sum(r["owner"]=="cover" for r in rows),
                B_missed=sum(r["unit"]=="B" and r["state"]!="on time" for r in rows),
                active_min=sum(r["accepted"]-r["start"] for r in rows if r["accepted"]!=""))


def transfer(primary,opening,confirmation,lose):
    if confirmation not in (0,5) or lose not in (0,1):
        raise ValueError("Unknown handoff")
    timeline,final = [],[]
    free = opening
    for p in primary:
        r = dict(p)
        if p["owner"]=="unassigned":
            for attempt in (1,2):
                start = max(free,p["opened"])
                end = start+10+confirmation
                if end>opening+40:
                    break
                success = not lose or bool(timeline)
                timeline.append(dict(ticket=p["ticket"],attempt=attempt,start=start,end=end,confirmed=int(success)))
                free = end
                if success:
                    r.update(owner="next",start=start,accepted=end,state="on time" if end<=p["due"] else "late")
                    break
        final.append(dict(**r,first_owner=p["owner"]))
    return final,timeline


def escalation():
    tickets,staff = reports()
    pilot,trace,grid,final_log,attempts = [],[],[],[],[]
    for lead,start,lag in itertools.product((0,90,240),(0,60),(None,0,30)):
        if lag is None and start:
            continue
        label = f"A returns {lead}, "+("lead only" if lag is None else f"cover starts {start}, lag {lag}")
        cases = assign(tickets,staff,lead,start,lag)
        pilot.append(dict(setting=label,**summary(cases)))
        trace.extend(dict(setting=label,**r) for r in cases)
        if start or lag==30:
            continue
        for opening,confirm,lose in itertools.product((210,230,240),(0,5),(0,1)):
            keys = dict(A_return=lead,cover=int(lag==0),desk_open=opening,confirm_min=confirm,lose_first=lose)
            final,calls = transfer(cases,opening,confirm,lose)
            attempts.extend(dict(**keys,**c) for c in calls)
            final_log.extend(dict(**keys,**r) for r in final)
            item = summary(final)
            misses = item["late"]+item["unassigned"]
            failed = sum(not c["confirmed"] for c in calls)
            item["missed_pct"] = fmt(item["missed_pct"],1)
            grid.append(dict(**keys,primary_unassigned=summary(cases)["unassigned"],on_time=item["on_time"],
                          late=item["late"],unassigned=item["unassigned"],missed=misses,missed_pct=item["missed_pct"],
                          A_missed=misses-item["B_missed"],B_missed=item["B_missed"],new_owners=len(calls)-failed,
                          failed_attempts=failed,desk_paid_min=40,desk_busy_min=len(calls)*(10+confirm),
                          occupied_min=item["active_min"]+failed*(10+confirm)))
    prior = OFFICE/"results"
    controls = [check("reports",read(prior/"HQ-02.csv"),pilot),check("routing",read(prior/"HQ-02-trace.csv"),trace)]
    return {"HQ-02":grid,"ownership":final_log,"attempts":attempts},controls


# Retrospective program reconciliation.
CHANNELS = tuple(itertools.product(("A","B"),("phone","web")))


def cohort():
    raw = read(FOLLOW/"HQ-03/inputs/cohort.csv")
    index = {(r["program"],r["channel"]):{k:int(v) for k,v in r.items() if k not in ("program","channel")}
             for r in raw}
    if set(index)!=set(CHANNELS) or len(raw)!=4:
        raise ValueError("Incomplete cohort")
    return index


def cell(row,reconcile):
    n = row["screened"]-row["repeat_rows"]-row["short_window"]
    e,c,u = (row[k] for k in ("documented_event","confirmed_clear","unknown"))
    x,y = row["found_event"],row["found_clear"]
    if min(row.values())<0 or n!=e+c+u or n<=u or x+y>u:
        raise ValueError("Status conservation")
    if reconcile:
        e,c,u = e+x,c+y,u-x-y
    return dict(screened=row["screened"],repeat=row["repeat_rows"],short_window=row["short_window"],
                eligible=n,known=e+c,events=e,clear=c,unresolved=u)


def cells(data,mask):
    result = {pair:cell(data[pair],bool(mask&(1<<i))) for i,pair in enumerate(CHANNELS)}
    for arm in "AB":
        a,b = (result[arm,c] for c in ("phone","web"))
        result[arm,"Both"] = {k:a[k]+b[k] for k in a}
    return result


def rate(r,share):
    if share is None:
        return F(100*r["events"],r["known"])
    return F(100*r["events"]+share*r["unresolved"],r["eligible"])


def gap(a,b):
    return rate(a,None)-rate(b,None),rate(a,0)-rate(b,100),rate(a,100)-rate(b,0)


def lattice(a,b):
    for i,j in itertools.product(range(a["unresolved"]+1),range(b["unresolved"]+1)):
        yield i,j,F(100*(a["events"]+i),a["eligible"])-F(100*(b["events"]+j),b["eligible"])


def prior_outcomes(data):
    grid,logs,exact = [],[],[]
    for phase,mask in (("Initial",0),("Reconciled",15)):
        block = cells(data,mask)
        for channel in ("Both","phone","web"):
            a,b = (block[k,channel] for k in "AB")
            for arm,r in zip("AB",(a,b)):
                logs.append(dict(phase=phase,channel=channel,arm=arm,**r,
                                 missing_pct=F(100*r["unresolved"],r["eligible"])))
            known,low,high = gap(a,b)
            for i,j,value in lattice(a,b):
                exact.append(dict(phase=phase,channel=channel,extra_events_A=i,extra_events_B=j,gap_pp=value,
                                  sign_flip=int(known*value<0)))
            for p,q in itertools.product(range(0,101,25),repeat=2):
                left,right = rate(a,p),rate(b,q)
                grid.append(dict(setting=f"{phase} {channel} A {p}% B {q}%",gap_pp=left-right,A_pct=left,B_pct=right,
                                 known_gap_pp=known,min_gap_pp=low,max_gap_pp=high,missing_A=a["unresolved"],
                                 missing_B=b["unresolved"],sign_flip=int((left-right)*known<0)))
    return [check(name,read(FOLLOW/"results"/(name+".csv")),rows)
            for name,rows in (("HQ-03",grid),("attrition",logs),("assignments",exact))]


def followup():
    data = cohort()
    costs = {pair:r["unknown"]*(1 if pair[1]=="phone" else 2) for pair,r in data.items()}
    records,ledger,decisions = [],[],[]
    for mask in range(16):
        chosen = [k for i,k in enumerate(CHANNELS) if mask&(1<<i)]
        cost = sum(costs[k] for k in chosen)
        block = cells(data,mask)
        for (program,channel),r in block.items():
            ledger.append(dict(mask=mask,program=program,channel=channel,**r))
        a,b = (block[arm,"Both"] for arm in "AB")
        known,low,high = gap(a,b)
        worst = max(F(100*block[k]["unresolved"],block[k]["eligible"]) for k in CHANNELS)
        values = {v for i,j,v in lattice(a,b)}
        records.append(dict(mask=mask,packets=" ".join(p+"-"+c for p,c in chosen) or "none",points=cost,
                            unknown_A=a["unresolved"],unknown_B=b["unresolved"],known_gap_pp=known,
                            min_gap_pp=low,max_gap_pp=high,width_pp=high-low,max_missing_pct=worst,
                            negative=int(min(values)<0),tie=int(0 in values),positive=int(max(values)>0)))
    def render(r):
        return {k:(fmt(v) if isinstance(v,F) else v) for k,v in r.items()}
    for budget,priority in itertools.product(range(sum(costs.values())+1),("gap","channel")):
        feasible = [r for r in records if r["points"]<=budget]
        criteria = ("width_pp","max_missing_pct") if priority=="gap" else ("max_missing_pct","width_pp")
        best = min(feasible,key=lambda r:tuple(r[k] for k in (*criteria,"points","mask")))
        decisions.append(dict(budget=budget,priority=priority,feasible=len(feasible),**render(best)))
    return {"HQ-03":decisions,"packets":list(map(render,records)),"attrition":ledger},prior_outcomes(data)


def chart(rows):
    """Static step chart. The plotted points are the integer-budget grid only."""
    view = [r for r in rows if r["priority"]=="gap"]
    x = lambda b:85+int(b)*18
    y = lambda v:270-10*float(v)
    def line(points,color,thick):
        shape = " ".join(f"{a:.1f},{b:.1f}" for a,b in points)
        return f'<polyline points="{shape}" fill="none" stroke="{color}" stroke-width="{thick}"/>'
    def text(a,b,content,size=15,anchor="start",color="#16354b"):
        return f'<text x="{a}" y="{b}" fill="{color}" font-family="Arial,sans-serif" font-size="{size}" text-anchor="{anchor}">{content}</text>'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 990 545" width="990" height="545">',
           '<title>HQ-03 full-cohort gap bounds by allowed review workload</title>',
           '<desc>Across 46 workload points the A minus B bounds tighten from minus 14 and plus 16 to zero and plus nine.</desc>',
           '<rect width="990" height="545" fill="#ffffff"/>',
           text(35,34,"What can a larger review budget resolve?",25),
           text(35,61,"A minus B in percentage points  ·  100 eligible records per program  ·  Fictional retrospective exercise",15)]
    for v in (-15,-10,-5,0,5,10,15):
        svg.extend([line([(85,y(v)),(914,y(v))],"#637b87" if not v else "#d2e0e3",1.5 if not v else 1),
                    text(66,y(v)+5,str(v),14,"end")])
    for b in (0,6,12,18,24,30,36,42,46):
        svg.append(text(x(b),447,str(b),14,"middle"))
    for field,color in (("max_gap_pp","#09665d"),("min_gap_pp","#8c4126")):
        points = []
        for r in view:
            a,b = x(r["budget"]),y(r[field])
            if points:
                points.append((a,points[-1][1]))
            points.append((a,b))
        svg.extend([line(points,color,3),text(928,points[-1][1]+5,str(int(float(view[-1][field]))),16,"start",color)])
    svg.extend([text(500,473,"Allowed review workload points",16,"middle"),
                text(85,504,"Upper bound",16,"start","#09665d"),text(240,504,"Lower bound",16,"start","#8c4126"),
                text(85,530,"Choose the narrowest range at each whole-point budget. The endpoints describe possible assignments of unknowns.",14),
                "</svg>"])
    return "\n".join(svg)+"\n"


def main(out):
    verify()
    out.mkdir(parents=True,exist_ok=False)
    tables,controls = {},[]
    for experiment in (facilities,escalation,followup):
        data,checks = experiment()
        tables.update(data)
        controls.extend(checks)
    tables["controls"] = controls
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",newline="") as f:
            w = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    (out/"sensitivity.svg").write_text(chart(tables["HQ-03"]))


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
