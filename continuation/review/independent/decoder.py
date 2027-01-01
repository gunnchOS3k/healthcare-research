"""D1. Local synthetic point observations and appointment durations only."""
from datetime import datetime
from math import isfinite
import re

ROOT="https://example.org/fhir/"
MOTION=ROOT+"CodeSystem/lab-motion"
ABSENT="http://terminology.hl7.org/CodeSystem/data-absent-reason"

def need(ok,reason):
    if not ok:raise ValueError(reason)

def instant(s):
    need(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.0+)?(?:Z|[+-]\d\d:\d\d)",s),"whole-second instant")
    date=datetime.fromisoformat(re.sub(r"\.0+","",s).replace("Z","+00:00"))
    return int(date.timestamp())

def point(q,unit):
    need({"comparator","_comparator"}.isdisjoint(q),"bound")
    need(q["unit"]==q["code"]==unit and q["system"]=="http://unitsofmeasure.org","local unit")
    value=q["value"]
    need(type(value) in (int,float) and isfinite(value) and value>=0,"numeric point")
    return value

def check_modifiers(obj):
    if type(obj)==dict:
        need("modifierExtension" not in obj,"modifier needs review")
        for item in obj.values():check_modifiers(item)
    elif type(obj)==list:
        for item in obj:check_modifiers(item)

def inventory(wire):
    check_modifiers(wire)
    need(wire["resourceType"]=="Bundle" and wire["type"]=="collection","collection")
    groups={}
    for entry in wire["entry"]:
        item=entry["resource"]
        kind,key=item["resourceType"],item["id"]
        need(re.fullmatch("[A-Za-z0-9.-]{1,64}",key),"id")
        group=groups.setdefault(kind,{})
        need(entry["fullUrl"]==ROOT+kind+"/"+key and key not in group,"unique canonical id")
        group[key]=item
    return groups

def code(block,system=MOTION):
    single,=block["coding"]
    need(single["system"]==system,"system")
    return single["code"]

def exclusive(obj,prefix,key):
    need({k for k in obj if k.startswith(prefix)}==({key} if key else set()),"ambiguous or missing "+prefix)

def window(obs,device,t,expected):
    need(obs["status"]=="final" and code(obs["code"])=="mean-absolute-gyro-x","observation")
    need(obs["device"]["reference"]==device,"logger")
    exclusive(obs,"effective","effectivePeriod")
    p=obs["effectivePeriod"]
    need((instant(p["start"]),instant(p["end"]))==(t,t+59),"period")
    data={}
    for item in obs["component"]:
        label=code(item["code"])
        exclusive(item,"value","valueInteger")
        need(label not in data and "dataAbsentReason" not in item,"component conflict")
        value=item["valueInteger"]
        need(type(value)==int,"integer packets")
        data[label]=value
    need(len(data)==2 and data["expected-packets"]==expected,"packet inventory")
    count=data["received-packets"]
    need(0<=count<=expected,"packet range")
    exclusive(obs,"value","valueQuantity" if count else None)
    if count:
        need("dataAbsentReason" not in obs,"value and reason")
        speed=point(obs["valueQuantity"],"deg/s")
    else:
        need(code(obs["dataAbsentReason"],ABSENT)=="unknown","missing reason")
        speed=None
    return dict(received=count,expected=expected,speed=speed)

def motion(groups,s):
    key=s["session_id"]
    device=ROOT+"Device/"+s["device_id"]
    need({k:len(v) for k,v in groups.items()}==dict(Device=1,Provenance=1,Observation=s["minutes"]),"inventory")
    need(groups["Device"][s["device_id"]]["status"]=="active","inactive")
    history=groups["Provenance"][key]
    actor,=history["agent"]
    need(actor["who"]["reference"]==device and instant(history["recorded"])==instant(s["recorded_utc"]),"origin")
    observed=groups["Observation"]
    need(sorted(x["reference"] for x in history["target"])==sorted(ROOT+"Observation/"+k for k in observed),"lineage")
    start=instant(s["start_utc"])
    return {str(i):window(observed[f"{key}-{i:03}"],device,start+60*(i-1),s["packets_per_minute"])
            for i in range(1,s["minutes"]+1)}

def visits(groups):
    need({k:len(v) for k,v in groups.items()}==dict(Patient=2,Encounter=3),"roster")
    people={ROOT+"Patient/"+k:k for k in groups["Patient"]}
    rows={}
    for key,p in groups["Patient"].items():
        need(type(p["active"])==bool,"active state")
        rows["Patient/"+key]=dict(active=p["active"])
    for key,r in groups["Encounter"].items():
        need(r["status"]=="finished" and r["class"]["system"]=="http://terminology.hl7.org/CodeSystem/v3-ActCode" and r["class"]["code"]=="AMB","visit code")
        person=people[r["subject"]["reference"]]
        start,end=(instant(r["period"][k]) for k in ("start","end"))
        length=point(r["length"],"min")
        need(length>0 and int(length)==length and end-start==60*length,"elapsed")
        rows["Encounter/"+key]=dict(patient=person,start=start,end=end,minutes=int(length))
    return rows

def decode(wire,session):
    try:
        groups=inventory(wire)
        return dict(rows=visits(groups) if session is None else motion(groups,session))
    except (ValueError,TypeError,KeyError,IndexError,OverflowError) as e:
        return dict(error=str(e))
