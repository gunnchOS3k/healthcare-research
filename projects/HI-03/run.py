"""HI-03. Reconcile scheduled synthetic angular speeds under 16 fault combinations."""
import argparse
from collections import defaultdict
import csv
from itertools import product
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RULES = ("rows", "strict", "reconcile")
EDITS = ("clock", "gap", "copy", "unit")
UNITS = ("deg/s", "rad/s")
# Each packet is (sequence, timestamp in ms, reported value, unit).


def scheduled(seq):
    return 3000+6000*seq


def read(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames != columns.split():
            raise ValueError("Unexpected input columns")
        for row in reader:
            if None in row or not all(row.values()):
                raise ValueError("Missing or extra input")
            yield row


def load(folder):
    source, schedule = defaultdict(dict), {}
    for r in read(folder/"clean.csv", "device seq time_ms value unit"):
        s, t, value = int(r["seq"]), int(r["time_ms"]), float(r["value"])
        key = r["device"], s//10+1
        if (s in source[key] or abs(t-scheduled(s))>250 or r["unit"] not in UNITS or
                not math.isfinite(value) or value < 0):
            raise ValueError("Corrupt reference")
        source[key][s] = (s,t,value,r["unit"])
    for r in read(folder/"faults.csv","device minute drift_step_ms gap copy unit_edit"):
        key=r["device"], int(r["minute"])
        if (key in schedule or int(r["gap"]) not in (*range(8),10) or
                r["copy"] not in ("none","same","conflict") or
                r["unit_edit"] not in ("none","flip","unknown")):
            raise ValueError("Bad schedule")
        schedule[key]=int(r["drift_step_ms"]),int(r["gap"]),r["copy"],r["unit_edit"]
    expected=set(product("ABCD",range(1,13)))
    if set(source)!=expected or set(schedule)!=expected or any(len(x)!=10 for x in source.values()):
        raise ValueError("Expected four complete 12-minute streams")
    return [(k,sorted(source[k].values()),schedule[k]) for k in sorted(expected)]


def inject(packets, plan, active):
    step, gap, copy, edit = plan
    rows=[]
    for s,t,v,u in packets:
        j=s%10
        if "gap" in active and j<gap:
            continue
        if "clock" in active:
            t += s*step
        if "unit" in active and j==8:
            if edit=="unknown":
                u="km/h"
            elif edit=="flip":
                u="rad/s" if u=="deg/s" else "deg/s"
        rows.append((s,t,v,u))
        if "copy" in active and j==7 and copy!="none":
            rows.append((s,t,v+(1 if copy=="conflict" else 0),u))
    return rows


def truth(packets, plan, active):
    """Ground truth from the edit log. No receiver or delivered rows consulted."""
    step, gap, copy, edit=plan
    faults=set()
    bad=set()
    for s,t,v,u in packets:
        if "gap" in active and s%10 < gap:
            faults.add("gap")
            bad.add(s)
            continue
        if "clock" in active and abs(t+s*step-scheduled(s))>250:
            faults.add("clock")
            bad.add(s)
        if "copy" in active and s%10==7 and copy!="none":
            faults.add("copy")
            if copy=="conflict":
                bad.add(s)
        if "unit" in active and s%10==8 and edit!="none":
            faults.add("unit")
            bad.add(s)
    return faults,10-len(bad)


def check(rows, rule):
    """Receiver sees one scheduled minute, including the empty list on total loss."""
    if rule not in RULES:
        raise ValueError("Unknown check")
    flags=set()
    if rule=="rows":
        if len(rows)!=10:
            flags.add("length")
        return flags,len(rows)
    groups=defaultdict(list)
    for packet in rows:
        groups[packet[0]].append(packet)
    if len(groups)!=10:
        flags.add("gap")
    good=0
    strict=rule=="strict"
    for s, copies in groups.items():
        if len(copies)>1:
            flags.add("copy")
        invalid=len(copies)>1 and (strict or len(set(copies))>1)
        for _,t,v,u in copies:
            if abs(t-scheduled(s))>(50 if strict else 250):
                flags.add("clock")
                invalid=True
            if u not in (("deg/s",) if strict else UNITS):
                flags.add("unit")
                invalid=True
        if not invalid:
            good+=1
    return flags,good


def confusion(rows, actual, predicted):
    tp=fp=fn=tn=0
    for r in rows:
        if actual(r):
            if predicted(r):
                tp+=1
            else:
                fn+=1
        elif predicted(r):
            fp+=1
        else:
            tn+=1
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,
                sensitivity_pct=100*tp/(tp+fn) if tp+fn else "",
                false_alarm_pct=100*fp/(fp+tn) if fp+tn else "")


def analyze(data):
    audit, quality, detection=[],[],[]
    for bits in product((0,1),repeat=4):
        active=[e for e,on in zip(EDITS,bits) if on]
        case="+".join(active) or "clean"
        for rule in RULES:
            group=[]
            for (dev,m), packets, plan in data:
                faults,n=truth(packets,plan,active)
                received=inject(packets,plan,active)
                alarms,count=check(received,rule)
                group.append(dict(scenario=case,rule=rule,device=dev,minute=m,
                                  delivered=len(received),truth=" ".join(sorted(faults)),
                                  alarms=" ".join(sorted(alarms)),valid=n,credited=count))
            audit.extend(group)
            for fault in ("any",)+(() if rule=="rows" else EDITS):
                def present(r, field):
                    return bool(r[field]) if fault=="any" else fault in r[field].split()
                d=confusion(group,lambda r:present(r,"truth"),lambda r:present(r,"alarms"))
                detection.append(dict(scenario=case,rule=rule,fault=fault,**d))
            for minimum in (8,9,10):
                x=confusion(group,lambda r:r["valid"]>=minimum,lambda r:r["credited"]>=minimum)
                exact=x["tp"]+x["fn"]
                quality.append(dict(scenario=case,rule=rule,minimum=minimum,windows=len(group),
                                    usable=exact,usable_pct=100*exact/len(group),
                                    released=x["tp"]+x["fp"],correct_release=x["tp"],
                                    false_release=x["fp"],false_hold=x["fn"],correct_hold=x["tn"]))
    return dict(audit=audit,detection=detection,quality=quality)


def save(output,tables):
    output.mkdir(parents=True,exist_ok=True)
    for name,rows in tables.items():
        with (output/(name+".csv")).open("w",encoding="utf8",newline="") as f:
            w=csv.DictWriter(f,rows[0],lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k:f"{v:.6f}" if isinstance(v,float) else v for k,v in r.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=ROOT)
    parser.add_argument("--output",type=Path,default=ROOT/"results")
    args=parser.parse_args()
    tables=analyze(load(args.input))
    save(args.output,tables)
    for r in tables["quality"][-9:]:
        print(r["rule"],r["minimum"],"required,",r["usable"],"usable,",r["released"],"released")
