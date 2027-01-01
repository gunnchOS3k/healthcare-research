"""Private finite extensions. Read-only references and unique output directory."""
import csv, math, argparse, runpy, hashlib
from fractions import Fraction as F
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent
DATA=HERE.parents[2]/"projects"
def require(ok,label):
    if not ok: raise ValueError(label)
def rows(path):
    with (DATA/path).open() as f: return list(csv.DictReader(f))

def flow(width,job,shift):
    held={(i+shift)%60+1 for i in (*range(6),*range(30,36))}
    schedule=[(m*60,0,job,[]) for m in range(6,61,6)]
    for start in range(1,61,width):
        batch=list(range(start,start+width))
        schedule.append((batch[-1]*60,1,15+5*width+25*len(held.intersection(batch)),batch))
    free=used=0
    lag={}
    for ready,kind,duration,batch in sorted(schedule):
        free=max(ready,free)+duration
        used+=kind*duration
        lag.update({m:free-60*m for m in batch})
    require(len(lag)==60 and len(held)==12 and used==600+900//width,"labor")
    return used,lag,{m:lag[m] for m in held}

def workflow():
    baseline={(int(r["width_min"]),int(r["shift"])):r for r in rows("DH-01/results/sessions.csv")
              if (r["pattern"],r["threshold_pct"],r["setup_sec"])==("mixed","95","15")}
    for width,job in product((1,2,4),(0,120,240)):
        phases=[flow(width,job,s) for s in range(60)]
        if not job:
            for i,(used,lag,held) in enumerate(phases):
                ref=baseline[width,i]
                require(int(ref["work_sec"])==used and int(ref["held"])==len(held)
                        and int(ref["breaches"])==sum(v>180 for v in held.values())
                        and int(ref["worst_hold_sec"])==max(held.values())
                        and abs(float(ref["mean_lag_sec"])-sum(lag.values())/60)<=0.0000501,"baseline DH")
        for drift in (0,-1,1):
            actual=[sum(v>180 for v in held.values()) for _,_,held in phases]
            reported=sum(v-m*drift>180 for _,_,held in phases for m,v in held.items())
            yield dict(setting=f"batch{width} task{job}s drift{drift:+d}",review_sec=phases[0][0],
                       competing_sec=10*job,held_minutes=720,late_actual=sum(actual),late_reported=reported,
                       reporting_error=reported-sum(actual),low_per_shift=min(actual),high_per_shift=max(actual),
                       max_hold_sec=max(max(v.values()) for _,_,v in phases))

def predict(h):
    require(len(h)==63,"history length")
    total=sum(h[-7:])
    previous=sorted((abs(total-sum(h[j-7:j])),63-j,h[j]) for j in range(7,57,7))
    return dict(lag7=F(h[56]),mean7=F(total,7),weekday4=F(sum(h[35::7]),4),
                neighbors3=F(sum(y for _,_,y in previous[:3]),3))

def score(pairs):
    n=len(pairs)
    total=sum(y for y,_ in pairs)
    errors=[y-f for y,f in pairs]
    loss=sum(abs(e) for e in errors)
    short=sum(max(0,e) for e in errors)
    under=sum(e>0 for e in errors)
    return dict(days=n,actual=total,mae=loss/n,wape_pct=loss*100/total,under_days=under,
                under_pct=100*under/n,shortfall=short,shortfall_pct=short*100/total,bias=-sum(errors)/n)

def forecast():
    old=rows("AI-01/demand.csv")
    groups={"Meadow":"low","Harbor":"low","Central":"high","Market":"high"}
    baseline={(r["group"],r["model"]):r for r in rows("AI-01/results/summary.csv")}
    for path in ("original","low_step","high_pulse"):
        details=[]
        for name,g in groups.items():
            h=[int(r[name]) for r in old]
            train=h if path!="original" else h[:63]
            daymeans=[(sum(h[-28+i::7])+2)//4 for i in range(7)]
            for d in range(1,113 if path=="original" else 57):
                estimates=predict(train[-63:])
                y=h[d+62] if path=="original" else daymeans[(d-1)%7]
                if path=="low_step" and g=="low" and 15<=d<=28: y+=6
                if path=="high_pulse" and g=="high" and not d%5: y+=20
                details.append((d,g,name,y,estimates))
                train=train+[y]
        windows=[(1,112)] if path=="original" else [(1,56),(1,28),(29,56)]
        for (a,b),group,(method,points) in product(windows,("all","low","high",*groups),
              (("lag7",0),("mean7",1),("weekday4",1),("neighbors3",3))):
            values=score([(y,p[method]) for d,g,name,y,p in details if a<=d<=b and group in ("all",g,name)])
            if path=="original":
                ref=baseline[group,method]
                require(all(abs(float(v)-float(ref[k]))<=0.000000501 for k,v in values.items()),group+method)
            yield dict(setting=f"{path} {a}-{b} {group} {method}",**values,explanation_points=points)

def rotation(freq,mount,gap):
    distances=sorted(range(400),key=lambda i:(min((freq*i)%100,100-(freq*i)%100),(freq*i)%100,i))
    # Ties across cycles are broken within cycle so each cycle drops exactly 20%.
    n=100//freq
    drop={k*n+i for k in range(4*freq) for i in distances if i<n and distances.index(i)<80}
    if gap=="intact": drop=set()
    if gap=="dispersed": drop=set(range(1,400,5))
    require(len(drop) in (0,80),"loss")
    signal=[100+60*math.cos(math.tau*freq*i/100) for i in range(400)]
    vectors={}
    for i,x in enumerate(signal):
        if i in drop: continue
        angle=math.radians(90*(i>=200) if mount=="switch" else int(mount))
        vectors[i]=(x*math.cos(angle),x*math.sin(angle))
    length=len(vectors)
    rms=lambda values:math.sqrt(math.fsum(v*v for v in values)/len(values))
    step=[math.hypot(x-vectors[i-1][0],y-vectors[i-1][1]) for i,(x,y) in vectors.items() if i-1 in vectors]
    native=rms([b-a for a,b in zip(signal,signal[1:])])
    vector=rms([math.hypot(*v) for v in vectors.values()])
    peak=max(math.hypot(*v) for v in vectors.values())
    if gap=="intact":
        require(abs(vector-math.sqrt(11800))<1e-8 and abs(peak-160)<1e-8,"analytic reference")
    return dict(setting=f"{freq}Hz {mount} {gap}",samples=length,pairs=len(step),
                x_rms_dps=rms([v[0] for v in vectors.values()]),vector_rms_dps=vector,
                vector_delta_dps=vector-math.sqrt(11800),peak_dps=peak,peak_loss_dps=160-peak,
                step_rms_dps=rms(step),native_step_rms_dps=native)

def mount_study():
    for args in product((1,2,4),("0","37","90","switch"),("intact","dispersed","phase")):
        yield rotation(*args)

def edits(seq,variant):
    if variant=="reverse": return seq[::-1]
    if variant=="slots": return [seq[i] for i in (0,1,1,3,3,5,6,7,8,9)]
    out=[]
    for i,(s,t,v,u) in enumerate(seq):
        if variant=="swapped" and i<2: t=seq[1-i][1]
        if variant=="cycles": u="cycles"
        if variant in ("converted","mis_scaled"):
            v=math.degrees(v) if u=="rad/s" else v
            if variant=="converted": v*=60
            u="deg/min"
        out.append((s,t,v,u))
    return out

def alarms():
    check=runpy.run_path(str(DATA/"HI-03/run.py"))["check"]
    groups={}
    for r in rows("HI-03/clean.csv"):
        s=int(r["seq"])
        groups.setdefault((r["device"],s//10),[]).append((s,int(r["time_ms"]),float(r["value"]),r["unit"]))
    require(len(groups)==48 and all(len(g)==10 for g in groups.values()),"clean inventory")
    for rule in ("rows","strict","reconcile","expanded"):
        aggregate=[0]*4
        for variant in ("original","reverse","converted","mis_scaled","cycles","swapped","slots"):
            broken=variant in ("mis_scaled","cycles","swapped","slots")
            counts=[0]*4
            for g in groups.values():
                messages=edits(sorted(g),variant)
                if rule=="expanded":
                    messages=[(s,t,v/60,"deg/s") if u=="deg/min" else (s,t,v,u) for s,t,v,u in messages]
                flags,_=check(messages,"reconcile" if rule=="expanded" else rule)
                counts[(0 if broken else 2)+int(not flags)]+=1
            aggregate=[a+b for a,b in zip(aggregate,counts)]
            yield table(rule,variant,counts)
        yield table(rule,"all",aggregate)

def table(rule,variant,counts):
    tp,fn,fp,tn=counts
    return dict(setting=rule+" "+variant,faulty=tp+fn,clean=fp+tn,detected=tp,missed=fn,false_alarms=fp,quiet_clean=tn)

def build(folder):
    for line in (HERE/"design.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        require(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,name)
    folder.mkdir(parents=True,exist_ok=False)
    for key,fn in (("DH-01",workflow),("AI-01",forecast),("WR-01",mount_study),("HI-03",alarms)):
        data=list(fn())
        require(len({d["setting"] for d in data})==len(data),"duplicate")
        with (folder/(key+".csv")).open("w",newline="") as f:
            w=csv.DictWriter(f,list(data[0]),lineterminator="\n")
            w.writeheader()
            for row in data:
                w.writerow({k:(f"{float(v):.8f}" if abs(v)>1e-11 else "0.00000000") if isinstance(v,(float,F)) else v for k,v in row.items()})
        print(key,len(data))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    build(p.parse_args().folder)
