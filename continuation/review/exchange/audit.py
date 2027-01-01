"""New technical checks. Never alter original fixtures."""
from pathlib import Path
import json, csv, hashlib, sys, subprocess, runpy, copy
from datetime import datetime,timedelta
from collections import Counter
from decimal import Decimal as D
C=Path(__file__).resolve().parent
L=C.parents[1]/"informatics"
P=C.parents[2]/"projects/HI-05"
def read(p):
    with p.open() as f: return list(csv.DictReader(f))
def obj(p):return json.loads(p.read_text())
def require(value,label):
    if not value: raise ValueError(label)
def dt(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def check():
    for line in (C/"freeze.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        require(hashlib.sha256((C/name).read_bytes()).hexdigest()==digest,name)
    r=P/"results"
    orig=read(P/"windows.csv")
    s=obj(P/"session.json")
    nums=[D(t["mean_abs_gyro_dps"]) for t in orig if t["mean_abs_gyro_dps"]]
    require(len(nums)==11 and sum(nums)==D('106.4'),"denominator")
    print("Mean observed %.2f, zero-filled %.2f"%(sum(nums)/11,sum(nums)/12))
    paths=read(r/"roundtrip.csv")
    labels=read(r/"mutations.csv")
    pilot=read(L/"results/trials.csv")
    for p in ("AA","AB","BA","BB"):
        data=sorted([x for x in paths if x["path"]==p],key=lambda t:int(t['minute']))
        require(len(data)==12 and Counter(t["state"] for t in data)=={"zero":2,"positive":9,"missing":1},p)
        for row,raw in zip(data,orig):
            i=int(raw['end_min'])
            start=dt(s["start_utc"])+timedelta(minutes=i-1)
            require(row["device"]==s["device_id"] and row["minute"]==str(i) and dt(row["start"])==start and
                dt(row["end"])==start+timedelta(seconds=59) and row["received"]==raw["received_packets"] and
                row["expected"]==raw["expected_packets"] and (D(row["speed_dps"]) if row["speed_dps"] else None)==
                (D(raw["mean_abs_gyro_dps"]) if raw["mean_abs_gyro_dps"] else None),p)
        old={x["trial"]:x["outcome"] for x in labels if x["path"]==p}
        require(Counter(old.values())=={"reject":15,"match":2,"mismatch":2},p)
        new={x["trial"]:x["outcome"] for x in pilot if x["stream"]==p[0]}
        require(new=={**old,"clean":"match"},p)
    require(len(paths)==48 and len(labels)==76 and len(pilot)==51,"counts")
    print("48 minute rows, 76 original variants, 38 matched motion variants across two streams")
    for key in ("HI-02","HI-05"):
        rows=[x for x in pilot if x["project"]==key]
        print(key,dict(Counter(x["outcome"] for x in rows)), "schema/parser holds",
              sum(x["schema"]=="reject" for x in rows),sum(x["parser"]=="reject" for x in rows))
    abstract=(P/"B02.md").read_text().split('## Abstract')[1].split('## Introduction')[0]
    print("Abstract words by whitespace including labels",len(abstract.split()))

def point_only(wire):
    return all('comparator' not in e['resource'].get('valueQuantity',{}) for e in wire['entry'])

def probe(full):
    # Run existing systems under test after the separate reconstruction.
    app=runpy.run_path(str(P/'run.py'))
    s=obj(P/'session.json')
    if full:
        sys.path.insert(0,str(L/'.deps'))
        import fhir.resources as f
        require(f.__fhir_version__=="4.0.1","wrong external version")
        from fhir.resources.bundle import Bundle
    def node(wire):
        cmd=["node",str(L/'receiver.cjs')]
        response=json.loads(subprocess.check_output(cmd,input=json.dumps([dict(wire=wire,session=s)]).encode()))[0]
        return response.get("rows",{}).get("2",{}).get("speed","reject")
    print('writer,comparator,reader_A,reader_B,node,after_external,guard')
    for k in "AB":
        wire=obj(P/'results'/f'bundle-{k}.json')
        for c in ("point","<","<=",">",">="):
            m=copy.deepcopy(wire)
            q=next(e["resource"] for e in m["entry"] if e["resource"]["id"]=="lab-12-002")["valueQuantity"]
            if c!="point": q["comparator"]=c
            values=[]
            for reader in ["reader_a","reader_b"]:
                try: values.append(app["receive"](s,json.dumps(m),app[reader])[1][-1])
                except ValueError: values.append("reject")
            if full:
                restored=json.loads(Bundle.parse_raw(json.dumps(m)).json())
                require(point_only(restored)==(c=="point"),"external comparator presence")
            require(point_only(m)==(c=="point"),"guard")
            print(k,c,*values,node(m),node(restored) if full else "unrun","pass" if point_only(m) else "hold",sep=",")
if __name__=='__main__':
    check()
    probe("--external" in sys.argv)
