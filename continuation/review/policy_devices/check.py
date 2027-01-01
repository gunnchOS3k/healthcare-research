"""Offline completeness checks only. No network, upload, text generation or submission decision."""
import csv, hashlib, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CONTROL=ROOT/"inputs/handoff/control"
def read(path):
    with path.open(encoding="utf-8-sig") as f:return list(csv.DictReader(f))
def require(ok):
    if not ok:raise ValueError("candidate, route or evidence changed")
pilot={"E01":"permissions/results/HG-02.csv","E02":"transport/results/HC-01.csv",
       "E03":"transport/results/HC-03.csv","E04":"continuity/results/HC-04.csv"}
control={r["id"]:r for r in read(CONTROL/"papers_50.csv") if r["id"] in pilot}
routes=read(HERE/"routes.csv")
require(len(routes)==8 and {(r["id"],r["venue"]) for r in routes}==
        {(i,r[v]) for i,r in control.items() for v in ("primary","alternative")})
require(all(r["decision"]=="HOLD" for r in routes))
require(not set(pilot).intersection(r["manuscript"] for r in read(CONTROL/"draft_inventory_18.csv")))
ai={r["paper_id"] for r in read(HERE.parent/"AI_use.csv")}
require(set(pilot)<=ai)
output=csv.writer(sys.stdout,lineterminator="\n")
output.writerow("id,primary,alternative,input,scenarios,pilot_sha256,decision".split(","))
for key,file in pilot.items():
    source=ROOT/file
    data=read(source)
    require(data and len({r["setting"] for r in data})==len(data))
    output.writerow([key,control[key]["primary"],control[key]["alternative"],file,len(data),
                     hashlib.sha256(source.read_bytes()).hexdigest(),"HOLD"])
