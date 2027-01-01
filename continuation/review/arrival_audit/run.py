"""Offline fictional administrative audits. Standard library only."""
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import csv
import hashlib
import math
import random
import sys

ROOT = Path(__file__).resolve().parent
FORE = ROOT.parents[1]/"forecast"
INFO = ROOT.parents[1]/"informatics"
SITES = {"Atlas":7,"Birch":5,"Cove":2,"Delta":1}
MODES = ("mature","drop","zero","oracle","future")


def verify():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        digest,path = line.split("  ",1)
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError("Changed source "+path)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def check(name,old,observed):
    left = sorted(tuple(r.values()) for r in old)
    right = sorted(tuple(str(round(x,8) if isinstance(x,float) else x) for x in r) for r in observed)
    if left!=right:
        raise ValueError("Pilot mismatch "+name)
    return dict(table=name,rows=len(left),differences=0)


def control(name,values):
    return check(name,read(FORE/"results"/(name+".csv")),values)


def utc(value):
    t = datetime.fromisoformat(value.replace("Z","+00:00"))
    if t.utcoffset() is None:
        raise ValueError("Unknown offset")
    return t.astimezone(timezone.utc)


def reconcile(slots,visits,cut,delay):
    if len({s["slot"] for s in slots})!=len(slots) or delay<0:
        raise ValueError("Ambiguous slot or lag")
    eligible = [s for s in slots if s["booking"]=="booked"]
    claims = Counter(r["encounter"] for r in eligible if r["encounter"])
    received = defaultdict(list)
    for v in visits:
        finish = utc(v["end"])
        if finish+timedelta(minutes=delay)<=cut:
            received[v["visit"]].append(v)
    detail = []
    for s in slots:
        booked = s["booking"]=="booked"
        k = s["encounter"]
        feed = received[k]
        minutes = 0
        if not booked:
            state = "excluded"
        elif not k:
            state = "blank"
        elif claims[k]>1:
            state = "shared"
        elif not feed:
            state = "unmatched"
        elif len(feed)>1:
            state = "repeated"
        else:
            v, = feed
            elapsed = (utc(v["end"])-utc(v["start"])).total_seconds()
            if elapsed<=0 or elapsed!=60*int(v["minutes"]):
                state = "duration"
            else:
                state,minutes = "supported",int(v["minutes"])
        pending = int(state not in ("blank","supported","excluded"))
        imported = int(s["imported_visit_flag"])
        conflict = int(booked and not pending and imported!=int(state=="supported"))
        detail.append(dict(slot=s["slot"],booking=s["booking"],imported=imported,claim=k,
                           copies_visible=len(feed),state=state,minutes=minutes,pending=pending,conflict=conflict))
    n = len(eligible)
    good = sum(r["state"]=="supported" for r in detail)
    unresolved = {r["claim"] for r in detail if r["pending"]}
    metrics = dict(booked=n,imported=sum(int(s["imported_visit_flag"]) for s in eligible),
                   supported=good,minutes=sum(r["minutes"] for r in detail),
                   pending_slots=sum(r["pending"] for r in detail),upper_links=good+len(unresolved),
                   conflicts=sum(r["conflict"] for r in detail),
                   linked_point="hold" if unresolved or not n else f"{good}/{n}")
    return metrics,detail


