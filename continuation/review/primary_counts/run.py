"""Aggregate numerical cross-checks only, with exact fractional arithmetic."""
import argparse
import csv
import hashlib
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from itertools import product
from math import ceil, floor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "reading_e01"
HALF = Q(1,200)
CLOCK,SECONDS,BLOCK = 119,20,53
DIVISORS = (24,8,4,2)


def read(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def write(p,records):
    with p.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def decimal(x,n=6):
    with localcontext() as c:
        c.prec=55
        return f"{Decimal(x.numerator)/Decimal(x.denominator):.{n}f}"


def inputs():
    manifest=HERE/"inputs.sha256"
    check(hashlib.sha256(manifest.read_bytes()).hexdigest()==
          (HERE/"frozen.txt").read_text().splitlines()[1].split()[0],"Freeze changed")
    for line in manifest.read_text().splitlines():
        digest,name=line.split("  ",1)
        check(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,"Input changed "+name)
    records=read(HERE/"study.csv")
    check([r["case"] for r in records]==["P"+str(i) for i in range(1,27)],"Case identities")
    by_id={r["case"]:r for r in records}
    for k,r in by_id.items():
        bins=counts(r)
        check(sum(bins)==16 and min(bins)>=0,"Sensor allocation")
        for name in ("ethernet","wifi"):
            check(Q(r[name+"_rate"])>HALF,"Missing rate")
            reduced=r[name+"_reduction"]
            check((not reduced and k=="P26") or (k!="P26" and HALF<Q(reduced)<100-HALF),"Bad ratio")
    return by_id


def counts(r):
    return tuple(int(r["nominal_"+str(i)]) for i in (5,15,30,60))


def case_source(k,assignment):
    if assignment=="table":
        return k
    if assignment=="paragraph":
        return {"P1":"P26","P26":"P1"}.get(k,k)
    raise ValueError("Unknown assignment")


def reduction(x,base):
    return 100*(1-Q(x)/base)


def reference_range(x,p):
    # For fixed reduction p, reference = x / (1 - p/100).
    if x<=HALF or p+HALF>=100:
        raise ValueError("Invalid magnitude")
    return 100*(x-HALF)/(100-p+HALF),100*(x+HALF)/(100-p-HALF)


def status(lo,hi):
    return "disjoint" if lo>hi else "edge" if lo==hi else "interior"


def ratio_checks(records):
    prior={r["table5_path"]:r for r in read(OLD/"results/published.csv")}
    source={r["table5_path"]:r for r in read(OLD/"external.csv")}
    details=[]
    summary=[]
    for name,title in (("ethernet","Ethernet"),("wifi","Wi-Fi")):
        base=Q(records["P26"][name+"_rate"])
        intervals=[(base-HALF,base+HALF,"P26")]
        path=[]
        for k,r in records.items():
            if k=="P26":
                continue
            x,p=Q(r[name+"_rate"]),Q(r[name+"_reduction"])
            low,high=reference_range(x,p)
            intervals.append((low,high,k))
            path.append(dict(path=title,case=k,printed_pct=decimal(p,2),
                             direct_pct=decimal(reduction(x,base)),
                             direct_agrees=int(abs(reduction(x,base)-p)<=HALF),
                             reference_min=decimal(low,10),reference_max=decimal(high,10),
                             individual=status(max(low,base-HALF),min(high,base+HALF))))
            if k=="P1":
                control=dict(table5_path=title,P1_kB_per_s=decimal(x,2),P26_kB_per_s=decimal(base,2),
                       printed_reduction_pct=decimal(p,2),recalculated_pct=decimal(reduction(x,base),2),
                       lower_pct=decimal(reduction(x+HALF,base-HALF)),
                       upper_pct=decimal(reduction(x-HALF,base+HALF)),
                       rounding_compatible=str(int(path[-1]["individual"]!="disjoint")))
                check(control==prior[title] and all(control[c]==v for c,v in source[title].items()),
                      "Historical endpoint "+title)
        lower=max(x[0] for x in intervals)
        upper=min(x[1] for x in intervals)
        witness=(lower+upper)/2 if lower<upper else None
        for a in path:
            k=a["case"]
            p,x=Q(a["printed_pct"]),Q(records[k][name+"_rate"])
            if witness is None:
                a["example_rate_exact"]=""
                continue
            low=max(x-HALF,witness*(1-(p+HALF)/100))
            high=min(x+HALF,witness*(1-(p-HALF)/100))
            check(low<high,"No interior numerator example")
            a["example_rate_exact"]=str((low+high)/2)
        details.extend(path)
        summary.append(dict(path=title,prior_endpoint="matched",reductions=len(path),
                        direct_agree=sum(x["direct_agrees"] for x in path),
                        individually_interior=sum(x["individual"]=="interior" for x in path),
                        shared=status(lower,upper),reference_min_exact=str(lower),
                        reference_max_exact=str(upper),reference_min=decimal(lower,10),
                        reference_max=decimal(upper,10),binding_min=" ".join(x[2] for x in intervals if x[0]==lower),
                        binding_max=" ".join(x[2] for x in intervals if x[1]==upper),
                        example_reference_exact=str(witness) if witness is not None else ""))
    return details,summary


def pattern(groups,mode):
    if mode=="nested":
        return groups
    if mode=="additive":
        return tuple(sum(groups[i:]) for i in range(4))
    raise ValueError("Unknown cadence")


def schedule(groups,mode,phase):
    # Multiples of each divisor in the half-open sample window (phase, phase+2380].
    frames=tuple((phase+CLOCK*SECONDS)//d-phase//d for d in DIVISORS)
    weights=pattern(groups,mode)
    blocks=sum(f*m for f,m in zip(frames,weights))
    active=[f for f,m in zip(frames,weights) if m]
    return (max(active) if mode=="nested" else sum(active)),blocks


def compatible(rate,unit,frames,blocks):
    minimum=(rate-HALF)*unit*SECONDS
    maximum=(rate+HALF)*unit*SECONDS
    low=max(0,ceil((minimum-BLOCK*blocks)/frames))
    high=floor((maximum-BLOCK*blocks)/frames)
    return set(range(low,high+1))


def account(records,assignment,mode,unit):
    keys=dict(assignment=assignment,cadence=mode,bytes_per_unit=unit)
    cases=[]
    cost_sets=[]
    for k,r in records.items():
        origin=case_source(k,assignment)
        configs={schedule(counts(records[origin]),mode,phase) for phase in range(24)}
        rate=Q(r["ethernet_rate"])
        cost=set.union(*(compatible(rate,unit,n,b) for n,b in configs))
        cost_sets.append(cost)
        body=min(BLOCK*b for n,b in configs)
        upper=(rate+HALF)*unit*SECONDS
        shortfall=max(0,body-upper)
        cases.append(dict(**keys,case=k,configuration=origin,
                      min_frames=min(n for n,b in configs),max_frames=max(n for n,b in configs),
                      min_body_bytes=body,max_reported_bytes=decimal(upper,3),
                      minimum_body_gap_bytes=decimal(shortfall,3),fails_body=int(body>upper),
                      minimum_body_unaccounted_pct=decimal(Q(100)*shortfall/body),
                      effective_overhead_options=" ".join(map(str,sorted(cost))) or "none"))
    inside=set.intersection(*cost_sets[1:-1])
    whole=set.intersection(*cost_sets)
    summary=dict(**keys,body_exceeds=sum(r["fails_body"] for r in cases),
                 body_exceeds_interior=sum(r["fails_body"] for r in cases[1:-1]),
                 individual_overhead_fits=sum(bool(x) for x in cost_sets),
                 common_overhead_P2_to_P25=" ".join(map(str,sorted(inside))) or "none",
                 common_overhead_all=" ".join(map(str,sorted(whole))) or "none")
    return cases,summary


def full_rate(config,mode):
    check(sorted(config)==[0,0,0,16],"Needs one full group")
    weights=pattern(config,mode)
    # Every active frequency is a full frame in this calibration comparison.
    return sum(Q(CLOCK,d) for d,w in zip(DIVISORS,weights) if w)


def endpoints(records):
    rows=[]
    for assignment,mode in product(("table","paragraph"),("nested","additive")):
        scale=sum(full_rate(counts(records[k]),mode) for k in ("P24","P25"))
        measured=sum(Q(records[k]["ethernet_rate"]) for k in ("P24","P25"))
        for k in ("P1","P26"):
            freq=full_rate(counts(records[case_source(k,assignment)]),mode)
            factor=freq/scale
            predicted=measured*factor
            actual=Q(records[k]["ethernet_rate"])
            lo,hi=(measured-2*HALF)*factor,(measured+2*HALF)*factor
            match=status(max(lo,actual-HALF),min(hi,actual+HALF))
            rows.append(dict(assignment=assignment,cadence=mode,case=k,
                 calibration_sum_rate=decimal(measured,2),effective_full_frame_units=decimal(measured/scale,9),
                 frequency_ratio=str(factor),observed=decimal(actual,2),predicted=decimal(predicted),
                 predicted_low=decimal(lo),predicted_high=decimal(hi),overlap=match,
                 relative_absolute_error_pct=decimal(100*abs(predicted-actual)/actual)))
    return rows


def build(dest):
    records=inputs()
    ratios,common=ratio_checks(records)
    cases,summary=[],[]
    for setting in product(("table","paragraph"),("nested","additive"),(1000,1024)):
        lines,row=account(records,*setting)
        cases.extend(lines)
        summary.append(row)
    dest.mkdir(exist_ok=False)
    for name,table in (("ratios",ratios),("common",common),("cases",cases),
                       ("size_check",summary),("endpoints",endpoints(records))):
        write(dest/(name+".csv"),table)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    build(parser.parse_args().destination)
