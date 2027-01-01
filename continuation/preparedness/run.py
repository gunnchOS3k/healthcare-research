"""Fictional inventory comparisons."""
import argparse,csv,hashlib
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(key,file,*columns):
    with (ROOT/key/"inputs"/(file+".csv")).open() as f: data=list(csv.DictReader(f))
    mapping={tuple(r[k] for k in columns):r for r in data}
    require(data and len(mapping)==len(data),"key")
    return mapping

def nums(rows,skip):
    return [{k:(v if k==skip else int(v)) for k,v in r.items()} for r in rows.values()]

from fractions import Fraction

def district():
    rows=nums(read("CP-05","areas","area"),"area")
    summary,trace=[],[]
    demand=[r["need"] for r in rows]
    require(min(demand)>0,"demand")
    for fee in (1,2):
        plans=[]
        for deliveries in product(*(range(n+1) for n in demand)):
            gaps=[n-k for n,k in zip(demand,deliveries)]
            spend=sum(k*r["cost"]+r["fixed"]*(fee if r["area"]=="East" else 1) for k,r in zip(deliveries,rows) if k)
            if spend<=150:
                ratio=max(Fraction(g,n) for g,n in zip(gaps,demand))
                plans.append((max(gaps),ratio,-sum(deliveries),spend,deliveries))
        for budget,target in product((45,95,150),("gap","ratio","volume")):
            name=f"East x{fee} cap {budget} {target}"
            i=("gap","ratio","volume").index(target)
            worst,frac,total,spent,plan=min((p for p in plans if p[3]<=budget),
                                  key=lambda p:(p[i],p[2],p[0],p[3],p[4]))
            summary.append(dict(setting=name,largest_gap=worst,worst_fraction=round(float(frac),6),served=-total,spent=spent))
            for r,k in zip(rows,plan):
                trace.append(dict(setting=name,area=r["area"],x=r["x"],y=r["y"],kits=k,gap=r["need"]-k))
    return summary,trace

def dispatch(available,dist,t):
    require(len(available)==len(dist)>0 and min(dist)>0,"travel")
    return min(range(len(dist)),key=lambda j:(max(t,available[j]),dist[j],j))

def stations():
    travel=read("OR-04","travel","base")
    calls=list(read("OR-04","calls","id").values())
    summary,trace=[],[]
    for bases,mult,order in product((("Hub","Hub"),("North","South"),("North","Hub")),(1,2),(1,-1)):
        name=f"{'+'.join(bases)} x{mult} order {order}"
        free=[0,0]
        by_zone={z:[] for z in "NCS"}
        waits=0
        for r in sorted(calls,key=lambda r:(int(r["minute"]),order*int(r["id"]))):
            z=r["zone"]
            t=int(r["minute"])
            times=[int(travel[b,][z])*mult for b in bases]
            j=dispatch(free,times,t)
            start=max(t,free[j])
            drive=times[j]
            free[j]=start+2*drive+int(r["stop"])
            response=start+drive-t
            waits+=start-t
            by_zone[z].append(response)
            trace.append(dict(setting=name,**r,token=j+1,base=bases[j],depart=start,arrive=start+drive,returned=free[j],response=response))
        values=sorted(sum(by_zone.values(),[]))
        means={z:round(sum(v)/len(v),4) for z,v in by_zone.items()}
        summary.append(dict(setting=name,worst_mean_min=max(means.values()),**means,
                       p90=values[(9*len(values)-1)//10],peak=max(values),queued_min=waits))
    return summary,trace

def schedule(rows,block,trip,mode):
    free=dict(A=0,B=block)
    vehicle=0
    log=[]
    for r in rows:
        origin=r["site"]
        t=r["hour"]
        chosen=origin
        start=max(free[origin],t)
        depart=max(t,vehicle)
        remote=max(free["B"],depart+trip)
        if origin=="A" and mode!="local" and remote<start:
            chosen="B"
            start=remote
            if mode=="single":vehicle=depart+2*trip
        free[chosen]=start+r["duration"]
        log.append(dict(**r,destination=chosen,left=depart if chosen!=origin else "",
                        start=start,finish=free[chosen],wait=start-t))
    return log

def hospitals():
    rows=nums(read("OR-05","requests","request"),"site")
    rows.sort(key=lambda r:(r["hour"],r["request"]))
    summary,trace=[],[]
    for block,trip,mode in product((0,4),(1,2,4,7),("local","simultaneous","single")):
        name=f"block {block} trip {trip} {mode}"
        log=schedule(rows,block,trip,mode)
        if mode=="local":local=log
        total=sum(r["wait"] for r in log)
        shift=sum(r["wait"]-base["wait"] for r,base in zip(log,local) if r["site"]=="B")
        summary.append(dict(setting=name,saved_h=sum(x["wait"] for x in local)-total,wait_h=total,
                           shifted_B_h=shift,transfers=sum(r["site"]!=r["destination"] for r in log),
                           longest_h=max(x["wait"] for x in log)))
        trace.extend(dict(setting=name,**r) for r in log)
    return summary,trace

def build(out):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)
    out.mkdir(parents=True,exist_ok=False)
    for project,fn in (("CP-05",district),("OR-04",stations),("OR-05",hospitals)):
        main,trace=fn()
        require(len(set(r["setting"] for r in main))==len(main),"duplicate")
        for tag,rows in (("",main),("-trace",trace)):
            with (out/(project+tag+".csv")).open("w",newline="") as f:
                w=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
        print(project,len(main),len(trace))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    build(p.parse_args().folder)