def visit_tables():
    slots = read(INFO/"HI-01/inputs/slots.csv")
    visits = read(INFO/"HI-01/inputs/visits.csv")
    original = {s["slot"]:s["encounter"] for s in slots}
    durations = {r["visit"]:int(r["minutes"]) for r in visits}
    if len(durations)!=len(visits):
        raise ValueError("Source IDs")
    cases = []
    for trial,claim in (("linked",""),("duplicate","v1"),("orphan","v0"),("no bookings",None)):
        batch = [dict(s,encounter=claim) if s["slot"]=="s4" else s for s in slots] if claim is not None else []
        m,rows = reconcile(batch,visits,utc("2026-05-03T00:00Z"),0)
        if trial=="linked":
            cases.append(["HI-01","report","imported",f"{m['imported']}/{m['booked']}","unverified flags"])
        cause = ("no denominator" if not m["booked"] else "duplicate visit" if any(r["state"]=="shared" for r in rows)
                 else "unknown visit" if m["pending_slots"] else "disputes "+" ".join(r["slot"] for r in rows if r["conflict"]))
        cases.append(["HI-01","report",trial,m["linked_point"],cause])
    old = [r for r in read(INFO/"results/audit.csv") if r["project"]=="HI-01"]
    scores,log = [],[]
    for hour,lag,variant in product(("05:10","10:45","14:01","16:00"),(0,1,60),
                                    ("original","omit_v2","repeat_v1","share_v1","orphan","swap")):
        keys = dict(cutoff_utc=hour,feed_delay_min=lag,variant=variant)
        feed = [v for v in visits if not (variant=="omit_v2" and v["visit"]=="v2")]
        if variant=="repeat_v1":
            feed.extend(v for v in visits if v["visit"]=="v1")
        changes = {"share_v1":{"s4":"v1"},"orphan":{"s4":"v0"},"swap":{"s1":"v2","s2":"v1"}}.get(variant,{})
        batch = [dict(s,encounter=changes.get(s["slot"],s["encounter"])) for s in slots]
        m,detail = reconcile(batch,feed,utc("2026-05-02T"+hour+"Z"),lag)
        for r in detail:
            ref = original[r["slot"]]
            wrong = r["state"]=="supported" and (r["claim"]!=ref or r["minutes"]!=durations.get(ref))
            r.update(original_key=ref,key_changed=int(ref!=r["claim"]),misassigned=int(wrong))
            log.append(dict(**keys,**r))
        scores.append(dict(**keys,**m,key_changes=sum(r["key_changed"] for r in detail),
                           wrong_supported=sum(r["misassigned"] for r in detail)))
    return {"HI-01":scores,"lineage":log},[check("HI-01",old,cases)]


def events():
    days = defaultdict(list)
    ids = set()
    for row in read(FORE/"AI-02/inputs/events.csv"):
        d,i,b,when,f,y = map(int,row.values())
        if (d,i) in ids or when!=d+31 or i not in range(1,11) or not {b,f,y}<={0,1}:
            raise ValueError("Bad event")
        ids.add((d,i))
        days[d].append((b,f,y))
    if set(days)!=set(range(1,301)) or len(ids)!=3000:
        raise ValueError("Incomplete panel")
    return days


def fit(data,anchor,lag,mode,length=90):
    if mode not in MODES or lag<=0:
        raise ValueError("Unsupported fit")
    last = anchor-lag if mode in ("mature","future") else anchor-1
    first = last-length+1
    if first<1:
        raise ValueError("Insufficient history")
    counts = defaultdict(lambda:[0,0])
    pending = 0
    for day in range(first,last+1):
        delayed = day+lag>anchor
        pending+=delayed*len(data[day])
        if delayed and mode=="drop":
            continue
        for band,flag,outcome in data[day]:
            group = band,flag if mode=="future" else -1
            pair = counts[group]
            pair[0]+=1
            pair[1]+=0 if delayed and mode=="zero" else outcome
    used = sum(v[0] for v in counts.values())
    state = dict(fit_day=anchor,first_day=first,last_day=last,last_mature=anchor-lag,
                 mature=10*length-pending,pending=pending,used=used,
                 imputed=pending if mode=="zero" else 0,premature=pending if mode=="oracle" else 0)
    rates = {k:F(y+1,n+2) for k,(n,y) in counts.items()}
    return state,rates,counts


def evaluate(points,bins):
    n = sum(points.values())
    cells = defaultdict(lambda:[0,F(),0])
    brier = signed = F()
    for (p,y),count in points.items():
        brier+=count*(p-y)**2
        signed+=count*(p-y)
        cell = cells[min(bins-1,int(p*bins))]
        cell[0]+=count
        cell[1]+=count*p
        cell[2]+=count*y
    weighted = sum(abs(t-z) for k,t,z in cells.values())
    metrics = dict(records=n,brier=float(brier/n),signed_gap=float(signed/n),bin_gap=float(weighted/n))
    records = [dict(bin=j,records=k,expected=float(t/k),observed=z/k) for j,(k,t,z) in sorted(cells.items())]
    return metrics,records


