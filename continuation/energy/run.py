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

def subsets(rows):
    for flags in product((0,1),repeat=len(rows)):
        yield [r for flag,r in zip(flags,rows) if flag]

def nums(rows,skip):
    return [{k:(v if k==skip else int(v)) for k,v in r.items()} for r in rows.values()]

def outage():
    jobs=nums(read("EX-02","services","job"),"job")
    paths=nums(read("EX-02","capacity","hour"),"")
    require([r["hour"] for r in paths]==list(range(1,7)),"hours")
    options={sum(r["id"] for r in group):(len(group),sum(r["points"] for r in group),sum(r["kW"] for r in group))
             for group in subsets(jobs)}
    require(len(options)==2**len(jobs),"mask collision")
    summary,trace=[],[]
    for path,budget,objective in product(("regular","heat"),(12,20,40),("hours","points")):
        name=f"{path} {budget}kWh {objective}"
        # At fixed cumulative energy retain best score and earliest tie-break tuple.
        states={0:(0,())}
        for row in paths:
            nxt={}
            for used,(score,seq) in states.items():
                for code,(count,pts,kw) in options.items():
                    total=used+kw
                    if kw>row[path] or total>budget:continue
                    entry=score-(pts if objective=="points" else count),seq+(code,)
                    if total not in nxt or entry<nxt[total]:nxt[total]=entry
            states=nxt
        _,energy,seq=min((s,u,ids) for u,(s,ids) in states.items())
        hours=pts=0
        for r,code in zip(paths,seq):
            count,val,kw=options[code]
            hours+=count
            pts+=val
            trace.append(dict(setting=name,hour=r["hour"],ceiling=r[path],kW=kw,mask=code,
                          services=" ".join(j["job"] for j in jobs if j["id"]&code),count=count,points=val))
        summary.append(dict(setting=name,service_hours=hours,total_points=pts,kWh=energy))
    return summary,trace

def allocate(gaps,limits,stock,mode):
    require(min(*gaps,*limits,stock)>=0,"negative units")
    issued=[0,0]
    for _ in range(stock):
        valid=[i for i in (0,1) if issued[i]<min(gaps[i],limits[i])]
        if not valid:break
        k=min(valid,key=lambda i:issued[i]-(gaps[i] if mode=="gap" else 0))
        issued[k]+=1
    return issued

def shock():
    rows=nums(read("EX-05","shocks","hour"),"")
    summary,trace=[],[]
    for mode,opening,stress in product(("equal","gap"),(0,12),("usual","delay","half-B")):
        name=f"{mode} {opening} {stress}"
        stock=opening
        a=b=peak=area=0
        for row in rows:
            h=row["hour"]
            a+=row["a"]
            b+=row["b"]
            stock+=row["delivery"]
            if stress=="delay":stock+=rows[1]["delivery"]*{2:-1,3:1}.get(h,0)
            x,y=allocate((a,b),(row["a_limit"],row["b_limit"]//(2 if stress=="half-B" else 1)),stock,mode)
            a-=x
            b-=y
            stock-=x+y
            peak=max(peak,a,b)
            area+=a+b
            trace.append(dict(setting=name,hour=h,to_A=x,to_B=y,gap_A=a,gap_B=b,stock=stock))
        summary.append(dict(setting=name,peak_gap=peak,kit_hours=area,final_A=a,final_B=b,unused=stock))
    return summary,trace

def active(r,t):
    return int(r["ordered"])<=t and (not r["canceled"] or int(r["canceled"])>t)

def meals():
    rows=list(read("FS-03","order_groups","day","group").values())
    summary,trace=[],[]
    for rate,t in product((1,2,3),(30,60,90)):
        name=f"{rate} per min at {t}"
        waste=late=made=0
        for day in sorted({r["day"] for r in rows}):
            each=[r for r in rows if r["day"]==day]
            count=lambda group:sum(int(r["count"]) for r in group)
            batch=[r for r in each if active(r,t)]
            final=count(r for r in each if active(r,180))
            kept=count(r for r in batch if active(r,180))
            n=count(batch)
            done=t+24+(n+rate-1)//rate
            lost=n-kept
            delayed=final if done>180 else final-kept
            waste+=lost
            late+=delayed
            made+=lost+final
            trace.append(dict(setting=name,day=day,batch=n,finish=done,final=final,discarded=lost,late=delayed))
        if t==30:baseline=late
        summary.append(dict(setting=name,discarded=waste,late=late,prepared=made,passes=int(late<=baseline)))
    return summary,trace

def lighting():
    jobs=nums(read("FS-04","lighting","area"),"area")
    summary,trace=[],[]
    for cap,g,e in product((3500,6500,9500),(1,2),(1,2)):
        name=f"{cap} garage/{g} entry/{e}"
        scores=[]
        for group in subsets(jobs):
            mask=sum(j["id"] for j in group)
            cost=sum(j["capital"] for j in group)
            wh=sum(j["lamps"]*(j["old_W"]-j["new_W"])*j["hours"]//{"entry":e,"garage":g}.get(j["area"],1) for j in group)
            scores.append((wh,cost,mask))
            trace.append(dict(setting=name,mask=mask,areas=" ".join(j["area"] for j in group),capital=cost,kWh=wh/1000,feasible=int(cost<=cap)))
        best,cost,mask=min((x for x in scores if x[1]<=cap),key=lambda x:(-x[0],x[1],x[2]))
        summary.append(dict(setting=name,kWh_saved=best/1000,capital=cost,mask=mask,avoided_cents=best*15/1000))
    return summary,trace

def build(out):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)
    out.mkdir(parents=True,exist_ok=False)
    for project,fn in (("EX-02",outage),("EX-05",shock),("FS-03",meals),("FS-04",lighting)):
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
