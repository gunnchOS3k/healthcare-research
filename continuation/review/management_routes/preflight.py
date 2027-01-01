import sys, csv, io, importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("local_denominators",HERE/"denominators.py")
d=importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
names={"HSR":"Health Services Research","JHM":"Journal of Healthcare Management","JHAE":"Journal of Health Administration Education"}
def build():
    results,trace=d.score()
    ledger=d.index(d.read(HERE.parent/"venue_status.csv"),"candidate")
    hand=d.index(d.read(HERE.parents[1]/"inputs/handoff/control/papers_50.csv"),"id")
    expected={(i,k,v[k]) for i,v in ledger.items() for k in ("primary","alternate") if v[k] in names.values()}
    routes=[]
    checks=d.index(results,"check")
    for j in d.read(HERE/"judgments.tsv"):
        i,k=j["candidate"],j["role"]
        venue=names[j["journal"]]
        d.need(venue==hand[i]["primary" if k=="primary" else "alternative"],i)
        evidence=checks[j["evidence_key"]]
        d.need(evidence["candidate"]==i and ledger[i]["package_prepared"]=="no",i)
        routes.append(dict(candidate=i,role=k,venue=venue,screen=j["screen"],document=ledger[i]["document"],check=evidence["check"],source=evidence["source"],status="hold",open_issue=j["open_issue"]))
    d.need(len(routes)==len(expected)==14 and expected=={(r["candidate"],r["role"],r["venue"]) for r in routes},"coverage")
    out={}
    for name,data in (("routes",routes),("counts",results),("trace",trace)):
        f=io.StringIO()
        w=csv.DictWriter(f,fieldnames=data[0],lineterminator="\n")
        w.writeheader()
        w.writerows(data)
        out[name+".csv"]=f.getvalue().encode()
    return out
if __name__=="__main__":
    for name,content in build().items():
        if sys.argv[1:]==["--write"]:
            (HERE/name).write_bytes(content)
        d.need((HERE/name).read_bytes()==content,name)
