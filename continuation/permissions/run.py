"""Fictional inventory comparisons."""
import argparse,csv,hashlib,json
from itertools import product
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(key,file,*columns):
    with (ROOT/key/"inputs"/(file+".csv")).open() as f: data=list(csv.DictReader(f))
    mapping={tuple(r[k] for k in columns):r for r in data}
    require(data and len(mapping)==len(data),"key")
    return mapping

def roles():
    jobs=list(read("HG-01","tasks","task").values())
    views=read("HG-01","matrix","role")
    all_fields={"slot","type","token","language","reason"}
    summary,trace=[],[]
    for mode,drop in product(("existing","reduced","union","task"),("none",*sorted(all_fields))):
        name=mode+" omit "+drop
        log=[]
        for task in jobs:
            role=task["role"]
            need=set(task["required"].split())
            require(need and need<=all_fields,"field")
            if mode=="union":
                visible={k for row in jobs if row["role"]==role for k in row["required"].split()}
            elif mode=="task":visible=need
            else:visible=set(views[role,][mode].split())
            require(visible<=all_fields,"matrix")
            visible=visible-{drop}
            log.append(dict(setting=name,**task,visible=" ".join(sorted(visible)),missing=" ".join(sorted(need-visible)),
                            extra=" ".join(sorted(visible-need)),possible=int(need<=visible)))
        trace.extend(log)
        summary.append(dict(setting=name,tasks_possible=sum(r["possible"] for r in log),
                     roles_blocked=len({r["role"] for r in log if not r["possible"]}),
                     excess_exposures=sum(len(r["extra"].split()) for r in log),
                     observed_fields=sum(len(r["visible"].split()) for r in log)))
    return summary,trace

def aggregate(raw):
    result=[]
    for m in range(1,5):
        same=[r for r in raw if r["minute"]==m]
        require({r["tick"] for r in same}==set(range(4)) and len(same)==4,"grid")
        values=[r["gyro"] for r in same if r["gyro"] is not None]
        result.append(dict(minute=m,count=len(values),mean=sum(values)/len(values) if values else None,peak=max(values,default=None)))
    return result

def payload(raw,mode):
    if mode=="raw":return raw
    require(mode in ("summary","rounded","mean","with peak"),"mode")
    out=aggregate(raw)
    for row in out:
        if mode!="with peak":row.pop("peak")
        if mode=="mean":row.pop("count")
        if mode=="rounded" and row["mean"] is not None:
            row["mean"]=int(D(str(row["mean"])).to_integral_value(rounding=ROUND_HALF_UP))
    return out

def motion():
    raw=[dict(logger=r["logger"],minute=int(r["minute"]),tick=int(r["tick"]),gyro=int(r["gyro"]) if r["gyro"] else None)
         for r in read("HG-02","motion","minute","tick").values()]
    require(len(raw)==16 and {r["logger"] for r in raw}=={"L1"},"fixture")
    reference=aggregate(raw)
    vals=[r["gyro"] for r in raw if r["gyro"] is not None]
    expected=D(sum(vals))/len(vals)
    trace,summary=[],[]
    for mode,task in product(("raw","summary","rounded","mean","with peak"),("mean","coverage","peak")):
        name=mode+" for "+task
        wire=json.dumps(payload(raw,mode),separators=(",",":"),allow_nan=False).encode("utf8")
        data=json.loads(wire)
        observed=aggregate(data) if mode=="raw" else data
        allkeys={"mean":["mean"],"coverage":["mean","count"],"peak":["mean","count","peak"]}[task]
        missing=wrong=0
        for row,ref in zip(observed,reference):
            for k in allkeys:
                absent=k not in row
                mismatch=not absent and row[k]!=ref[k]
                missing+=absent
                wrong+=mismatch
                trace.append(dict(setting=name,minute=row["minute"],field=k,expected=ref[k],
                    observed=row.get(k),unavailable=int(absent),incorrect=int(mismatch)))
        if task!="mean":
            absent="count" not in observed[0]
            avg=None if absent else sum(D(str(r["mean"]))*r["count"] for r in observed if r["count"])/sum(r["count"] for r in observed)
            mismatch=not absent and avg!=expected
            missing+=absent
            wrong+=mismatch
            trace.append(dict(setting=name,minute="all",field="weighted",expected=expected,
                              observed=avg,unavailable=int(absent),incorrect=int(mismatch)))
        summary.append(dict(setting=name,fields_shared=len(data[0]),payload_bytes=len(wire),rows=len(data),
                       unavailable=missing,incorrect=wrong,exact=int(missing==wrong==0)))
    return summary,trace

def vendor():
    files=read("HG-04","files","vendor","topic")
    promises=read("HG-04","commitments","vendor")
    required=dict(deletion="log",access="review",continuity="drill")
    require(len({r["item"] for r in files.values()})==len(files),"duplicate file")
    summary,trace=[],[]
    for scope,age,rule in product(("all",*required),(15,30,60),("promise","file","documented")):
        name=f"{scope} {age}d {rule}"
        passed=eligible=0
        for (vend,),claims in promises.items():
            admitted=valid=True
            for topic,kind in required.items():
                if scope not in ("all",topic):continue
                doc=files.get((vend,topic))
                commitment=claims[topic]=="yes"
                present=bool(doc and doc["item"])
                gaps=[]
                if not commitment:gaps.append("commitment")
                if not present:gaps.append("missing file")
                else:
                    if doc["kind"]!=kind:gaps.append("wrong kind")
                    if doc["signoff"]!="yes":gaps.append("signoff")
                    if not 0<=int(doc["age"])<=age:gaps.append("age")
                approve={"promise":commitment,"file":commitment and present,"documented":not gaps}[rule]
                admitted=admitted and approve
                valid=valid and not gaps
                trace.append(dict(setting=name,vendor=vend,topic=topic,item=doc["item"] if doc else "",
                             passed=int(approve),strict_gaps=" / ".join(gaps)))
            passed+=admitted
            eligible+=valid
        summary.append(dict(setting=name,vendors_passed=passed,documented=eligible,
                       unsupported_passes=passed-eligible,vendors_held=len(promises)-passed))
    return summary,trace

def build(out):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)
    out.mkdir(parents=True,exist_ok=False)
    for project,fn in (("HG-01",roles),("HG-02",motion),("HG-04",vendor)):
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
