"""Fixed administrative scenarios. All money is hypothetical."""
import csv, hashlib, argparse
from fractions import Fraction as F
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def require(ok,label):
    if not ok: raise ValueError(label)

def read(key,name,strings):
    with (ROOT/key/"inputs"/(name+".csv")).open(newline="") as f:
        rows=list(csv.DictReader(f))
    require(bool(rows),"no inputs")
    for r in rows:
        for k,v in r.items():
            require(v and (k in strings or v.isdigit()),(key,k))
            if k not in strings:r[k]=int(v)
    return rows

def save(out,name,data):
    with (out/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,list(data[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(data)

def process(case,repairs,mode,interval,precheck):
    require(mode in ("serial","parallel") and interval in (1,2,3),"bad review rule")
    require(precheck in ["none"]+[x["field"] for x in repairs],"unknown field")
    log=[]
    last=2
    for step in repairs:
        field=step["field"]
        require(case[field] in (0,1) and step["days"]>0,"repair input")
        if case[field] or precheck==field: continue
        start=2 if mode=="parallel" else last
        ready=start+step["days"]
        day=start
        while day<ready:
            day+=interval
            log.append(dict(field=field,started=start,ready=ready,day=day,closed=int(day>=ready)))
        last=max(last,day)
    return last,log

def requests():
    cases=read("VC-03","requests",{"case","channel"})
    steps=sorted(read("VC-03","repairs",{"field"}),key=lambda x:x["order"])
    require(len({r["case"] for r in cases})==len(cases)==10,"case keys")
    summary,trace,checks=[],[],[]
    for mode,interval in product(("serial","parallel"),range(1,4)):
        reference=None
        for field in ("none","owner","attachment","contact"):
            setting=f"{mode} every {interval}d prevent {field}"
            elapsed=reviews=rounds=paper=0
            for case in cases:
                end,log=process(case,steps,mode,interval,field)
                common=dict(setting=setting,case=case["case"],channel=case["channel"])
                days=len(set(r["day"] for r in log))
                trace.append(dict(**common,end_day=end,checks=len(log),rounds=days))
                checks.extend(dict(**common,**r) for r in log)
                elapsed+=end
                reviews+=len(log)
                rounds+=days
                paper+=end*(case["channel"]=="paper")
            if field=="none":reference=elapsed
            summary.append(dict(setting=setting,elapsed_case_days=elapsed,days_saved=reference-elapsed,
                        checks=reviews,repeat_rounds=rounds,paper_days=paper,portal_days=elapsed-paper))
    return summary,trace,checks

def split(x,low,upper,share,tail):
    require(0<=low<upper and x>=0 and 0<=share<=100 and 0<=tail<=100,"corridor")
    provider=min(x,low)+F(min(upper-low,max(0,x-low))*share,100)+F(max(0,x-upper)*tail,100)
    return provider,x-provider,100 if x<low else share if x<upper else tail

def contract():
    scenarios=read("VC-04","losses",{"scenario"})
    terms=read("VC-04","terms",set())
    summary,trace=[],[]
    require(len({r["scenario"] for r in scenarios})==len(scenarios)==20,"loss keys")
    for t,share,tail in product(terms,(0,20,50,100),(0,20)):
        lo,hi=t["lower_usd"],t["upper_usd"]
        setting=f"lower {lo} middle {share}% tail {tail}%"
        ps,ins=[],[]
        for row in scenarios:
            x=row["excess_usd"]
            p,i,next_pct=split(x,lo,hi,share,tail)
            require(p+i==x and p.denominator==i.denominator==1,"whole USD balance")
            ps.append(int(p))
            ins.append(int(i))
            trace.append(dict(setting=setting,**row,provider_usd=int(p),insurer_usd=int(i),provider_next_pct=next_pct))
        summary.append(dict(setting=setting,provider_mean_usd=sum(ps)/20,provider_p90_usd=sorted(ps)[17],
                      insurer_mean_usd=sum(ins)/20,provider_max_usd=max(ps),insurer_max_usd=max(ins)))
    return summary,trace

def threshold(cost,unit,pct,rate,years):
    require(cost>0 and unit>0 and pct in (0,50,100) and rate in (0,5,10) and
            len(years)==5 and set(years)<={0,1},"calendar")
    pv=sum(F(unit*pct,100)*F(100,100+rate)**y for y,a in enumerate(years,1) if a)
    if not pv: return None,0
    n=-(-cost//pv)
    require((n-1)*pv<cost<=n*pv,"integer threshold")
    return n,pv

def years():
    t,=read("VC-05","assumptions",set())
    calendars=read("VC-05","profiles",{"profile"})
    cost=t["outlay_usd"]
    cap=t["capacity_per_year"]
    summary,trace=[],[]
    money=lambda x:f"{float(x):.2f}"
    for c,rate,pct in product(calendars,(0,5,10),(100,50,0)):
        years=[c["y"+str(y)] for y in range(1,t["horizon_years"]+1)]
        setting=f"{c['profile']} rate {rate}% cash {pct}%"
        n,pv=threshold(cost,t["visit_usd"],pct,rate,years)
        net=lambda k:money(k*pv-cost)
        summary.append(dict(setting=setting,annual_needed=n or -1,total_needed=n*sum(years) if n else -1,
                    within_limit=int(n is not None and n<=cap),net_at_40_usd=net(40),net_at_cap_usd=net(cap)))
        for k in sorted({0,20,40,60,cap}|({n-1,n} if n else set())):
            trace.append(dict(setting=setting,annual=k,active_years=sum(years),total=k*sum(years),
                       net_usd=net(k),covered=int(k*pv>=cost),within_capacity=int(k<=cap)))
    return summary,trace

def chart(out,name,title,series,unit):
    # Scales chosen for the fixed fixture. Never silently clip a new value.
    pairs=list(zip(*series))
    names,colors,values=pairs
    xs=sorted({x for d in values for x in d})
    top=max(y for d in values for y in d.values())
    bottom=min(0,min(y for d in values for y in d.values()))
    sx=lambda x:100+600*x/max(xs)
    sy=lambda y:315-220*(y-bottom)/(top-bottom)
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 390" role="img">',
         f'<title>{title}</title><rect width="760" height="390" fill="white"/>',
         '<g font-family="Arial,sans-serif" fill="#15353e" font-size="14">',
         f'<text x="34" y="31" font-size="19" font-weight="bold">{title}</text>']
    for y in sorted({bottom,0,top/2,top}):
        b=sy(y)
        svg.append(f'<path d="M100 {b:.2f}h600" stroke="#abc1c9"/><text x="92" y="{b+5:.2f}" text-anchor="end">{y:,.0f}</text>')
    for x in (0,max(xs)/2,max(xs)):
        svg.append(f'<text text-anchor="middle" x="{sx(x)}" y="340">{x:,.0f}</text>')
    for j,(label,color,d) in enumerate(series):
        pts=" ".join(f"{sx(x):.2f},{sy(y):.2f}" for x,y in sorted(d.items()))
        dash=("none","7 5","3 5")[j]
        svg.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="3" fill="none" stroke-dasharray="{dash}"/>')
        svg.append(f'<path d="M{100+210*j} 61h30" stroke="{color}" stroke-dasharray="{dash}" stroke-width="3"/><text x="{136+210*j}" y="66">{label}</text>')
    svg.append(f'<text x="400" y="374" text-anchor="middle">{unit}</text></g></svg>')
    (out/name).write_text('\n'.join(svg)+'\n')

def build(out):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        digest,fi=line.split("  ",1)
        require(hashlib.sha256((ROOT/fi).read_bytes()).hexdigest()==digest,fi)
    out.mkdir(parents=True,exist_ok=False)
    for key,fn in (("VC-03",requests),("VC-04",contract),("VC-05",years)):
        summary,trace,*extra=fn()
        require(len({r["setting"] for r in summary})==len(summary),"duplicate settings")
        save(out,key,summary)
        save(out,key+"-trace",trace)
        if extra: save(out,"checks",extra[0])
        print(key,len(summary),len(trace),len(extra[0]) if extra else 0)
        if key=="VC-04":
            chart(out,"loss.svg","Synthetic allocation in USD  /  90,000 floor, 20% middle, 0% tail",
                  [(label,color,{r["excess_usd"]:r[col] for r in trace if r["setting"]=="lower 90000 middle 20% tail 0%"})
                   for label,color,col in (("Provider","#00736b","provider_usd"),("Insurer","#a14616","insurer_usd"))],
                   "Annual excess loss in USD")
        if key=="VC-05":
            chart(out,"threshold.svg","Five-year net USD  /  5% discount and full conversion",
                  [(profile,color,{r["annual"]:float(r["net_usd"]) for r in trace if r["within_capacity"] and
                        r["setting"]==f"{profile} rate 5% cash 100%"})
                   for profile,color in (("full","#00736b"),("delayed","#a14616"),("short","#445398"))],
                   "Hypothetical visits avoided per active year")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    build(p.parse_args().folder)
