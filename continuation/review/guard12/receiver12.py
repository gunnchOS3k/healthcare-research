"""Local teaching channel only. Read a JSON array from stdin, write replies to stdout."""
from datetime import datetime, timezone
from decimal import Decimal
import hashlib, json, re, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[1]/"informatics"
NODE=LAB/"receiver.cjs"
CONFIG=LAB/"HI-05"/"inputs"/"session.json"

def require(ok,note):
    if not ok:raise ValueError(note)

def pinned():
    inventory={p:h for h,p in (s.split("  ",1) for s in (HERE/"freeze.sha256").read_text().splitlines())}
    for path in (NODE,CONFIG):
        file="../../informatics/"+path.relative_to(LAB).as_posix()
        if hashlib.sha256(path.read_bytes()).hexdigest()!=inventory[file]:raise RuntimeError("channel changed")
    return json.loads(CONFIG.read_text())

def unique(pairs):
    obj=dict(pairs)
    require(len(obj)==len(pairs),"duplicate key in batch")
    return obj

def disallowed(_):
    raise ValueError("invalid json number")

def fields(obj,names,where):
    require(type(obj)==dict and set(obj)==set(names.split()),where+" fields")

def date(s):
    require(type(s)==str and re.fullmatch(
      r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.0+)?(?:Z|[+-](?:0[0-9]|1[0-3]):[0-5][0-9]|[+-]14:00)",s),
      "whole seconds and offset")
    try:d=datetime.fromisoformat(re.sub(r"\.0+","",s).replace("Z","+00:00"))
    except ValueError:raise ValueError("calendar")
    return d.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")

def period(p):
    fields(p,"start end","period")
    for key in p:p[key]=date(p[key])

def ref(x):
    fields(x,"reference","reference")
    require(type(x["reference"])==str,"missing reference")

def concept(x):
    fields(x,"coding","concept")
    require(type(x["coding"])==list and len(x["coding"])==1,"coding count")
    fields(x["coding"][0],"system code","coding")

def quantity(q,extra=False):
    keys="code unit system value"
    if extra:
        if "comparator" in q:
            keys+=" comparator"
            require(q["comparator"] in ("<","<=",">",">="),"unknown supplemental bound")
        require(q["system"]=="http://unitsofmeasure.org" and q["unit"]==q["code"]=="deg/s","supplemental unit")
    fields(q,keys,"supplemental quantity" if extra else "point quantity")
    v=q["value"]
    require(type(v) in (Decimal,int) and 0<=v<=9007199254740991,"number outside local domain")
    require(Decimal(str(float(v)))==v,"decimal loss")
    q["value"]=float(v)

def observation(r):
    missing="dataAbsentReason" in r
    extra="extension" in r
    names="resourceType id status code device component effectivePeriod "
    names+="dataAbsentReason" if missing else "valueQuantity"
    fields(r,names+(" extension" if extra else ""),"observation")
    concept(r["code"])
    ref(r["device"])
    period(r["effectivePeriod"])
    if extra:
        require(type(r["extension"])==list and len(r["extension"])==1,"extension count")
        item=r["extension"][0]
        fields(item,"url valueQuantity","extension")
        require(item["url"]=="https://example.org/local/test","unknown extension")
        quantity(item["valueQuantity"],extra=True)
    if missing:concept(r["dataAbsentReason"])
    else:quantity(r["valueQuantity"])
    require(type(r["component"])==list,"components")
    for c in r["component"]:
        fields(c,"code valueInteger","component")
        concept(c["code"])
        require(type(c["valueInteger"])==int,"integer packet count")

def prepare(request,pin):
    fields(request,"wire session","request")
    s=request["session"]
    if s is not None:
        require(s==pin and all(type(s[k])==type(v) for k,v in pin.items()),"untrusted session")
    wire=request["wire"]
    fields(wire,"resourceType type entry","bundle")
    require(type(wire["entry"])==list,"entry list")
    for entry in wire["entry"]:
        fields(entry,"fullUrl resource","entry")
        r=entry["resource"]
        kind=r["resourceType"]
        require(type(r["id"])==str,"identifier")
        prefix="resourceType id "
        if kind=="Observation":observation(r)
        elif kind=="Provenance":
            fields(r,prefix+"agent recorded target","provenance")
            require(type(r["agent"])==type(r["target"])==list,"provenance lists")
            for a in r["agent"]:
                fields(a,"who","agent")
                ref(a["who"])
            for t in r["target"]:ref(t)
            r["recorded"]=date(r["recorded"])
        elif kind=="Device":
            fields(r,prefix+"status type","device")
            fields(r["type"],"text","device type")
            require(r["type"]["text"]=="Simulated motion logger","logger label")
        elif kind=="Patient":fields(r,prefix+"active","patient")
        elif kind=="Encounter":
            fields(r,prefix+"status subject period length class","encounter")
            fields(r["class"],"system code","encounter class")
            ref(r["subject"])
            period(r["period"])
            quantity(r["length"])
        else:raise ValueError("unexpected resource")
    # The envelope and all nested objects must survive the JSON bridge.
    return json.dumps(request,allow_nan=False)

def receive(raw):
    requests=json.loads(raw,parse_float=Decimal,object_pairs_hook=unique,parse_constant=disallowed)
    require(type(requests)==list,"expected array")
    pin=pinned()
    out=[None]*len(requests)
    kept={}
    for i,r in enumerate(requests):
        try:kept[i]=prepare(r,pin)
        except (ValueError,KeyError,TypeError,OverflowError) as e:out[i]=dict(error=str(e))
    if kept:
        payload="["+",".join(kept.values())+"]"
        replies=json.loads(subprocess.check_output(["node",str(NODE)],input=payload,text=True))
        if len(replies)!=len(kept):raise RuntimeError("batch count")
        for i,r in zip(kept,replies):out[i]=r
    return out

if __name__=="__main__":
    try:json.dump(receive(sys.stdin.read()),sys.stdout,allow_nan=False)
    except ValueError as e:sys.exit("batch held: "+str(e))
