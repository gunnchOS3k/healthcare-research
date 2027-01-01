"""Compare three implementations. Imports prior code for the *harness* only."""
import argparse, csv, hashlib, json, runpy, sys, tempfile
from collections import Counter
from copy import deepcopy
from pathlib import Path
import receiver12 as guard
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"independent"))
import compare as d1
legacy=runpy.run_path(str(HERE.parent/"exchange"/"receiver11.py"))["receive"]

def new(base,session):
    if session is None:
        for case,target in (("subject type","reject"),("zero fractions","match"),("shift both","mismatch")):
            wire=deepcopy(base)
            item=wire["entry"][3]["resource"]
            if case=="subject type":item["subject"]["type"]="Device"
            elif case=="zero fractions":
                for k in item["period"]:item["period"][k]=item["period"][k].replace("Z",".000Z")
            else:item["period"]=dict(start="2026-05-02T10:16:00Z",end="2026-05-02T10:46:00Z")
            yield case,target,wire,None
        return
    for case in ("+14:00","+14:01","undeclared","type conflict","nested modifier","subject","origin shift","paired drop"):
        wire=deepcopy(base)
        s=deepcopy(session)
        items={e["resource"]["id"]:e["resource"] for e in wire["entry"]}
        obs=items["lab-12-002"]
        if case.startswith("+14"):
            obs["effectivePeriod"]["start"]="2026-01-02T13:" + ("56" if case=="+14:00" else "57") + ":00"+case
        elif case=="type conflict":obs["device"]["type"]="Patient"
        elif case=="subject":obs["subject"]={"reference":"https://example.org/fhir/Patient/elsewhere"}
        elif case=="origin shift":s["recorded_utc"]=items["lab-12"]["recorded"]="2026-01-02T00:07:11Z"
        elif case=="paired drop":
            del obs["valueQuantity"]
            obs["dataAbsentReason"]=deepcopy(items["lab-12-007"]["dataAbsentReason"])
            for item in obs["component"]:
                if item["code"]["coding"][0]["code"]=="received-packets":item["valueInteger"]=0
        else:
            q=deepcopy(obs["valueQuantity"])
            if case=="nested modifier":q["modifierExtension"]=[dict(url="https://example.org/flag",valueBoolean=True)]
            obs["extension"]=[dict(url="https://example.org/local/"+("other" if case=="undeclared" else "test"),valueQuantity=q)]
        yield case,{"+14:00":"match","paired drop":"mismatch"}.get(case,"reject"),wire,s

def get():
    with tempfile.TemporaryDirectory() as d:
        for _,stream,name,outcome,wire,_,session in runpy.run_path(str(d1.LAB/"run.py"))["batch"](Path(d)):
            yield ("original",stream,name,outcome),dict(wire=wire,session=session)
            if name!="clean":continue
            for trial,label,m in d1.extra(wire,session):
                yield ("extended",stream,trial,label),dict(wire=m,session=session)
            for trial,label,m,s in new(wire,session):
                yield ("additional",stream,trial,label),dict(wire=m,session=s)

def lexical(msg):
    text=json.dumps([msg])
    key='"value": 14.2'
    guard.require(text.count(key)==1,"lexical fixture")
    yield "repeated field",text.replace(key,'"value": 19.9, '+key)
    yield "rounded decimal",text.replace(key,key+"0000000000000000001")

def build(out):
    for row in (HERE/"freeze.sha256").read_text().splitlines():
        digest,path=row.split("  ",1)
        guard.require(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==digest,path)
    truth=d1.source()
    rows=[]
    def add(key,old,alt,current):
        series,stream,trial,target=key
        replies=dict(v11=old,d1=alt,v12=current)
        result={k:"reject" if "error" in v else "match" if v["rows"]==truth[stream] else "mismatch" for k,v in replies.items()}
        decoded=[v["rows"] for v in replies.values() if "rows" in v]
        agree="NA" if len(decoded)<2 else str(all(row==decoded[0] for row in decoded))
        rows.append(dict(series=series,stream=stream,trial=trial,target=target,**result,
                     prior_gap=int(result["v11"]!=target),d1_gap=int(result["d1"]!=target),
                     guard_gap=int(result["v12"]!=target),decoded_agree=agree,
                     v11_note=old.get("error",""),v12_note=current.get("error","")))
    labels,msgs=zip(*get())
    old=legacy(list(msgs))
    checked=guard.receive(json.dumps(msgs))
    guard.require(len(old)==len(checked)==len(labels),"batch alignment")
    for key,msg,x,y in zip(labels,msgs,old,checked):add(key,x,d1.decode(**msg),y)
    first=next(msg for key,msg in zip(labels,msgs) if key[1:3]==("A","clean"))
    for trial,raw in lexical(first):
        parsed=json.loads(raw)
        try:current=guard.receive(raw)[0]
        except ValueError as e:current={"error":"batch held: "+str(e)}
        add(("lexical","A",trial,"reject"),legacy(parsed)[0],d1.decode(**parsed[0]),current)
    out.mkdir(parents=True,exist_ok=False)
    def save(file,data):
        with (out/file).open("w",newline="") as f:
            writer=csv.DictWriter(f,list(data[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
    save("paired.csv",rows)
    save("register.csv",[r for r in rows if any(r[k] for k in ("prior_gap","d1_gap","guard_gap")) or r["target"]=="mismatch" or r["decoded_agree"]=="False"])
    summary=[]
    for name in ("original","extended","additional","lexical","all"):
        group=[r for r in rows if r["series"]==name or name=="all"]
        counts=Counter(r["v12"] for r in group)
        summary.append(dict(series=name,cases=len(group),**{k:sum(r[k] for r in group) for k in ("prior_gap","d1_gap","guard_gap")},
                            matches=counts["match"],source_differences=counts["mismatch"],holds=counts["reject"]))
        print(summary[-1])
    save("totals.csv",summary)
    return rows
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
