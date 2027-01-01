"""Offline administrative comparison. Only frozen, fictional inputs are accepted."""
import csv
import hashlib
import math
import statistics as st
import sys
from collections import Counter
from decimal import Decimal
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAC = ROOT / "../../facility"
SUP = ROOT / "../../supplies"
INPUTS = {f"{key}/inputs/{name}.csv": source / f"{key}/inputs/{name}.csv"
          for key, name, source in (("SC-05","packages",SUP),("FS-01","edges",FAC),
                                    ("FS-01","trips",FAC),("FS-05","weeks",FAC))}
BLOCKS = {9,10,25,26,41,42}
PERIODS = (4,1,2,8,13)


def verify():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        digest, name = line.split("  ",1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input changed: {name}")


def read(path):
    with path.open(newline="") as handle:
        return list(csv.reader(handle))[1:]


def rounded(value):
    return round(value,6) if isinstance(value,float) else value


def save(path, labels, rows):
    with path.open("x",newline="") as handle:
        writer = csv.writer(handle,lineterminator="\n")
        writer.writerow(labels.split())
        for row in rows:
            if len(row) != len(labels.split()):
                raise ValueError((path, row))
            writer.writerow(list(map(rounded,row)))


def check(path, rows):
    prior = read(path)
    if len(prior) != len(rows):
        raise ValueError(f"Row count mismatch: {path}")
    for i,(old,new) in enumerate(zip(prior,rows),2):
        if len(new)!=len(old):
            raise ValueError(path)
        for a,b in zip(old,new):
            if (a != b if isinstance(b,str) else Decimal(a) != Decimal(str(rounded(b)))):
                raise ValueError(f"{path.name} row {i}, expected {a}, found {b}")
    return [path.name,len(rows),0]


def packages():
    records=read(SUP/"SC-05/inputs/packages.csv")
    if "".join(r[0] for r in records)!="ABCDE":
        raise ValueError("Order required")
    return [tuple(map(int,r[1:])) for r in records]


def plans(rows, half=0, extra=0):
    base = sum((n+extra)*p for n,p,*_ in rows)
    mass = sum((n+extra)*g for n,_,_,g,*_ in rows)
    ranges = [range(min(n+extra,limit//(1+half))+1) for n,*_,limit in rows]
    for counts in product(*ranges):
        delta=sum(x*(q-p) for x,(_,p,q,*_) in zip(counts,rows))
        saved=sum(x*(g-h) for x,(_,_,_,g,h,_) in zip(counts,rows))
        yield mass-saved,base+delta,counts


def impacts(rows,plan,premium):
    grams,usd,counts=plan
    yield "none", grams, usd, 0
    for key,(_,p,q,g,h,_),x in zip("ABCDE",rows,counts):
        yield key, grams+x*(g-h), usd+x*(p+premium-q), x


def procurement(out):
    rows=packages()
    table, ledger=[],[]
    base_g,base_usd,_=next(plans(rows))
    for cap,half,premium in product((1400,1500,1800),(0,1),(0,35)):
        choices={"normal":[],"protected":[]}
        for plan in plans(rows,half):
            g,c,x=plan
            states=list(impacts(rows,plan,premium))
            if c<=cap:
                choices["normal"].append(((g,c,x),plan,states))
            if max(r[2] for r in states)<=cap:
                choices["protected"].append(((max(r[1] for r in states),g,c,x),plan,states))
        for rule,candidates in choices.items():
            key=[cap,half,premium,rule]
            if not candidates:
                table.append(key+[0,base_usd,base_g]+[-1]*10+[max(0,base_usd-cap),-1])
                continue
            _,(grams,usd,x),states=min(candidates)
            gaps=[]
            for name,g,c,affected in states:
                gap=max(0,c-cap)
                gaps.append((gap,affected if gap else 0))
                ledger.append(key+[name,affected,c,g,gap,int(gap==0)])
            table.append(key+[len(candidates),base_usd,base_g,*x,usd,grams,
                              max(r[2] for r in states),max(r[1] for r in states),
                              sum(gap>0 for gap,n in gaps),max(g for g,n in gaps),max(n for g,n in gaps)])
    fields="cap_usd half_limit premium_usd rule "
    save(out/"SC-05.csv",fields+"feasible standard_usd standard_g A B C D E normal_usd normal_g max_required_usd max_required_g breaches gap_usd exposed_lots",table)
    save(out/"substitutions.csv",fields+"loss replacement_lots required_usd required_g gap_usd funded",ledger)


def network():
    edges=read(FAC/"FS-01/inputs/edges.csv")
    trips=read(FAC/"FS-01/inputs/trips.csv")
    return edges,trips


def route(edges,layout,closed,start,end):
    # Enumerate simple paths. Positive lengths rule out shorter walks with cycles.
    stack=[(0,start)]
    paths=[]
    while stack:
        length,path=stack.pop()
        if path[-1]==end:
            paths.append((length,path))
            continue
        for a,b,kind,north,east in edges:
            if kind=="stairs" or a+b in closed or path[-1] not in (a,b):
                continue
            nxt=b if a==path[-1] else a
            if nxt not in path:
                stack.append((length+int(north if layout=="North" else east),path+nxt))
    return min(paths,default=(-1,"unavailable"))


def day(edges,trips,layout,mult,closed):
    rows=[]
    count=lost=total=longest=0
    for start,end,base in trips:
        volume=int(base)*(mult if start+end=="AF" else 1)
        length,path=route(edges,layout,closed,start,end)
        rows.append([start,end,volume,path,length])
        count+=volume
        if length<0:
            lost+=volume
        else:
            total+=length*volume
            longest=max(longest,length)
    return ([-1,count,lost,-1,-1] if lost else [total,count,0,total/count,longest]), rows


def access(out):
    edges,trips=network()
    corridors=[a+b for a,b,kind,*_ in edges if kind=="corridor"]
    summary,events,streams=[],[],[]
    for layout,mult,planned in product(("North","East"),(1,2),("none","BF","DH")):
        key=[layout,mult,planned]
        states=[]
        for extra in ["none",*corridors]:
            stats,paths=day(edges,trips,layout,mult,{planned,extra})
            states.append(stats)
            events.append(key+[extra,*stats])
            streams.extend(key+[extra,*row,row[-1]*row[2] if row[-1]>=0 else -1] for row in paths)
        fails=sum(r[2]>0 for r in states)
        summary.append(key+[states[0][1],states[0][0],fails,max(r[2] for r in states),
                            -1 if fails else max(r[0] for r in states),int(fails==0)])
    keys="layout af_multiplier planned "
    save(out/"FS-01.csv",keys+"trips planned_metres failed_states worst_disconnected worst_daily_metres all_connected",summary)
    save(out/"workdays.csv",keys+"additional daily_metres trips disconnected mean_metres longest_metres",events)
    save(out/"journeys.csv",keys+"additional origin destination trips path metres weighted_metres",streams)
    diagram(out,edges,trips)


def diagram(out,edges,trips):
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 505" font-family="sans-serif">',
         '<title>Testing a corridor closure with the connector or bridge already closed</title>',
         '<rect width="1040" height="505" fill="#f3f6fa"/>']
    def label(x,y,s,size=16,color="#14374f",center=False):
        anchor="middle" if center else "start"
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{s}</text>')
    label(28,40,"Can a journey to D still be made?",27)
    label(28,69,"North layout · ordinary volume · C–D interrupted in both panels · edge labels in metres",17)
    for i,link in enumerate(("BF","DH")):
        left=25+510*i
        svg.append(f'<rect x="{left}" y="95" width="480" height="334" rx="14" fill="white"/>')
        label(left+20,130,"Planned work on "+link[0]+"–"+link[1],21)
        stats,paths=day(edges,trips,"North",1,{link,"CD"})
        path=next(r for r in paths if r[0]+r[1]=="AD")
        def point(node):
            j=ord(node)-65
            return left+51+126*(j%4),184+134*(j//4)
        for a,b,kind,d,_ in edges:
            if kind=="stairs":
                continue
            x,y=point(a)
            u,v=point(b)
            down=a+b in {link,"CD"}
            used=path[-1]>=0 and (a+b in path[3] or b+a in path[3])
            color="#ae302e" if down else "#00756b" if used else "#8fa1b3"
            dash='stroke-dasharray="7 6"' if down else ''
            svg.append(f'<path d="M{x} {y}L{u} {v}" stroke="{color}" stroke-width="{6 if used else 3}" {dash}/>')
            label((x+u)//2+(19 if x==u else 0),(y+v)//2+(-8 if x!=u else 5),"×" if down else d,16,"#ae302e" if down else "#14374f",True)
        for node in "ABCDEFGH":
            x,y=point(node)
            svg.append(f'<circle cx="{x}" cy="{y}" r="17" fill="#14374f"/>')
            label(x,y+6,node,16,"white",True)
        label(left+18,379,"A to D   "+(f"{path[3]}   ·   {path[-1]} m" if path[-1]>=0 else "unavailable"),19)
        label(left+18,405,f"{stats[2]} of {stats[1]} daily journeys disconnected")
    label(28,467,"Green shows a shortest A–D path. Dashed red means closed. Stairs excluded. Fictional topology, drawn without scale.")
    (out/"routing.svg").write_text("\n".join(svg+["</svg>",""]))


def draws():
    rows=[tuple(map(int,r)) for r in read(FAC/"FS-05/inputs/weeks.csv")]
    if [(n,w) for n,w,d,h in rows]!=list(product(range(1,201),range(1,53))):
        raise ValueError("Missing or repeated calendar key")
    return [rows[start:start+52] for start in range(0,len(rows),52)]


def calendar(interval,mode):
    blocked=BLOCKS if mode!="clear" else set()
    due=set(range(1,53,interval))
    arrivals=Counter()
    for week in sorted(due):
        if week in blocked and mode=="skip":
            continue
        while week in blocked:
            week+=1
        arrivals[week]+=1
    last=0
    for week in range(1,53):
        visit=int(arrivals[week]>0)
        if visit:
            last=week
        yield (week,int(week in due),int(week in blocked),visit,
               int(visit and week not in due),max(0,arrivals[week]-1),week-last)


def evaluate(panel,cal,slope,rate):
    annual,example=[],[]
    for year in panel:
        repairs=repair_h=visits=0
        for (n,w,draw,duration),schedule in zip(year,cal):
            week,due,blocked,visit,recovered,merged,age=schedule
            limit=1+age*slope
            if week!=w or limit>100:
                raise ValueError("Panel or threshold mismatch")
            fail=int(draw<=limit)
            visits+=visit
            repairs+=fail
            repair_h+=fail*duration
            if n==1:
                hours=2*visit+duration*fail
                fee=150*visit+400*fail
                example.append([*schedule,draw,limit,fail,fail*duration,hours,fee,fee+rate*hours])
        hours=2*visits+repair_h
        fees=150*visits+400*repairs
        annual.append([visits,repairs,hours,fees,fees+rate*hours])
    return annual,example


def bounds(values):
    mid=st.mean(values)
    span=1.96*st.stdev(values)/math.sqrt(len(values))
    return [mid,mid-span,mid+span]


def cost_choice(rows,index):
    selected=min(rows,key=lambda r:(r[index],r[0]))
    return [[*r[1:],int(r==selected)] for r in rows]


def maintenance(out,panel):
    summary,yearly,samples=[],[],[]
    for slope,rate in product((2,5),(75,0)):
        reference={}
        for mode in ("clear","skip","defer"):
            block=[]
            for interval in PERIODS:
                key=[interval,slope,rate,mode]
                cal=list(calendar(interval,mode))
                records,first=evaluate(panel,cal,slope,rate)
                if mode=="clear":
                    reference[interval]=records
                delta=[a[-1]-b[-1] for a,b in zip(records,reference[interval])]
                yearly.extend(key+[n,*s,d] for n,(s,d) in enumerate(zip(records,delta),1))
                samples.extend(key+r for r in first)
                visits,failures,hours,fees,total=map(st.mean,zip(*records))
                block.append([interval,*key,total,fees,rate*hours,hours,2*visits,hours-2*visits,failures,
                              sum(x[1] for x in cal),sum(x[1]*x[2] for x in cal),sum(x[4] for x in cal),
                              sum(x[5] for x in cal),visits,max(x[-1] for x in cal),*bounds(delta)])
            summary.extend(cost_choice(block,5))
    fields="interval slope hourly_usd calendar "
    save(out/"FS-05.csv",fields+"mean_usd bills_usd downtime_usd lost_h planned_h repair_h repairs due blocked_due recovered merged inspections peak_age delta_usd lo hi preferred",summary)
    save(out/"years.csv",fields+"annual_draw inspections repairs lost_h bills_usd total_usd delta_usd",yearly)
    save(out/"calendar.csv",fields+"week due blocked visit recovered merged age draw limit repair repair_h lost_h bills_usd total_usd",samples)


def controls(panel):
    rows=packages()
    costs=[]
    for cap,half,extra in product((1500,1200,1800),(0,1),(0,1)):
        options=list(plans(rows,half,extra))
        feasible=[r for r in options if r[1]<=cap]
        g,c,x=min(feasible,default=(-1,-1,[-1]*5))
        costs.append([f"{cap}-{half}-{extra}",g,c,max(0,options[0][1]-cap),len(feasible),*x])
    report=[check(SUP/"results/SC-05.csv",costs)]
    stats,routes=[],[]
    for layout,closure,mult in product(("North","East"),range(3),(1,2)):
        key=f"{layout}-{closure}-{mult}"
        summary,paths=day(*network(),layout,mult,("BF","DH")[:closure])
        stats.append([key,*summary])
        routes.extend([key,*r] for r in paths)
    report.extend([check(FAC/"results/FS-01.csv",stats),check(FAC/"results/routes.csv",routes)])
    stats,years,calendar1=[],[],[]
    for slope,rate in product((2,5),(75,0)):
        block=[]
        for interval in PERIODS:
            key=f"{interval}-{slope}-{rate}"
            rows,example=evaluate(panel,list(calendar(interval,"clear")),slope,rate)
            if interval==4:
                reference=rows
            years.extend([key,i,*r] for i,r in enumerate(rows,1))
            calendar1.extend([key,r[0],r[6],r[3],r[9],*r[-3:]] for r in example)
            diff=[a[-1]-b[-1] for a,b in zip(rows,reference)]
            block.append([interval,key,*reversed(list(map(st.mean,zip(*rows)))),*bounds(diff)])
        stats.extend(cost_choice(block,2))
    report.extend([check(FAC/"results/FS-05.csv",stats),check(FAC/"results/annual.csv",years),
                   check(FAC/"results/first_calendar.csv",calendar1)])
    return report


def run(out):
    verify()
    panel=draws()
    report=controls(panel)
    out.mkdir()
    save(out/"controls.csv","file matched_rows mismatches",report)
    procurement(out)
    access(out)
    maintenance(out,panel)


if __name__=="__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
