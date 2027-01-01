"""Replay harness. The fixture generator is shared. The decoder receives no labels or truth."""
import argparse, csv, hashlib, json, runpy, subprocess, sys, tempfile
from collections import Counter
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from decoder import decode,need

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[1]/"informatics"

def source():
    def records(project,file):
        with (LAB/project/"inputs"/(file+".csv")).open() as f:return list(csv.DictReader(f))
    def seconds(s):
        return int(datetime.strptime(s,"%Y-%m-%dT%H:%M:%S%z").timestamp())
    visits={"Patient/"+r["patient"]:dict(active=r["active"]=="true") for r in records("HI-02","people")}
    for r in records("HI-02","visits"):
        visits["Encounter/"+r["visit"]]=dict(patient=r["patient"],minutes=int(r["minutes"]),
                                           start=seconds(r["start"]),end=seconds(r["end"]))
    motion={r["end_min"]:dict(speed=float(r["mean_abs_gyro_dps"]) if r["mean_abs_gyro_dps"] else None,
               expected=int(r["expected_packets"]),received=int(r["received_packets"])) for r in records("HI-05","windows")}
    return {"visits":visits,"A":motion,"B":motion}

def extra(base,session):
    if session is None:
        for name in ("duration bound","April 31"):
            wire=deepcopy(base)
            visit=wire["entry"][2]["resource"]
            if name=="duration bound":visit["length"]["comparator"]=">"
            else:visit["period"]["start"]="2026-04-31T23:50:00-05:00"
            yield name,"reject",wire
        return
    for name in ("<","<=",">",">=","metadata","extra extension","zero fraction","half second","converted",
                 "two effective types","two component types","component absence","modifier","other logger"):
        wire=deepcopy(base)
        obs=next(e["resource"] for e in wire["entry"] if e["resource"]["id"]=="lab-12-002")
        q=obs["valueQuantity"]
        ext={"url":"https://example.org/local/test","valueString":"review"}
        if name in ("<","<=",">",">="):q["comparator"]=name
        elif name=="metadata":q["_comparator"]={"extension":[ext]}
        elif name=="extra extension":obs["extension"]=[dict(url=ext["url"],valueQuantity=dict(q,comparator="<"))]
        elif name=="zero fraction":obs["effectivePeriod"]["start"]="2026-01-01T23:56:00.000Z"
        elif name=="half second":obs["effectivePeriod"]["start"]="2026-01-01T23:56:00.500Z"
        elif name=="converted":q.update(value=852,unit="deg/min",code="deg/min")
        elif name=="two effective types":obs["effectiveInstant"]="2026-01-01T23:56:00Z"
        elif name=="two component types":obs["component"][0]["valueString"]="unknown"
        elif name=="component absence":obs["component"][0]["dataAbsentReason"]={"text":"unknown"}
        elif name=="modifier":obs["modifierExtension"]=[ext]
        elif name=="other logger":obs["device"]["reference"]="https://example.org/fhir/Device/second"
        yield name,"match" if name in ("extra extension","zero fraction") else "reject",wire

def build(out):
    for row in (HERE/"freeze.sha256").read_text().splitlines():
        digest,path=row.split("  ",1)
        need(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==digest,path)
    traffic=[]
    labels=[]
    with tempfile.TemporaryDirectory() as d:
        for _,stream,name,expected,wire,_,session in runpy.run_path(str(LAB/"run.py"))["batch"](Path(d)):
            traffic.append(dict(wire=wire,session=session))
            labels.append(("original",stream,name,expected))
            if name=="clean":
                for case,outcome,m in extra(wire,session):
                    labels.append(("extended",stream,case,outcome))
                    traffic.append(dict(wire=m,session=session))
    decoded=[decode(**r) for r in traffic]
    ref=json.loads(subprocess.check_output([sys.executable,"-B",str(HERE.parent/"exchange"/"receiver11.py")],
                                          input=json.dumps(traffic),text=True))
    need(len(ref)==len(decoded)==len(labels),"replay count")
    truth=source()
    results=[]
    for (series,stream,name,target),a,b in zip(labels,decoded,ref):
        def verdict(r):
            if "error" in r:return "reject"
            return "match" if r["rows"]==truth[stream] else "mismatch"
        equality="unavailable" if "error" in a or "error" in b else str(a["rows"]==b["rows"])
        results.append(dict(series=series,stream=stream,trial=name,target=target,d1=verdict(a),wrapper=verdict(b),
                        rows_equal=equality,d1_note=a.get("error",""),wrapper_note=b.get("error","")))
    out.mkdir(parents=True,exist_ok=False)
    with (out/"paired.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,list(results[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(results)
    print(Counter((r["series"],r["d1"],r["wrapper"]) for r in results))
    for row in results:
        if row["d1"]!=row["target"] or row["wrapper"]!=row["target"] or row["rows_equal"]=="False":print(row)
    return results
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
