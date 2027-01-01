"""Local-only controlled exchanges. Python writer, Node receiver, optional third-party parser and HL7 schema."""
import argparse, csv, hashlib, json, subprocess, sys, zipfile, runpy
from pathlib import Path
from copy import deepcopy
from datetime import datetime
from collections import Counter

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parents[1]/'projects/HI-05'
BASE="https://example.org/fhir/"
def read(key,name):
    with (ROOT/key/'inputs'/name).open() as f:
        return list(csv.DictReader(f))
def write(path,rows):
    with path.open("w", newline="") as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
def check(ok,msg):
    if not ok: raise ValueError(msg)
def instant(raw):
    return int(datetime.fromisoformat(raw.replace("Z","+00:00")).timestamp())

def visits():
    entries=[]
    def add(kind,rid,**fields):
        entries.append(dict(fullUrl=BASE+kind+'/'+rid,resource=dict(resourceType=kind,id=rid,**fields)))
    expected={}
    for r in read("HI-02","people.csv"):
        active=json.loads(r["active"])
        expected["Patient/"+r["patient"]]=dict(active=active)
        add("Patient",r["patient"],active=active)
    for r in read("HI-02","visits.csv"):
        expected["Encounter/"+r["visit"]]=dict(patient=r["patient"],start=instant(r["start"]),end=instant(r["end"]),minutes=int(r["minutes"]))
        add("Encounter",r["visit"],status="finished",subject={"reference":BASE+"Patient/"+r["patient"]},
            period=dict(start=r["start"],end=r["end"]),
            length=dict(system="http://unitsofmeasure.org",code="min",unit="min",value=int(r["minutes"])),
            **{"class":{"system":"http://terminology.hl7.org/CodeSystem/v3-ActCode","code":"AMB"}})
    return expected,dict(resourceType="Bundle",type="collection",entry=entries)

def altered(original):
    for name in ("clean","reverse","drop active","drop class","broken subject","duplicate URL","wrong unit",
                 "bad elapsed time","missing offset","flipped active","reassigned patient"):
        msg=deepcopy(original)
        entries=msg["entry"]
        person,visit=entries[1]["resource"],entries[2]["resource"]
        if name=="reverse": entries.reverse()
        if name=="drop active": del person["active"]
        if name=="drop class": del visit["class"]
        if name=="broken subject": visit["subject"]["reference"]=BASE+"Patient/other"
        if name=="duplicate URL": entries.append(deepcopy(entries[0]))
        if name=="wrong unit": visit["length"]["code"]="h"
        if name=="bad elapsed time": visit["length"]["value"]=21
        if name=="missing offset": visit["period"]["start"]=visit["period"]["start"][:-6]
        if name=="flipped active": person["active"]=True
        if name=="reassigned patient": visit["subject"]["reference"]=BASE+"Patient/sim-b"
        label="match" if name in ("clean","reverse") else "mismatch" if name in ("flipped active","reassigned patient") else "reject"
        yield name,label,msg

def batch(out):
    expected,original=visits()
    (out/'visits.json').write_text(json.dumps(original,indent=2)+'\n')
    for name,label,msg in altered(original):
        yield "HI-02","visits",name,label,msg,expected,None
    source=ROOT/'HI-05/inputs'
    session=json.loads((source/'session.json').read_text())
    expected={r['end_min']:dict(speed=float(r['mean_abs_gyro_dps']) if r['mean_abs_gyro_dps'] else None,
                              expected=int(r['expected_packets']),received=int(r['received_packets']))
              for r in read("HI-05","windows.csv")}
    trials=runpy.run_path(str(OLD/'run.py'))["trials"]
    for writer in ("A","B"):
        base=json.loads((OLD/'results'/f'bundle-{writer}.json').read_text())
        for name,label,msg in [("clean","match",base),*trials(base)]:
            yield "HI-05",writer,name,label,msg,expected,session

def external():
    sys.path.insert(0,str(ROOT/'.deps'))
    import fhir.resources as mod
    from fhir.resources.bundle import Bundle
    from pydantic import ValidationError
    from jsonschema import Draft6Validator
    check((mod.__fhir_version__,mod.__version__)==("4.0.1","6.4.0"),"Pin R4")
    with zipfile.ZipFile(ROOT/"fhir.schema.json.zip") as z:
        model=json.loads(z.read("fhir.schema.json"))
    validator=Draft6Validator(model)
    def verify(message):
        schema="pass" if validator.is_valid(message) else "reject"
        try:
            obj=Bundle.parse_raw(json.dumps(message))
        except ValidationError:
            return schema,"reject",None
        return schema,"pass",json.loads(obj.json())
    return verify

