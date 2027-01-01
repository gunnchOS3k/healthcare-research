"""Three separate fictional administrative comparisons. Standard Python only."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import product,permutations
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SRC=ROOT/"../../preparedness"
INPUTS=[f"{key}/inputs/{name}.csv" for key,name in
        [("CP-05","areas"),("OR-04","travel"),("OR-04","calls"),("OR-05","requests")]]
LIMITS=(45,95,150)
STATIONS=(("Hub","Hub"),("North","South"),("North","Hub"))
TRIPS=(1,2,4,7)


def verify():
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        h,name=line.split("  ",1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=h:
            raise ValueError(f"Changed input: {name}")


def read(path):
    with path.open(newline="") as f:
        return list(csv.reader(f))[1:]


def number(x):
    return round(float(x),6) if isinstance(x,Fraction) else x


def save(out,name,labels,rows):
    with (out/(name+".csv")).open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(labels.split())
        for row in rows:
            if len(row)!=len(labels.split()):
                raise ValueError((name,row))
            w.writerow([number(v) for v in row])


def compare(name,pair):
    checks=[]
    for suffix,table in zip(("","-trace"),pair):
        filename=name+suffix+".csv"
        old=read(SRC/"results"/filename)
        if len(old)!=len(table):
            raise ValueError(filename)
        for line,(r,s) in enumerate(zip(old,table),2):
            if len(r)!=len(s):
                raise ValueError((filename,line))
            for a,b in zip(r,s):
                if (a!=b if isinstance(b,str) else Decimal(a)!=Decimal(str(number(b)))):
                    raise ValueError((filename,line,a,b))
        checks.append([filename,len(table),0])
    return checks


def inputs():
    areas=[(a,*map(int,r)) for a,*r in read(SRC/INPUTS[0])]
    travel={b:dict(zip("NCS",map(int,r))) for b,*r in read(SRC/INPUTS[1])}
    calls={int(i):(int(t),z,int(stop)) for i,t,z,stop in read(SRC/INPUTS[2])}
    jobs=sorted([(int(i),s,int(t),int(d)) for i,s,t,d in read(SRC/INPUTS[3])],
                key=lambda j:(j[2],j[0]))
    return areas,travel,calls,jobs


def plans(areas,fee,reserve,surge):
    # Only the affected district changes. Maxima across distinct shocks can
    # therefore be computed one district at a time.
    lookup=[]
    for a,x,y,n,p,f in areas:
        options=[]
        for k in range(n+1):
            cost=p*k+(f*(fee if a=="East" else 1) if k else 0)
            more=reserve if k else 0
            gap=n-k+surge-more
            options.append((cost,gap,Fraction(gap,n+surge)))
        lookup.append(options)
    for vector in product(*(range(len(t)) for t in lookup)):
        values=[table[k] for table,k in zip(lookup,vector)]
        usd=sum(t[0] for t in values)+reserve*5
        if usd>max(LIMITS):
            continue
        gap=max(t[1] for t in values)
        # Check ordinary shares as well when reserve coverage is high.
        ratio=max(t[2] for t in values)
        if reserve:
            ratio=max(ratio,max(Fraction(area[3]-k,area[3]) for area,k in zip(areas,vector)))
        yield gap,ratio,-sum(vector),usd,vector


def best(options,objective):
    i={"gap":0,"ratio":1,"volume":2}[objective]
    return min(options,key=lambda r:(r[i],r[2],r[0],r[3],r[4]))


def prior_cp(areas):
    main,log=[],[]
    for fee in (1,2):
        options=list(plans(areas,fee,0,0))
        for cap,obj in product(LIMITS,("gap","ratio","volume")):
            key=f"East x{fee} cap {cap} {obj}"
            gap,ratio,neg,spent,v=best([p for p in options if p[3]<=cap],obj)
            main.append([key,gap,ratio,-neg,spent])
            log.extend([key,a,x,y,k,n-k] for (a,x,y,n,_,_),k in zip(areas,v))
    return main,log


def allocate(out,areas):
    summary,ledger=[],[]
    for fee,reserve in product((1,2),(0,2,4)):
        choices=list(plans(areas,fee,reserve,4))
        for cap,obj in product(LIMITS,("gap","ratio")):
            key=[cap,fee,reserve,obj]
            available=[p for p in choices if p[3]<=cap]
            gap,ratio,neg,spent,v=best(available,obj)
            base=max(a[3]-k for a,k in zip(areas,v))
            summary.append(key+[*v,spent,-neg,base,gap,ratio,v.count(0),len(available)])
            for shock in ("none",*(a[0] for a in areas)):
                used=sum(reserve for a,k in zip(areas,v) if a[0]==shock and k)
                for (a,x,y,n,p,f),k in zip(areas,v):
                    need=n+4*(shock==a)
                    add=used if a==shock else 0
                    remaining=need-k-add
                    ledger.append(key+[shock,a,x,y,need,k,add,k+add,remaining,Fraction(remaining,need),reserve-used])
    keys="cap east_fee reserve objective "
    save(out,"CP-05",keys+"West North East South spent ordinary_served ordinary_gap worst_gap worst_fraction unopened feasible",summary)
    save(out,"areas",keys+"surge area x y need ordinary released served gap unmet_fraction unused_state",ledger)
    draw_areas(out,ledger)


def batches(calls,width):
    grouped=defaultdict(list)
    for i,(t,_,_) in calls.items():
        release=math.ceil(t/width)*width if width else t
        grouped[release].append(i)
    for batch in product(*(permutations(sorted(grouped[r])) for r in sorted(grouped))):
        yield tuple(i for group in batch for i in group)


def response(calls,travel,bases,mult,width,seq):
    free=[0,0]
    rows=[]
    zones={z:[] for z in "NCS"}
    for i in seq:
        t,z,stop=calls[i]
        released=((t+width-1)//width)*width if width else t
        leave,drive,k=min((max(avail,released),mult*travel[bases[j]][z],j)
                          for j,avail in enumerate(free))
        arrive=leave+drive
        free[k]=arrive+stop+drive
        elapsed=arrive-t
        zones[z].append(elapsed)
        rows.append([i,t,z,stop,k+1,bases[k],leave,arrive,free[k],elapsed,released,released-t,leave-released,drive])
    means=[Fraction(sum(values),len(values)) for values in zones.values()]
    times=sorted(r[9] for r in rows)
    stats=[max(means),*means,times[math.ceil(.9*len(times))-1],max(times),
           sum(r[12] for r in rows),sum(r[11] for r in rows)]
    return stats,rows


def prior_or4(calls,travel):
    main,log=[],[]
    for bases,mult,sign in product(STATIONS,(1,2),(1,-1)):
        seq=sorted(calls,key=lambda i:(calls[i][0],i*sign))
        key=f"{'+'.join(bases)} x{mult} order {sign}"
        stats,rows=response(calls,travel,bases,mult,0,seq)
        main.append([key,*[round(float(v),4) for v in stats[:4]],*stats[4:7]])
        log.extend([key,*r[:10]] for r in rows)
    return main,log


def coverage(out,travel,calls):
    summary,orders,trace=[],[],[]
    for bases,mult,width in product(STATIONS,(1,2),(0,10,20)):
        key=["+".join(bases),mult,width]
        states=[]
        for seq in batches(calls,width):
            uid="-".join(map(str,seq))
            stats,rows=response(calls,travel,bases,mult,width,seq)
            states.append((stats,seq,uid))
            orders.append(key+[uid,*stats])
            trace.extend(key+[uid,*r] for r in rows)
        worst,_,witness=min(states,key=lambda s:(-s[0][0],s[1]))
        values=list(zip(*(s[0] for s in states)))
        summary.append(key+[len(states),min(values[0]),worst[0],max(values[5]),max(values[4]),
                            worst[7],min(values[6]),max(values[6]),witness,*worst[1:4]])
    keys="bases drive_x batch_min "
    save(out,"OR-04",keys+"orders min_worst_mean max_worst_mean peak_min max_p90_min hold_min min_queue max_queue witness witness_N witness_C witness_S",summary)
    save(out,"orders",keys+"sequence worst_mean N C S p90_min peak_min queue_min hold_min",orders)
    save(out,"responses",keys+"sequence id minute zone stop token base depart arrive returned response released hold queue drive",trace)
    draw_coverage(out,travel,summary)


def network(jobs,block,trip,lag,mode):
    free={"A":0,"B":block}
    messages=[(0,block)]
    vehicle=0
    log=[]
    for i,site,t,duration in jobs:
        local=max(t,free[site])
        start=local
        dest=site
        left=shown=forecast=real=""
        veto=check=non_gain=0
        if site=="A":
            shown=max(finish for release,finish in messages if release<=t)
            depart=max(vehicle,t)
            forecast=max(shown,depart+trip)
            real=max(free["B"],depart+trip)
            if mode!="local" and forecast<local:
                check=int(mode=="check")
                veto=int(check and real>=local)
                if not veto:
                    left=depart
                    dest="B"
                    start=real
                    non_gain=int(real>=local)
                    if mode!="simultaneous":
                        vehicle=left+2*trip
        finish=start+duration
        free[dest]=finish
        if dest=="B":
            messages.append((t+(lag if site=="B" else 0),finish))
        log.append([i,site,t,duration,dest,left,start,finish,start-t,local,shown,forecast,real,
                    check,veto,non_gain,trip if dest!=site else 0])
    return log


def report(log,base):
    a,b=[sum(r[8] for r in log if r[1]==site) for site in "AB"]
    original=[sum(r[8] for r in base if r[1]==site) for site in "AB"]
    return [sum(original)-a-b,a+b,b-original[1],sum(r[1]!=r[4] for r in log),max(r[8] for r in log),
            a,b,a-original[0],sum(r[16] for r in log),sum(r[13] for r in log),
            sum(r[14] for r in log),sum(r[15] for r in log)]


def prior_or5(jobs):
    main,log=[],[]
    for block,trip,mode in product((0,4),TRIPS,("local","simultaneous","single")):
        key=f"block {block} trip {trip} {mode}"
        rows=network(jobs,block,trip,0,mode)
        if mode=="local":
            reference=rows
        main.append([key,*report(rows,reference)[:5]])
        log.extend([key,*r[:9]] for r in rows)
    return main,log


def transfers(out,jobs):
    summary,ledger=[],[]
    for block,trip,lag in product((0,4),TRIPS,(0,2,6)):
        reference=network(jobs,block,trip,lag,"local")
        for mode in ("local","report","check"):
            key=[block,trip,lag,mode]
            rows=network(jobs,block,trip,lag,mode)
            summary.append(key+report(rows,reference))
            ledger.extend(key+r for r in rows)
    keys="opening_h trip_h lag_h rule "
    save(out,"OR-05",keys+"saved_h total_h shifted_B_h transfers max_wait_h A_wait_h B_wait_h shifted_A_h outbound_h checks vetoes non_gain",summary)
    save(out,"slots",keys+"id origin hour duration destination departed start finish wait current_local report_h predicted actual_remote checked veto non_gain outbound_h",ledger)
    draw_network(out,summary)


def sheet(title,subtitle,height):
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {height}" font-family="sans-serif">',
           f'<title>{title}</title><rect width="1000" height="{height}" fill="#f4f7fa"/>']
    def text(x,y,string,font=16,color="#14334a",anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{font}" fill="{color}" text-anchor="{anchor}">{string}</text>')
    def box(x,y,w,h,fill,r=6):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')
    def export(path):
        path.write_text("\n".join(parts+["</svg>",""]))
    text(26,39,title,26)
    text(26,70,subtitle)
    return text,box,export


def draw_areas(out,ledger):
    text,box,export=sheet("What reaches each area after East requests four more kits?",
                          "95 budget units · ordinary opening fees · minimize largest unmet count · fictional grid",508)
    for i,reserve in enumerate((0,4)):
        left=20+488*i
        box(left,95,470,335,"white")
        text(left+235,129,f"{reserve} kits reserved",20,anchor="middle")
        for row in ledger:
            if row[:5]!=[95,1,reserve,"gap","East"]:
                continue
            _,_,_,_,_,area,x,y,need,ordinary,add,served,gap,ratio,unused=row
            xx,yy=left+15+x*148,150+90*(2-y)
            box(xx,yy,142,80,"#fce6d1" if area=="East" else "#dcebed")
            text(xx+71,yy+23,area,17,anchor="middle")
            text(xx+71,yy+47,f"{served} of {need} served",15,anchor="middle")
            text(xx+71,yy+68,f"{gap} unmet",15,anchor="middle")
    text(25,466,"The highlighted area has the extra demand. Counts include any eligible reserve release.")
    text(25,489,"Positions follow x east and y north. The diagram has no real geography.",14)
    export(out/"distribution.svg")


def draw_coverage(out,travel,summary):
    text,box,export=sheet("Travel map and simulated response envelope",
                          "Ordinary travel · fictional zones · no distance scale · nine calls per ordering",464)
    box(23,96,413,299,"white")
    box(452,96,524,299,"white")
    text(44,133,"One-way minutes to each zone",20)
    text(475,133,"Highest zone mean across orders (min)",20)
    for j,z in enumerate("NCS"):
        text(195+88*j,178,z,17,anchor="middle")
    for j,w in enumerate((0,10,20)):
        text(690+107*j,178,"Exact" if not w else f"{w} min",17,anchor="middle")
    for i,(base,values) in enumerate(travel.items()):
        y=194+i*60
        text(44,y+31,base,17)
        text(475,y+31," + ".join(STATIONS[i]),16)
        for j,d in enumerate(values.values()):
            box(157+j*88,y,76,48,"#c6ede5" if d<5 else "#dcebed" if d<=8 else "#fce6d1")
            text(195+j*88,y+31,d,18,anchor="middle")
        for j,w in enumerate((0,10,20)):
            r=next(r for r in summary if r[:3]==["+".join(STATIONS[i]),1,w])
            box(642+j*107,y,96,48,"#e7eef6")
            text(690+j*107,y+31,f"{float(r[5]):.2f}",18,anchor="middle")
    text(26,433,"The release interval changes which requests compete together. Station rows at right use two tokens.")
    export(out/"coverage.svg")


def draw_network(out,summary):
    text,box,export=sheet("Where does the wait go?",
                          "B opens at hour zero · six-hour reporting lag · one vehicle · ten fictional requests",536)
    box(22,94,956,367,"white")
    for i,label in enumerate(("Trip","Rule","A wait","B wait","Total","Saved","Moves","Vetoed")):
        text(76+119*i,131,label,16,anchor="middle")
    for idx,(trip,mode) in enumerate(product(TRIPS,("report","check"))):
        row=next(r for r in summary if r[:4]==[0,trip,6,mode])
        y=143+38*idx
        box(35,y,930,35,"#eaf2f5" if mode=="report" else "#e1f4ec",2)
        for i,value in enumerate((trip,mode,row[9],row[10],row[5],row[4],row[7],row[14])):
            color="#a5342b" if i==5 and value<0 else "#14334a"
            text(76+i*119,y+24,value,16,color,"middle")
    base=next(r for r in summary if r[:4]==[0,1,6,"local"])
    text(27,496,f"Local only · A {base[9]} h + B {base[10]} h = {base[5]} h. Negative savings mean longer waits. Moves and vetoes are counts.")
    text(27,519,"Trip is one-way hours. Each wait includes transport. The check costs zero time in this model.",14)
    export(out/"network.svg")


def run(out):
    verify()
    areas,travel,calls,jobs=inputs()
    checks=compare("CP-05",prior_cp(areas))+compare("OR-04",prior_or4(calls,travel))+compare("OR-05",prior_or5(jobs))
    out.mkdir()
    save(out,"controls","file matched_rows mismatches",checks)
    allocate(out,areas)
    coverage(out,travel,calls)
    transfers(out,jobs)


if __name__=="__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