def event_tables():
    data = events()
    summary,bins,rows,ledger,groups,points = [],[],[],[],[],[]
    windows = {"early":(151,230),"late":(231,300)}
    for mode,epoch,width in product(("mature","future"),windows,(5,10)):
        label = f"{'timely' if mode=='mature' else 'future'}-{epoch}-{width}"
        _,rates,_ = fit(data,151,31,mode,120)
        a,b = windows[epoch]
        freq = Counter((rates[band,f if mode=="future" else -1],y) for d in range(a,b+1) for band,f,y in data[d])
        metric,cells = evaluate(freq,width)
        summary.append([label,metric["records"],int(mode=="mature"),metric["brier"],metric["signed_gap"],metric["bin_gap"]])
        bins.extend([label,*r.values()] for r in cells)
    for cadence,lag,mode in product((7,28),(31,45),MODES):
        base = dict(refit_days=cadence,label_days=lag,procedure=mode)
        fits = {}
        for anchor in range(151,301,cadence):
            state,rates,counts = fit(data,anchor,lag,mode)
            fits[anchor] = state,rates
            ledger.append(dict(**base,**state))
            for (band,flag),(n,y) in sorted(counts.items()):
                groups.append(dict(**base,fit_day=anchor,band=band,flag=flag,used=n,positive=y,
                                   probability=float(rates[band,flag])))
        for epoch,(first,last) in windows.items():
            keys = dict(epoch=epoch,**base)
            freq = Counter()
            applied = set()
            for day in range(first,last+1):
                anchor = 151+(day-151)//cadence*cadence
                applied.add(anchor)
                rates = fits[anchor][1]
                for b,f,y in data[day]:
                    freq[rates[b,f if mode=="future" else -1],y]+=1
            score,cells = evaluate(freq,10)
            totals = {k:sum(fits[a][0][k] for a in applied) for k in ("pending","used","imputed","premature")}
            rows.append(dict(**keys,valid_replay=int(mode in ("mature","drop")),**score,applied_fits=len(applied),
                             **totals,future_features=score["records"] if mode=="future" else 0))
            points.extend(dict(**keys,**r) for r in cells)
    return {"AI-02":rows,"fits":ledger,"weights":groups,"calibration":points},[
        control("AI-02",summary),control("calibration",bins)]


def series():
    data = {}
    for row in read(FORE/"AI-03/inputs/areas.csv"):
        site,d,count = row["site"],int(row["day"]),int(row["demand"])
        if (site,d) in data or count<0:
            raise ValueError("Duplicate or invalid count")
        data[site,d] = count
    expected = {(s,w*7+i+1) for s,width in SITES.items() for w in range(28) for i in range(width)}
    if set(data)!=expected:
        raise ValueError("Unexpected schedule")
    return data


def bounds(blocks,scale):
    """Exact multiplicities on equally weighted fixed blocks."""
    dist = {0:1}
    b = len(blocks)
    for _ in blocks:
        new = Counter()
        for value,mass in dist.items():
            for delta in blocks:
                new[value+delta]+=mass
        dist = new
    def limit(num):
        cumulative = 0
        for x,mass in sorted(dist.items()):
            cumulative+=mass
            if cumulative*40>=num*b**b:
                return float(F(x*100,scale))
        raise ValueError("Missing probability mass")
    return limit(1),limit(39)


def interval(values,width,scale):
    if len(values)!=12 or width not in (1,2,3,4) or scale<1:
        raise ValueError("Invalid resampling design")
    return bounds([sum(values[k:k+width]) for k in range(0,12,width)],scale)


