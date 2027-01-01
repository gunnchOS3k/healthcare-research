"""Replay the unchanged v1 pilot and new semantic probes against the wrapper."""
import sys,tempfile,json,copy,subprocess,runpy
from pathlib import Path
from audit import C,L,P,require,obj
def verify(full):
    lab=runpy.run_path(str(L/"run.py"))
    check=lab["external"]() if full else None
    baseline=[]
    with tempfile.TemporaryDirectory() as d:
        for project,stream,name,label,m,expected,session in lab["batch"](Path(d)):
            baseline.append(dict(wire=m,session=session))
            if full:
                restored=check(m)[2]
                if restored is not None: baseline.append(dict(wire=restored,session=session))
    require(len(baseline)==(101 if full else 51),"pilot size")
    controls=json.loads(subprocess.check_output(["node",str(L/"receiver.cjs")],input=json.dumps(baseline),text=True))
    probes=[]
    for k in "AB":
        for c in ("<","<=",">",">="):
            m=obj(P/'results'/f'bundle-{k}.json')
            q=next(e["resource"] for e in m["entry"] if e["resource"]["id"]=="lab-12-002")["valueQuantity"]
            q["comparator"]=c
            probes.append(dict(wire=m,session=obj(P/'session.json')))
            if full:
                restored=check(m)[2]
                require(restored is not None,"unexpected parser rejection")
                probes.append(dict(wire=restored,session=obj(P/'session.json')))
    duplicate=copy.deepcopy(baseline[0])
    duplicate["wire"]["entry"][2]["resource"]["length"]["comparator"]=">"
    probes.append(duplicate)
    # Interleave holds with retained traffic, preserving original order.
    for i,p in enumerate(probes):
        baseline.insert(2*i,p)
        controls.insert(2*i,{"error":"qualified quantity requires review"})
    actual=json.loads(subprocess.check_output([sys.executable,"-B",str(C/"receiver11.py")],
                                             input=json.dumps(baseline),text=True))
    require(actual==controls,"output changed or hold missed")
    print("1.1 preserved",len(controls)-len(probes),"prior outputs. Held",len(probes)-1,
          "bound motion requests plus one qualified duration. All positions matched.")
if __name__=="__main__":verify("--external" in sys.argv)
