"""Feasibility of aggregate displays only. No call records are created."""

import argparse
import csv
import hashlib
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent/"reading_d03"
FIELDS = ("calls","network","offer","in_person")
R, I = (6,"Rochester"), (9,"Buffalo")


def verify():
    for name in ("inputs.sha256","frozen.txt"):
        if not (ROOT/name).is_file():
            raise ValueError("Missing freeze")
    manifest = ROOT/"inputs.sha256"
    if hashlib.sha256(manifest.read_bytes()).hexdigest() != (ROOT/"frozen.txt").read_text().splitlines()[1].split()[0]:
        raise ValueError("Unexpected manifest")
    for line in manifest.read_text().splitlines():
        expected, name = line.split("  ",1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=expected:
            raise ValueError(name)


def read(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def save(p, rows):
    with p.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def vector(row):
    return tuple(int(row[k]) for k in FIELDS)


def total(items):
    return tuple(map(sum,zip(*items)))


def diff(a,b):
    return tuple(x-y for x,y in zip(a,b))


def load():
    detail=read(PREVIOUS/"ny_detail.csv")
    source={(int(r["table"]),r["city"]):{} for r in detail}
    for r in detail:
        source[int(r["table"]),r["city"]][r["profile"]]=vector(r)
    summary={r["unit"]:vector(r) for r in read(PREVIOUS/"ny_summary.csv")}
    if len(source)!=18 or len(detail)!=36 or any(set(v)!={"A","B"} for v in source.values()):
        raise ValueError("Missing block")
    base={k:total(v.values()) for k,v in source.items()}
    delta={c:diff(summary[c],total(base[k] for k in base if k[1]==c))
           for c in set(k[1] for k in base)}
    if {c for c,d in delta.items() if any(d)}!={"Rochester"} or [k for k in base if k[1]=="Rochester"]!=[R]:
        raise ValueError("Not a single affected city block")
    base[R]=summary["Rochester"]
    if total(base.values())!=summary["all"] or total((summary["A"],summary["B"]))!=summary["all"]:
        raise ValueError("Inconsistent summary")
    return source,summary,base


def valid(v, nested):
    n,network,offer,ip=v
    return n>=1 and 0<=network<=n and 0<=ip<=offer<=n and (not nested or offer<=network)


def choices(combined,nested):
    return [v for v in product(*(range(x+1) for x in combined))
            if valid(v,nested) and valid(diff(combined,v),nested)]


def buckets(v):
    n,k,a,p=v
    return n-k,k-a,a-p,p


def fill(v):
    u,k,o,p=v
    return sum(v),k+o+p,o+p,p


def allocate(remaining, target):
    # Both profiles first receive one unconfirmed call in every retained
    # block. Fill the rest by disjoint count classes. Failure is undecided.
    capacities={k:buckets(v) for k,v in remaining.items()}
    need=list(buckets(target))
    need[0]-=len(remaining)
    if min(need)<0:
        raise ArithmeticError("Construction failed")
    assignment={}
    for k,v in capacities.items():
        caps=list(v)
        caps[0]-=2
        if min(caps)<0:
            raise ArithmeticError("Insufficient slack")
        use=[min(a,b) for a,b in zip(caps,need)]
        need=list(diff(need,use))
        use[0]+=1
        assignment[k]=fill(use)
    if any(need) or total(assignment.values())!=target:
        raise ArithmeticError("Alternative completion test needed")
    return assignment


def free_pairs(base,summary,nested):
    remaining={k:v for k,v in base.items() if k not in (R,I)}
    pairs=list(product(choices(base[R],nested),choices(base[I],nested)))
    # Every omitted split has a constructive extension if each retained
    # class has sufficient total and every block can reserve one per profile.
    # Check every distinct omitted total, since the residual depends only on it.
    for omitted in set(total(x) for x in pairs):
        allocate(remaining,diff(summary["A"],omitted))
    return pairs


def limited(base,source,summary,nested):
    original={k:values["A"] for k,values in source.items() if k!=R}
    only=diff(summary["A"],total(original.values()))
    if not valid(only,nested) or not valid(diff(base[R],only),nested):
        raise ValueError("No single block solution")
    first={**original,R:only}
    two={(only,original[I]):first}
    for r in choices(base[R],nested):
        if r==only:
            continue
        for changed, old in original.items():
            proposed=total([old,diff(only,r)])
            if valid(proposed,nested) and valid(diff(base[changed],proposed),nested):
                updated={**first,R:r,changed:proposed}
                two.setdefault((r,updated[I]),updated)
    return {(only,original[I]):first},two


def score(pairs,summary):
    scores={}
    for pair in pairs:
        a=diff(summary["A"],total(pair))
        b=diff((356,131,51,29),a)
        scores[pair]=Fraction(a[2],a[0])-Fraction(b[2],b[0])
    return scores


def profiles(source,summary,base):
    retained={k:v for k,v in base.items() if k not in (R,I)}
    if total(retained.values())!=(356,131,51,29):
        raise ValueError("Unexpected restricted margin")
    rows,witnesses,single=[],[],[]
    for nested,rule in ((False,"separate"),(True,"nested")):
        minimal,two=limited(base,source,summary,nested)
        if any(not valid(v,nested) for k in retained for v in source[k].values()):
            raise ValueError("Baseline profile incompatible")
        for scope,pairs in (("one",minimal),("at_most_two",two),
                            ("free",free_pairs(base,summary,nested))):
            scores=score(pairs,summary)
            unique=set(scores.values())
            for label,selected in (("minimum",min(scores,key=scores.get)),("maximum",max(scores,key=scores.get))):
                gap=scores[selected]
                a=diff(summary["A"],total(selected))
                b=diff(total(retained.values()),a)
                if scope=="free":
                    assignment={**allocate(retained,a),R:selected[0],I:selected[1]}
                else:
                    assignment=pairs[selected]
                key=dict(margins=rule,scope=scope,extreme=label)
                rows.append(dict(**key,omitted_split_pairs=len(scores),distinct_differences=len(unique),
                                 a_calls=a[0],a_offers=a[2],b_calls=b[0],b_offers=b[2],
                                 a_minus_b_exact=str(gap),percentage_points=f"{float(gap*100):.6f}"))
                for k,v in base.items():
                    for profile,x in (("A",assignment[k]),("B",diff(v,assignment[k]))):
                        if not valid(x,nested):
                            raise ValueError("Inadmissible witness")
                        witnesses.append(dict(**key,table=k[0],city=k[1],profile=profile,
                                         flag_selected=int(k in retained),
                                         **dict(zip(FIELDS,x))))
                        if scope=="one" and k==R and label=="minimum" and not nested:
                            for name,vec in (("printed",source[R][profile]),
                                             ("labels_swapped",source[R]["B" if profile=="A" else "A"]),
                                             ("conditional_residual",x)):
                                single.append(dict(profile=profile,basis=name,**dict(zip(FIELDS,vec))))
    return rows,witnesses,single


def percent(k,n,rule="nearest"):
    if not 0<=k<=n or n<=0:
        raise ValueError("Invalid denominator")
    return (200*k+(n if rule=="nearest" else 0))//(2*n)


def values(seq):
    return " ".join(str(x) for x in seq) or "none"


def percentages(source):
    out=[]
    for r in read(ROOT/"rates.csv"):
        cells=[v for (t,city),profiles in source.items()
               if t==int(r["table"]) and r["city"] in (city,"all")
               for profile,v in profiles.items() if r["profile"] in (profile,"all")]
        n,_,k,_=total(cells)
        printed=(int(r["success"]),int(r["complement"]))
        good=lambda d:(percent(k,d),100-percent(k,d))==printed
        out.append(dict(**r,calls=n,offers=k,recomputed_success=percent(k,n),
                        complement_after=100-percent(k,n),rounded_separately=percent(n-k,n),
                        agrees_after=int(good(n)),possible_denominators=values(
                            d for d in range(max(1,k),n+1) if good(d))))
    return out


def australia():
    inventory=[]
    for row in read(ROOT/"australia.csv"):
        k,p,n=map(int,(row["count"],row["display_percent"],row["printed_or_assumed_base"]))
        for rule in ("nearest","floor"):
            inventory.append(dict(**row,rule=rule,at_base=percent(k,n,rule),
                numerators_at_base=values(j for j in range(n+1) if percent(j,n,rule)==p),
                possible_denominators_up_to_102=values(m for m in range(k,103) if percent(k,m,rule)==p),
                at_directories=percent(k,101,rule),at_all_tools=percent(k,102,rule)))
    # Any union between the largest band and 72 can be attained by placing
    # consecutive memberships round a cycle of that size. No band repeats a slot.
    coverage=[]
    bands=[4,3,8,16,42]
    for count in range(max(bands),73):
        start=0
        union=set()
        for amount in bands:
            slots={(start+i)%count for i in range(amount)}
            if len(slots)!=amount:
                raise ValueError("Repeated membership")
            union.update(slots)
            start+=amount
        if len(union)!=count:
            raise ValueError("Incomplete construction")
        coverage.append(dict(covered=count,unclassified_of_72=72-count,
                             extra_memberships=sum(bands)-count,partition=int(count==sum(bands))))
    return inventory,coverage


def build(directory):
    verify()
    source,summary,base=load()
    bounds,witnesses,one=profiles(source,summary,base)
    inventory,coverage=australia()
    selected=percentages(source)
    directory.mkdir(exist_ok=False)
    for name,rows in (("new_york",bounds),("examples",witnesses),("rochester",one),
                      ("selected_rates",selected),("australia",inventory),("year_bands",coverage)):
        save(directory/(name+".csv"),rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    build(parser.parse_args().destination)