def area_tables():
    data = series()
    rng = random.Random(12003)
    samples = [[rng.randrange(12) for _ in range(12)] for _ in range(1000)]
    pilot,origins,scores,log,marginal = [],[],[],[],[]
    for history,first in product((1,4),(5,17)):
        pilot_rows = {}
        for calendar in ("all","common"):
            counts = {}
            for site,width in SITES.items():
                per = width if calendar=="all" else 1
                misses,shortage = [],0
                label = f"{history}-{first}-{site}"
                for w in range(first,first+12):
                    hits,loss = 0,0
                    for i in range(per):
                        day = (w-1)*7+1+i
                        actual = data[site,day]
                        forecast = sum(data[site,day-7*j] for j in range(1,history+1))/history
                        hits+=int(actual>forecast)
                        loss+=max(0.,actual-forecast)
                        if calendar=="all":
                            origins.append([label,day,actual,forecast,int(actual>forecast)])
                    misses.append(hits)
                    shortage+=loss
                    log.append(dict(history=history,first_week=first,calendar=calendar,site=site,
                                    week=w,days=per,misses=hits,shortage=loss))
                n = 12*per
                k = sum(misses)
                counts[site] = n,misses,shortage
                if calendar=="all":
                    z = 1.96
                    center = (k+z*z/2)/(n+z*z)
                    radius = z*math.sqrt(k*(1-k/n)+z*z/4)/(n+z*z)
                    boot = sorted(sum(misses[j] for j in draw)/n for draw in samples)
                    pilot_rows[site] = [label,n,k,k/n,shortage,max(0,center-radius),min(1,center+radius),boot[24],boot[974]]
            for span in (1,2,3,4):
                base = dict(history=history,first_week=first,calendar=calendar,block_weeks=span)
                for s,(n,k,amount) in counts.items():
                    lo,hi = interval(k,span,n)
                    marginal.append(dict(**base,site=s,open_days=n,misses=sum(k),shortage=amount,
                                         miss_pct=sum(k)*100/n,low_pct=lo,high_pct=hi))
                for a,b in combinations(SITES,2):
                    n,x,ls = counts[a]
                    m,y,rs = counts[b]
                    values = [u*m-v*n for u,v in zip(x,y)]
                    scale = n*m
                    lo,hi = interval(values,span,scale)
                    total = sum(values)
                    deleted = [total-v for v in values]
                    sign = lambda t:(t>0)-(t<0)
                    B = 12//span
                    scores.append(dict(**base,left_area=a,right_area=b,left_days=n,right_days=m,left_miss=sum(x),
                                       right_miss=sum(y),gap_pp=100*total/scale,low_pp=lo,high_pp=hi,
                                       omit_low_pp=1200*min(deleted)/(11*scale),omit_high_pp=1200*max(deleted)/(11*scale),
                                       sign_changes=sum(sign(z)!=sign(total) for z in deleted),
                                       left_shortage=ls,right_shortage=rs,ordered_samples=B**B))
        ranks = [sorted(SITES,key=lambda s:(-pilot_rows[s][j],s)) for j in (3,7)]
        pilot.extend([*r,*(order.index(s)+1 for order in ranks)] for s,r in pilot_rows.items())
    return {"AI-03":scores,"area_intervals":marginal,"weeks":log},[
        control("AI-03",pilot),control("origins",origins)]


