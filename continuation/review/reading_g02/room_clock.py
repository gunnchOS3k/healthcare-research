"""Exact paired audit for the eight frozen clearance rows. No random inputs."""
import csv
from collections import defaultdict
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "../../operations"
WINDOWS = {"standard": (420,900), "staggered": (600,1020)}


def inputs():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if sha256((HERE/name).read_bytes()).hexdigest() != digest:
            raise ValueError("Input changed " + name)
    with (SOURCE / "HA-04/discharges.csv").open() as f:
        jobs = [{k: v if k=="visit" else int(v) for k,v in r.items()} for r in csv.DictReader(f)]
    return jobs


def leave(job, lag, extra):
    if not 0 <= lag <= job["forms"]:
        raise ValueError("lag")
    return job["clear"] + max(job["forms"], lag + job["transport"] + extra)


def run_group(jobs, offsets, minutes, busy, lags, extra):
    """Return new constraints and trace, with no outside arrivals."""
    free = list(busy)
    ledger = []
    order = sorted((leave(job,lag,extra),job["visit"],job,lag) for job,lag in zip(jobs,lags))
    for depart, visit, job, lag in order:
        possible = []
        for crew, window in enumerate(offsets):
            available = max(free[crew],depart)
            day = 0
            while available + minutes > window + day*1440 + 480:
                day += 1
            possible.append((max(available,window + 1440*day),crew,day))
        start,crew,day = min(possible)
        ready = start + minutes
        free[crew] = ready
        ledger.append(dict(visit=visit,room=job["room"],lag=lag,clear=job["clear"],
                           forms_end=job["clear"]+job["forms"],
                           transport_end=job["clear"]+lag+job["transport"]+extra,
                           depart=depart,crew=crew,shift_day=day,start=start,ready=ready,
                           queue=start-depart,gap=ready-depart,common=ready-job["clear"]))
    return tuple(free),ledger


def contrast(a,b):
    return (sum(r["depart"] for r in b) - sum(r["depart"] for r in a),
            sum(r["ready"] for r in b) - sum(r["ready"] for r in a),
            sum(r["ready"]>=1440 for r in b) - sum(r["ready"]>=1440 for r in a))


def arrangements(jobs):
    """Only jointly permute visits whose possible departure envelopes touch."""
    ordered = sorted(jobs,key=lambda r: (leave(r,0,0),r["visit"]))
    chunks = []
    upper = -1
    for j in ordered:
        if leave(j,0,0)>upper:
            chunks.append([])
        chunks[-1].append(j)
        upper = max(upper,leave(j,j["forms"],12))
    return chunks


def add(container, key, count, witness):
    if key in container:
        old, sample = container[key]
        container[key] = old+count, min(sample,witness)
    else:
        container[key] = count, witness


def solve(jobs, roster, minutes, variants=None):
    if minutes not in (30,45,60):
        raise ValueError("duration outside frozen grid")
    offsets = WINDOWS[roster]
    variants = variants or {j["visit"]:range(j["forms"]+1) for j in jobs}
    chunks = arrangements(jobs)
    states = {((0,0),(0,0)): {(0,0,0): (1,())}}
    for pos,chunk in enumerate(chunks):
        next_floor = leave(chunks[pos+1][0],0,0) if pos+1 < len(chunks) else 10**6
        nxt = defaultdict(dict)
        for state, prior in states.items():
            alternatives = {}
            for lags in product(*(variants[j["visit"]] for j in chunk)):
                transitions = [run_group(chunk,offsets,minutes,busy,lags,extra)
                               for busy,extra in zip(state,(0,12))]
                later = tuple(tuple(end if end>next_floor else 0 for end in busy)
                              for busy,trace in transitions)
                difference = contrast(transitions[0][1],transitions[1][1])
                path = tuple((j["visit"],lag) for j,lag in zip(chunk,lags))
                add(alternatives,(later,difference),1,path)
            for (later,delta),(ways,example) in alternatives.items():
                for partial,(count,sample) in prior.items():
                    combined = tuple(a+b for a,b in zip(partial,delta))
                    add(nxt[later],combined,ways*count,tuple(sorted(sample+example)))
        states = nxt
    result, = states.values()
    if sum(x[0] for x in result.values()) != prod(len(v) for v in variants.values()):
        raise ValueError("Lost lag vectors")
    return result


def metrics(key):
    d,ready,late = key
    return dict(departure_delta=d,common_delta=ready,gap_delta=ready-d,next_day_delta=late)


def calculate():
    jobs = inputs()
    tables = defaultdict(list)
    for roster,minutes in product(WINDOWS,(30,45,60)):
        group = dict(roster=roster,clean_min=minutes)
        dist = solve(jobs,roster,minutes)
        paths = {"parallel":(0,)*8,"serial":tuple(j["forms"] for j in jobs)}
        for idx in ("common_delta","gap_delta"):
            for direction,k in [("min",1),("max",-1)]:
                selected = min(dist,key=lambda state: (k*metrics(state)[idx],dist[state][1]))
                paths[idx+"_"+direction] = tuple(v for _,v in dist[selected][1])
        summary = dict(**group,lag_vectors=sum(c for c,path in dist.values()))
        for name,lags in paths.items():
            traces = []
            for extra in (0,12):
                _,rows = run_group(jobs,WINDOWS[roster],minutes,(0,0),lags,extra)
                traces.append(rows)
                key = dict(**group,case=name,metres=300+50*extra)
                tables["witness"].extend(dict(**key,**r) for r in rows)
                tables["totals"].append(dict(**key,
                    departure_after_clear=sum(r["depart"]-r["clear"] for r in rows),
                    queue=sum(r["queue"] for r in rows),clean=8*minutes,
                    gap=sum(r["gap"] for r in rows),common=sum(r["common"] for r in rows),
                    ready_by_1800=sum(r["ready"]<=1080 for r in rows),
                    next_day=sum(r["ready"]>=1440 for r in rows)))
            score = contrast(*traces)
            if score not in dist:
                raise ValueError("Invalid witness")
            for measure in ("common_delta","gap_delta"):
                if name in ("parallel","serial"):
                    summary[name+"_"+measure] = metrics(score)[measure]
                if name.startswith(measure):
                    summary[name] = metrics(score)[measure]
        summary["gap_shorter_ready_later"] = sum(n for (d,a,h),(n,_) in dist.items() if 0<a<d)
        summary["extra_next_day"] = sum(n for (d,a,h),(n,_) in dist.items() if h>0)
        summary["common_improves"] = sum(n for (d,a,h),(n,_) in dist.items() if a<0)
        summary["gap_ties"] = sum(n for (d,a,h),(n,_) in dist.items() if a==d)
        tables["bounds"].append(summary)
        for state,(n,_) in sorted(dist.items()):
            tables["distribution"].append(dict(**group,**metrics(state),vectors=n))
    return tables


def build(out):
    data = calculate()
    out.mkdir(exist_ok=False)
    for name, rows in data.items():
        with (out/(name+".csv")).open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__=="__main__":
    build(Path(sys.argv[1]))