def classify(target,result):
    if "error" in result: return "reject",result["error"]
    rows=result["rows"]
    issues=[]
    for row in sorted(set(rows)|set(target)):
        if row not in rows or row not in target:
            issues.append(row)
            continue
        for field in sorted(set(rows[row])|set(target[row])):
            if rows[row].get(field,...)!=target[row].get(field,...):
                issues.append(row+"."+field)
    return ("mismatch"," | ".join(issues)) if issues else ("match","all mapped fields")

def exchanges(out,full):
    verify=external() if full else lambda msg:("unrun","unrun",None)
    commands,details=[],[]
    for project,stream,name,label,msg,expected,session in batch(out):
        schema,parser,decoded=verify(msg)
        commands.append(dict(wire=msg,session=session))
        details.append((project,stream,name,label,schema,parser,expected))
        if decoded is not None: commands.append(dict(wire=decoded,session=session))
    raw=subprocess.run(["node",str(ROOT/"receiver.cjs")],input=json.dumps(commands),text=True,capture_output=True,check=True)
    recovered=iter(json.loads(raw.stdout))
    records=[]
    for project,stream,trial,label,schema,parser,expected in details:
        direct=next(recovered)
        outcome,field=classify(expected,direct)
        after,why=classify(expected,next(recovered)) if parser=="pass" else ("unavailable","")
        records.append(dict(project=project,stream=stream,trial=trial,outcome=outcome,field=field,
                            schema=schema,parser=parser,after_parser=after,after_field=why,expected=label))
        if trial=="clean": (out/f"recovered-{stream}.json").write_text(json.dumps(direct,indent=2,sort_keys=True)+'\n')
    write(out/'trials.csv',records)
    check(next(recovered,None) is None,"extra decoded results")
    print("Direct", Counter(r['outcome'] for r in records))
    for r in records:
        if r['outcome']!=r['expected'] or (r['parser']=='pass' and r['after_parser']!=r['outcome']):
            print(r)
    check(all(r["expected"]==r["outcome"] for r in records),"direct mismatch")
    return records

def utilization(slots,closed):
    booked=[s for s in slots if s["booking"]=="booked"]
    if not booked: return "hold","no denominator"
    ids=[s["encounter"] for s in booked if s["encounter"]]
    if len(ids)!=len(set(ids)): return "hold","duplicate visit"
    if not set(ids)<=closed: return "hold","unknown visit"
    conflicts=[s["slot"] for s in booked if int(s["imported_visit_flag"])!=bool(s["encounter"])]
    return f"{len(ids)}/{len(booked)}", "disputes "+" ".join(conflicts)

def intake(case,option):
    if not case["intake_id"] or case["desk_id"]!=case["intake_id"]:
        return "hold","missing ID" if not case["intake_id"] else "identity conflict"
    if not case["intake_route"] or case["desk_route"]!=case["intake_route"]:
        return "hold","route conflict"
    typed=sum(bool(case['intake_'+k]) for k in ("id","language","route"))
    if option=="dual": typed+=3
    final=case["desk_language"] if option=="dual" else case["intake_language"]
    if option=="confirm":
        if not case['confirmed_language']: return "hold","no confirmation"
        typed+=int(final!=case["confirmed_language"])
        final=case["confirmed_language"]
    ok=bool(final) and final==case["confirmed_language"]
    return "complete" if ok else "language discrepancy",f"{typed} entries + {int(option=='confirm')} checks"


def audit(out):
    records=[]
    def add(project,stream,trial,outcome,field):
        records.append(dict(project=project,stream=stream,trial=trial,outcome=outcome,field=field))
    linked={v["visit"] for v in read("HI-01","visits.csv")}
    base=read("HI-01","slots.csv")
    booked=[s for s in base if s['booking']=='booked']
    add("HI-01","report","imported",f"{sum(int(s['imported_visit_flag']) for s in booked)}/{len(booked)}","unverified flags")
    for trial,val in (("linked",""),("duplicate","v1"),("orphan","v0"),("no bookings",None)):
        rows=deepcopy(base)
        rows[3]["encounter"]=val
        add("HI-01","report",trial,*utilization(rows if val is not None else [],linked))
    for case in read("HI-04","forms.csv"):
        for option in ("dual","prefill","confirm","identity absent"):
            trial=case.copy()
            if option=="identity absent": trial["intake_id"]=""
            add("HI-04",trial["visit"],option,*intake(trial,option))
    write(out/"audit.csv",records)
    return records

def run(out,full=False):
    for line in (ROOT/"freeze.sha256").read_text().splitlines():
        sha,path=line.split("  ",1)
        check(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha,path+" changed")
    out.mkdir(parents=True,exist_ok=False)
    audit(out)
    return exchanges(out,full)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--external", action="store_true")
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    run(args.out or ROOT/("recheck-"+datetime.now().strftime("%Y%m%d-%H%M%S")),args.external)
