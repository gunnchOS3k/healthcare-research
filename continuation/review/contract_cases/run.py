"""Local synthetic contract cases. Integer times and exact fractions."""
import csv
import hashlib
import heapq
import itertools
from fractions import Fraction as F
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1]/"contracts"
FIELDS = ("owner","attachment","contact")


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def inputs(key,name):
    return read(SOURCE/key/"inputs"/(name+".csv"))


def verify():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        digest,name = line.split("  ",1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Changed source "+name)


def controls(name,new,keys):
    rows = read(SOURCE/"results"/(name+".csv"))
    order = lambda r:tuple(str(r[k]) for k in keys)
    if len(rows)!=len(new):
        raise ValueError("Reference count "+name)
    for old,row in zip(sorted(rows,key=order),sorted(new,key=order)):
        for k,value in old.items():
            if str(row[k])!=value and not (k.endswith("usd") and F(row[k])==F(value)):
                raise ValueError("Original difference "+name+" "+k)
    return dict(table=name,records=len(rows),differences=0)


def route(files,steps,mode,lag,precheck,capacity,days):
    if (capacity<1 or days not in (5,7) or mode not in ("serial","parallel") or lag<1
            or precheck not in ("none",*FIELDS) or min(steps.values())<=0):
        raise ValueError("Unsupported routing")
    waiting,trace = [],[]
    paths = {}
    def add(case,field,start):
        heapq.heappush(waiting,(start+lag,case,FIELDS.index(field),start,start+steps[field]))
    for row in files:
        k = row["case"]
        if k in paths or row["channel"] not in ("portal","paper") or any(row[f] not in ("0","1") for f in FIELDS):
            raise ValueError("Invalid file")
        missing = [f for f in FIELDS if row[f]=="0" and f!=precheck]
        paths[k] = missing
        for field in (missing if mode=="parallel" else missing[:1]):
            add(k,field,2)
    for day in range(3,366):
        if not waiting:
            break
        if day%7>=days:
            continue
        for _ in range(capacity):
            if not waiting or waiting[0][0]>day:
                break
            due,k,i,start,ready = heapq.heappop(waiting)
            field = FIELDS[i]
            trace.append(dict(case=k,field=field,started=start,ready=ready,due=due,day=day,
                              delay=day-due,closed=int(day>=ready)))
            if day<ready:
                heapq.heappush(waiting,(day+lag,k,i,start,ready))
            elif mode=="serial":
                position = paths[k].index(field)
                if position+1<len(paths[k]):
                    add(k,paths[k][position+1],day)
    if waiting:
        raise ValueError("Incomplete after 365 days")
    cases = []
    for r in files:
        events = [j for j in trace if j["case"]==r["case"]]
        cases.append(dict(case=r["case"],channel=r["channel"],end_day=max((v["day"] for v in events),default=2),
                          checks=len(events),rounds=len({v["day"] for v in events}),
                          delayed_check_days=sum(v["delay"] for v in events)))
    return cases,trace


def workflow():
    files = inputs("VC-03","requests")
    repair = sorted(inputs("VC-03","repairs"),key=lambda x:int(x["order"]))
    steps = {r["field"]:int(r["days"]) for r in repair}
    if tuple(steps)!=FIELDS or len(files)!=10:
        raise ValueError("Changed fixture")
    ledger,events,ui = [],[],[]
    original,details,calls = [],[],[]
    for mode,lag,capacity,days in itertools.product(("serial","parallel"),(1,2,3),(1,3,100),(7,5)):
        group = []
        for field in ("none",*FIELDS):
            keys = dict(mode=mode,interval_days=lag,daily_slots=capacity,open_days=days,prevent=field)
            cases,checks = route(files,steps,mode,lag,field,capacity,days)
            ledger.extend(dict(**keys,**r) for r in cases)
            events.extend(dict(**keys,**r) for r in checks)
            elapsed = sum(r["end_day"] for r in cases)
            if field=="none":
                base = elapsed
            paper = sum(r["end_day"] for r in cases if r["channel"]=="paper")
            metrics = dict(elapsed_case_days=elapsed,days_saved=base-elapsed,
                           checks=len(checks),repeat_rounds=sum(r["rounds"] for r in cases),
                           paper_days=paper,portal_days=elapsed-paper,
                           last_close=max(r["end_day"] for r in cases),
                           delayed_check_days=sum(r["delay"] for r in checks))
            group.append(dict(**keys,**metrics))
            if capacity==100 and days==7:
                label = f"{mode} every {lag}d prevent {field}"
                original.append(dict(setting=label,**metrics))
                details.extend(dict(setting=label,**r) for r in cases)
                channels = {r["case"]:r["channel"] for r in cases}
                calls.extend(dict(setting=label,channel=channels[r["case"]],**r) for r in checks)
        best = min(group[1:],key=lambda r:(r["elapsed_case_days"],r["last_close"],r["checks"],FIELDS.index(r["prevent"])))
        for row in group:
            ui.append(dict(**row,preferred=int(row is best)))
    return {"VC-03":ui,"delay_audit":ledger,"field_checks":events},[
        controls("VC-03",original,["setting"]),controls("VC-03-trace",details,["setting","case"]),
        controls("checks",calls,["setting","case","field","day"])]


def split(x,lo,hi,middle,tail,limit,credit):
    if (x<0 or not 0<=lo<hi or not 0<=middle<=100 or not 0<=tail<=100 or
            credit<0 or limit is not None and limit<0):
        raise ValueError("Invalid contract")
    # Gross insurer obligation in cents per whole dollar of annual loss.
    due = max(0,min(x,hi)-lo)*(100-middle)+max(0,x-hi)*(100-tail)
    paid = due if limit is None else min(due,limit*100)
    uncapped_increment = 100 if x<lo else middle if x<hi else tail
    marginal = uncapped_increment if limit is None else 100-min(100-uncapped_increment,limit*100-paid)
    return dict(provider_gross=F(100*x-paid,100),insurer_gross=F(paid,100),
                provider_usd=F(100*x-paid,100)-credit,insurer_usd=F(paid,100)+credit,
                shifted_usd=F(due-paid,100),provider_next_pct=marginal,insurer_next_pct=100-marginal,
                exhausted=int(limit is not None and due>=100*limit))


def average(numbers):
    return F(sum(numbers),len(numbers))


def loss_terms():
    losses = inputs("VC-04","losses")
    terms = inputs("VC-04","terms")
    comparisons,allocations,pilot,trace = [],[],[],[]
    variants = [(None,0),*itertools.product((50000,75000,100000),(0,5000,10000))]
    for contract,share,tail in itertools.product(terms,(0,20,50,100),(0,20)):
        lo,hi = int(contract["lower_usd"]),int(contract["upper_usd"])
        for limit,credit in variants:
            key = dict(lower_usd=lo,middle_pct=share,tail_pct=tail,
                       insurer_limit_usd=limit if limit is not None else "none",credit_usd=credit)
            batch = []
            for source in losses:
                x = int(source["excess_usd"])
                parts = split(x,lo,hi,share,tail,limit,credit)
                if parts["provider_usd"]+parts["insurer_usd"]!=x:
                    raise ValueError("Unbalanced split")
                batch.append(dict(scenario=source["scenario"],excess_usd=x,**parts))
            allocations.extend(dict(**key,**r) for r in batch)
            p,i,extra = ([r[k] for r in batch] for k in ("provider_usd","insurer_usd","shifted_usd"))
            metric = dict(provider_mean_usd=average(p),provider_p90_usd=sorted(p)[17],
                          insurer_mean_usd=average(i),provider_max_usd=max(p),insurer_max_usd=max(i),
                          cap_hits=sum(r["exhausted"] for r in batch),provider_worse=sum(v>credit for v in extra),
                          mean_credit_usd=average(extra),protect_all_usd=max(extra))
            comparisons.append(dict(**key,**metric))
            if limit is None:
                name = f"lower {lo} middle {share}% tail {tail}%"
                pilot.append(dict(setting=name,**metric))
                trace.extend(dict(setting=name,**r) for r in batch)
    def dollar(value):
        if isinstance(value,F):
            if (100*value).denominator!=1:
                raise ValueError("Fractional cent")
            return f"{float(value):.2f}"
        return value
    def dollars(rows):
        return [{k:dollar(v) for k,v in r.items()} for r in rows]
    return {"VC-04":dollars(comparisons),"loss_ledger":dollars(allocations)},[
        controls("VC-04",pilot,["setting"]),controls("VC-04-trace",trace,["setting","scenario"])]


def threshold(expense,value):
    return -(-expense//value) if value else -1


def cash(years,outlay,unit,cap,rate,conversion,cost,lag):
    if (len(years)!=5 or set(years)-{0,1} or min(rate,cost,conversion)<0 or
            conversion>100 or lag not in (0,1) or min(outlay,unit,cap)<=0):
        raise ValueError("Invalid profile")
    factor = F(100,100+rate)
    flows = []
    for t in range(7):
        expense = outlay*(t==0)+cost*(t<5 and years[t])
        earned = t-lag
        value = F(unit*conversion,100) if 1<=earned<=5 and years[earned-1] else F(0)
        flows.append(dict(time=t,expense_usd=expense,receipt_unit=value,expense_pv=expense*factor**t,
                          receipt_pv_unit=value*factor**t))
    expense = sum(r["expense_pv"] for r in flows)
    per = sum(r["receipt_pv_unit"] for r in flows[:6])
    later = flows[6]["receipt_pv_unit"]
    n,k = threshold(expense,per),threshold(expense,per+later)
    net = lambda count:f"{float(count*per-expense):.2f}"
    result = dict(annual_needed=n,total_needed=n*sum(years) if n>=0 else -1,
                  within_limit=int(0<=n<=cap),net_at_40_usd=net(40),net_at_cap_usd=net(cap),
                  expense_pv_usd=f"{float(expense):.2f}",receipt_per_annual_count_usd=f"{float(per):.6f}",
                  after_cutoff_pv_at_cap_usd=f"{float(later*cap):.2f}",
                  all_receipts_needed=k,all_receipts_feasible=int(0<=k<=cap))
    for r in flows:
        r.update(receipt_at_cap_usd=r["receipt_unit"]*cap)
    return result,flows,expense,per


def program():
    a, = inputs("VC-05","assumptions")
    if int(a["horizon_years"])!=5:
        raise ValueError("Unknown horizon")
    cap = int(a["capacity_per_year"])
    pilot,trace,rows,books,adjacent = [],[],[],[],[]
    for row,rate,pct,cost,lag in itertools.product(inputs("VC-05","profiles"),(0,5,10),(100,50,0),(0,1000,2000),(0,1)):
        years = [int(row["y"+str(y)]) for y in range(1,6)]
        name = row["profile"]
        keys = dict(profile=name,discount_pct=rate,conversion_pct=pct,annual_cost_usd=cost,lag_years=lag)
        result,flows,pv,unit = cash(years,int(a["outlay_usd"]),int(a["visit_usd"]),cap,rate,pct,cost,lag)
        rows.append(dict(**keys,**result))
        for event in flows:
            books.append(dict(**keys,**{k:(f"{float(v):.8f}" if isinstance(v,F) else v) for k,v in event.items()}))
        n = result["annual_needed"]
        for count in sorted({0,20,40,60,cap}|({n-1,n} if n>0 else set())):
            x = dict(annual=count,active_years=sum(years),total=count*sum(years),
                     net_usd=f"{float(count*unit-pv):.2f}",covered=int(count*unit>=pv),within_capacity=int(count<=cap))
            adjacent.append(dict(**keys,**x))
            if cost==lag==0:
                trace.append(dict(setting=f"{name} rate {rate}% cash {pct}%",**x))
        if cost==lag==0:
            pilot.append(dict(setting=f"{name} rate {rate}% cash {pct}%",**result))
    return {"VC-05":rows,"discounted_ledger":books,"threshold_checks":adjacent},[
        controls("VC-05",pilot,["setting"]),controls("VC-05-trace",trace,["setting","annual"])]


def plot(title,subtitle,series,ticks,xlabel,ylabel):
    """Standalone plots with the same padded axes for all lines in one chart."""
    colors = ("#164b78","#bd532b","#057465")
    dashes = ("none","10 5","3 4")
    xlo,xhi = min(ticks),max(ticks)
    values = [v for _,points in series for k,v in points]
    step = 25000 if max(values)>100000 else 5000
    ymin = step*(min(0,min(values))//step)
    ymax = step*(int(max(values))//step+1)
    x = lambda v:106+(v-xlo)*812/(xhi-xlo)
    y = lambda v:463-322*(v-ymin)/(ymax-ymin)
    def text(a,b,t,n=15,anchor="start",color="#183851"):
        return f'<text x="{a:.2f}" y="{b:.2f}" font-size="{n}" text-anchor="{anchor}" fill="{color}">{t}</text>'
    body = ['<svg xmlns="http://www.w3.org/2000/svg" width="980" height="555" viewBox="0 0 980 555" role="img">',
            f'<title>{title}</title>',f'<desc>{subtitle}</desc>','<rect width="980" height="555" fill="white"/>',
            '<g font-family="Arial,sans-serif">',text(30,35,title,24),text(30,63,subtitle),text(30,127,ylabel)]
    for v in range(int(ymin),int(ymax+1),step):
        color = "#66808d" if v==0 else "#d5e1e5"
        body.extend([f'<path d="M106 {y(v):.2f}h812" stroke="{color}"/>',text(90,y(v)+5,f"{v:,.0f}",14,"end")])
    for v in ticks:
        body.append(text(x(v),491,str(v),14,"middle"))
    for i,(label,points) in enumerate(series):
        style = f'stroke="{colors[i]}" stroke-width="3" stroke-dasharray="{dashes[i]}"'
        pts = " ".join(f"{x(k):.2f},{y(v):.2f}" for k,v in points)
        body.extend([f'<polyline points="{pts}" {style} fill="none"/>',
                     f'<path d="M{36+i*305} 92h32" {style}/>',text(78+i*305,97,label,15)])
        if len(points)<=20:
            body.extend(f'<circle cx="{x(k):.2f}" cy="{y(v):.2f}" r="2.4" fill="{colors[i]}"/>' for k,v in points)
    body.extend([text(512,528,xlabel,16,"middle"),"</g></svg>"])
    return "\n".join(body)+"\n"


def charts(data):
    loss,curve = [],[]
    for cap,label in (("none","Unlimited"),(100000,"$100,000 insurer limit"),(75000,"$75,000 insurer limit")):
        points = sorted(float(r["provider_usd"]) for r in data["loss_ledger"] if
                        (r["lower_usd"],r["middle_pct"],r["tail_pct"],r["insurer_limit_usd"],r["credit_usd"])
                        ==(90000,20,20,cap,0))
        loss.append((label,list(enumerate(points,1))))
    for lag,cost,title in ((0,0,"Same year, no annual fee"),(1,0,"One year later, no fee"),(1,1000,"One year later, $1,000 fee")):
        records = [r for r in data["discounted_ledger"] if (r["profile"],r["discount_pct"],r["conversion_pct"],
                   r["annual_cost_usd"],r["lag_years"])==("full",5,100,cost,lag) and r["time"]<=5]
        line = [(n,sum(n*float(r["receipt_pv_unit"])-float(r["expense_pv"]) for r in records)) for n in range(81)]
        curve.append((title,line))
    return {"risk":plot("Who absorbs the largest annual losses?",
                        "20 equally weighted examples. Corridor $90,000–$150,000. Provider shares 20% in both upper bands. Zero credit.",
                        loss,(1,5,10,15,18,20),"Provider burden ordered from lowest to highest","Provider dollars"),
            "break_even":plot("Which cash flows arrive within five years?",
                              "Full activity profile. Five percent discount. Full conversion. Zero on the vertical scale means cost recovery.",
                              curve,(0,10,20,30,40,50,60,70,80),"Hypothetical visits avoided per active year","Net present dollars through year five")}


def main(out):
    verify()
    tables,checks = {},[]
    for engine in (workflow,loss_terms,program):
        data,control=engine()
        tables.update(data)
        checks.extend(control)
    tables["controls"] = checks
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",newline="") as f:
            w = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    for name,svg in charts(tables).items():
        (out/(name+".svg")).write_text(svg)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"results")