class Graphic:
    def __init__(self,title,desc,h):
        self.items = [f'<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 1100 {h}" width="1100" height="{h}">',
                      f'<title>{title}</title><desc>{desc}</desc>',
                      f'<rect width="1100" height="{h}" fill="white"/>','<g font-family="Arial,sans-serif">']
        self.text(30,35,title,23,"start")
        self.text(30,64,desc,16,"start")

    def text(self,x,y,value,size=15,anchor="middle",color="#173450"):
        self.items.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{value}</text>')

    def line(self,x1,y1,x2,y2,color="#d4dfe7",width=1):
        self.items.append(f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" stroke="{color}" stroke-width="{width}"/>')

    def dot(self,x,y,color,title):
        self.items.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" stroke="white" stroke-width="1" fill="{color}"><title>{title}</title></circle>')

    def svg(self):
        return "\n".join([*self.items,"</g></svg>",""])


def calibration(data):
    g = Graphic("Did the forecast match the later record?",
                "Seven-day refits. Labels arrive after 31 days. Each point represents one occupied probability bin.",638)
    for i,(mode,name) in enumerate(zip(MODES,("Mature labels","Drop pending","Pending as zero","Read labels early","Use future flag"))):
        x = 65+i*208
        color = "#077061" if i<2 else "#ba461b"
        g.text(x+79,105,name,16)
        g.text(x+79,127,"Available" if i<2 else "Invalid control",14,"middle",color)
        for j,epoch in enumerate(("early","late")):
            y = 178+221*j
            for f in (0,0.5,1):
                g.line(x+158*f,y,x+158*f,y+158)
                g.line(x,y+158*f,x+158,y+158*f)
                g.text(x+158*f,y+176,f,12)
                g.text(x-9,y+158*(1-f)+4,f,12,"end")
            g.line(x,y+158,x+158,y,"#61798e",1.5)
            for r in data:
                if (r["epoch"],r["refit_days"],r["label_days"],r["procedure"])==(epoch,7,31,mode):
                    p,q = r["expected"],r["observed"]
                    g.dot(x+p*158,y+158*(1-q),color,f"{r['records']} rows, forecast {p:.4f}, observed {q:.4f}")
    for y,tag in ((158,"Days 151–230 • 800 departures"),(379,"Days 231–300 • 700 departures")):
        g.text(32,y,tag,15,"start")
    g.text(550,613,"Horizontal axis shows forecast share. Vertical axis shows observed share. The diagonal denotes equality.",16)
    return g.svg()


def dashboard(data):
    g = Graphic("How often did demand exceed the area forecast?",
                "Four prior matching weekdays. Lines show 2.5th to 97.5th percentiles using paired two-week blocks.",650)
    for i,first in enumerate((5,17)):
        x = 245+430*i
        g.text(x+174,109,f"Weeks {first}–{first+11}",17)
        for pct in (0,25,50,75,100):
            g.line(x+3*pct,145,x+3*pct,564)
            g.text(x+3*pct,135,f"{pct}%",13)
        g.text(x+360,135,"Miss / open",13)
        for j,s in enumerate(SITES):
            for k,(calendar,color) in enumerate((("all","#1b4e88"),("common","#a74715"))):
                y = 169+106*j+39*k
                if i==0:
                    g.text(28,y+5,s if k==0 else "",16,"start")
                    g.text(218,y+5,"All days" if k==0 else "Shared day",15,"end",color)
                r, = [v for v in data if (v["history"],v["first_week"],v["calendar"],v["block_weeks"],v["site"])==(4,first,calendar,2,s)]
                a,b = x+3*r["low_pct"],x+3*r["high_pct"]
                g.line(a,y,b,y,color,3)
                for edge in (a,b):
                    g.line(edge,y-6,edge,y+6,color,2)
                g.dot(x+3*r["miss_pct"],y,color,f"{s} {calendar} {r['miss_pct']:.2f}%")
                g.text(x+360,y+5,f"{r['misses']} / {r['open_days']}")
    g.text(550,594,"Shared day uses only the first weekday of each week, when all four areas are open.")
    g.text(550,620,"These intervals describe each area. Use the paired table to compare two areas directly.")
    return g.svg()


def main(out):
    verify()
    data,checks = {},[]
    for fn in (visit_tables,event_tables,area_tables):
        tables,control_rows = fn()
        data.update(tables)
        checks.extend(control_rows)
    data["controls"] = checks
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in data.items():
        with (out/(name+".csv")).open("x",newline="") as stream:
            writer = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows({k:round(x,8) if isinstance(x,float) else x for k,x in r.items()} for r in rows)
    (out/"calibration.svg").write_text(calibration(data["calibration"]))
    (out/"areas.svg").write_text(dashboard(data["area_intervals"]))


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
