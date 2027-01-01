"""Offline source controls. Returns aggregate evidence only."""
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
import math
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent
C = D.parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def rows(data):
    return list(csv.DictReader(StringIO(data.decode("utf-8-sig"))))


def index(data, *keys):
    out = {}
    for row in data:
        key = tuple(row[x] for x in keys)
        key = key[0] if len(key) == 1 else key
        require(key not in out, "duplicate key")
        out[key] = row
    return out


def generator_replay(inputs):
    """Copy each inspected script alone, protecting scripts that write beside themselves."""
    evidence = {}
    streams = {"revenue": ("HF-03", "denied.csv"), "facility": ("FS-05", "weeks.csv"),
               "growth": ("HS-02", "appointments.csv"), "OR-01": ("OR-01", "cases.csv")}
    lines = (D / "generators.sha256").read_text().splitlines()
    require(len(lines) == 15, "generator count")
    for line in lines:
        expected, name = line.split()
        path = (D / name).resolve()
        key = path.parent.name
        code = path.read_bytes()
        require(digest(code) == expected, "generator version " + key)
        with TemporaryDirectory(dir=D) as tmp:
            tmp = Path(tmp)
            (tmp / "generate.py").write_bytes(code)
            historical = path.parent.parent == C.parent / "projects"
            args = [] if historical or key in streams else ["new"]
            if key in ("WR-01", "HI-03"):
                args = ["--output", "new"]
            proc = subprocess.run([sys.executable, "-I", "-B", "generate.py", *args],
                                  cwd=tmp, capture_output=True, check=True, timeout=30)
            tables = {streams[key]: proc.stdout} if key in streams else {}
            for file in tmp.rglob("*.csv"):
                who = key if historical else file.parent.parent.name
                tables[who, file.name] = file.read_bytes()
            require(tables, "empty generator " + key)
            for item, payload in tables.items():
                require(item not in evidence and payload == inputs.get(item), "generator " + str(item))
                evidence[item] = name[6:] if not historical else "../projects/" + key + "/generate.py"
    return evidence


def visit_stream():
    rng = random.Random(8600001)
    entries = []
    for start, end, per_hour in ((0,120,4),(120,360,6),(360,480,4)):
        at = start
        while True:
            at += -math.log1p(-rng.random()) * (60 / per_hour)
            if at >= end:
                break
            entries.append((len(entries)+1,at, rng.uniform(12,24),rng.uniform(30,90)))
    return entries


def check_operations(inputs):
    first = rows(inputs["HA-01","visits.csv"])
    expected = [[str(i), f"{a:.6f}", f"{d:.6f}", f"{s:.6f}"] for i,a,d,s in visit_stream()]
    require(expected == [list(r.values()) for r in first] and len(first)==45, "rounded stream")
    old = rows((C.parent / "projects/HA-01/results/visits.csv").read_bytes())
    export = [[r["visit"], *[f"{float(r[x]):.6f}" for x in ("arrival","intake","observation")]]
              for r in rows(inputs["EX-01","arrivals.csv"])
              if r["day"]=="1" and r["demand"]=="usual"]
    require(export == [list(r.values()) for r in old] and len(old)==28, "historical identity")
    clear = index(rows(inputs["HA-04","discharges.csv"]), "visit", "room")
    release = index(rows(inputs["FS-02","releases.csv"]), "visit", "room")
    require(len(clear)==8 and clear.keys()==release.keys(), "opening records")
    for key, row in clear.items():
        for distance in (300, 900):
            due = int(row["clear"]) + max(int(row["forms"]), int(row["transport"]) + (distance-300)//50)
            require(due==int(release[key]["departure"+str(distance)]), "derived departure")
    return {"rounded_visits":len(first), "historical_opening_visits_repeated":len(old),
            "paired_release_times":2*len(clear)}


def census(inputs):
    def read(k,n):
        return rows(inputs[k,n+".csv"])
    land = index(read("PH-02","tracts"), "GEO_ID")
    transport = index(read("PH-01","tracts"), "GEO_ID")
    require(len(land)==206 and land.keys()==transport.keys(), "tract frame")
    for geo, r in land.items():
        t = transport[geo]
        require([r[x] for x in ("NAME","lat","lon")] == [t[x] for x in ("NAME","lat","lon")], "geography")
        for suffix in ("_E001","_M001"):
            require(r["B28001"+suffix]==r["B28002"+suffix]==t["B08201"+suffix],"shared total")
    empty = sum(int(t["B08201_E001"])==0 for t in transport.values())
    require(empty==5,"empty tracts")
    homes = index(read("PH-01","households"),"GEO_ID")
    sizes = index(read("PH-01","sizes"),"GEO_ID","size")
    require(len(homes)==4 and len(sizes)==16, "size rows")
    for a,r in homes.items():
        for var,label in (("B08201_E001","households"),("B08201_E002","no_vehicle")):
            require(sum(int(sizes[a,g][label]) for g in ("1","2","3","4+"))==int(r[var]),"size total")
            if a.startswith("050"):
                require(sum(int(t[var]) for code,t in transport.items() if code[9:14]==a[-5:])==int(r[var]),
                        "county rollup")
    rep = index(read("PH-02","replicates"),"GEO_ID","table","line")
    require(set(rep) == {(g,v,l) for g in land for v,l in
                         (("B28001","1"),("B28001","11"),("B28002","1"),("B28002","4"))},"replicate frame")
    for g in land:
        for i in range(1,81):
            f = "Var_Rep"+str(i)
            require(rep[g,"B28001","1"][f]==rep[g,"B28002","1"][f],"replicate denominator")
    for shared in (("CP-01","vehicles.csv","PH-01"),("CP-01","tracts.csv","PH-02"),("CP-02","tracts.csv","PH-01")):
        a,b,c=shared
        require(inputs[a,b]==inputs[c,"tracts.csv"],"shared area source")
    return {"aligned_tracts":len(land),"empty_tracts":empty,"replicate_denominator_pairs":80*len(land)}


def mixed(inputs):
    sources = rows(inputs["GH-03","indicators.csv"])
    r = index(sources,"id")
    require(r["US-reference"]==dict(id="US-reference",year="2024",action="send",
            frame="office-physician",boundary="outside-organization",reported_pct="49"),"US reference")
    require(r["CA-public"]["reported_pct"]=="" and r["CA-public"]["action"]=="mixed","Canadian hold")
    require(len(r)==7 and sum(s.startswith("test-") for s in r)==5,"survey fixtures")
    pages = index(rows(inputs["PH-03","directory.csv"]),"page")
    require(len(pages)==5 and all(set(o)=={"page","region","organization","url","audited_utc"}
            and o["audited_utc"]=="2026-12-27" and o["url"].startswith("https://") for o in pages.values()),
            "directory frame")
    require(index(rows((C/"community/codes.csv").read_bytes()),"page").keys()==pages.keys(),"coding frame")
    panels = index(rows(inputs["HQ-01","input.csv"]),"Facility ID","Measure ID")
    bands = Counter((r["State"],r["Measure ID"],r["Start Date"],r["End Date"]) for r in panels.values())
    require(bands=={("IN","Hybrid_HWR","07/01/2024","06/30/2025"):114,
                    ("IN","READM_30_HF","07/01/2023","06/30/2025"):114}
            and len({f for f,_ in panels})==114,"CMS window")
    return {"unmatched_international_percentage":1, "invented_survey_examples":5, "directory_locators":len(pages),
            "facility_measure_pairs":len(panels)}
