"""Offline, fictional, indivisible grant starts with a separate reviewer calendar."""
import csv
import hashlib
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2]/"projects"/"RA-02"
TOPICS = ("access","operations","workforce","informatics","methods")
RULES = ("control","full","conflict","absence","joint","alternate")
SEATS = {"X":("access","workforce"),"Y":("operations","informatics","methods")}


def read(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def verify():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        digest,name = line.split("  ",1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Frozen input changed "+name)


def pieces(letters):
    for n in range(len(letters)+1):
        for group in itertools.combinations(letters,n):
            yield "".join(group)


def load():
    rows = read(SOURCE/"proposals.csv")
    if sorted(x["id"] for x in rows)!=list("ABCDEFGH"):
        raise ValueError("Unexpected proposal inventory")
    proposals = {p["id"]:{k:int(v) for k,v in p.items() if k not in ("id","project")} for p in rows}
    return proposals,json.loads((SOURCE/"limits.json").read_text())


def price(data,plan):
    values = [data[k] for k in plan]
    return dict(plan=plan or "none",grants=len(plan),priorities=sum(any(p[t] for p in values) for t in TOPICS),
                **{field:sum(p[field] for p in values) for field in ("award_usd","internal_usd","hours")})


def rank(row):
    return -row["priorities"],-row["award_usd"],row["internal_usd"],row["plan"]


def eligible(data,k,month,rule):
    if rule not in RULES or month not in (1,2,3):
        raise ValueError("Undeclared reviewer state")
    if rule=="control":
        return ("-",)
    options = []
    for seat,fields in SEATS.items():
        if not any(data[k][field] for field in fields):
            continue
        if k=="B" and seat=="Y" and rule in ("conflict","joint","alternate"):
            continue
        if month==1 and ((seat=="X" and rule in ("absence","joint"))
                         or (seat=="Y" and rule=="alternate")):
            continue
        options.append(seat)
    return tuple(options)


def assign(data,plan,months,rule):
    if rule=="control":
        return [("-" * len(plan))]
    options = [eligible(data,k,m,rule) for k,m in zip(plan,months)]
    return ["".join(staff) for staff in itertools.product(*options)
            if len(set(zip(months,staff)))==len(plan)]


def loads(data,plan,months):
    return tuple(sum(data[k]["hours"] for k,m in zip(plan,months) if m==n) for n in (1,2,3))


def timings(data,plan,late,cap):
    windows = [range(data[k]["ready"]+int(k in late)*data[k]["late_by"],data[k]["latest"]+1) for k in plan]
    for dates in itertools.product(*windows):
        if max(loads(data,plan,dates))<=cap:
            yield dates


def calendar(data,plan,months,seats):
    hours = loads(data,plan,months)
    return dict(schedule=" ".join(k+str(m) for k,m in zip(plan,months)) or "none",
                reviewers=" ".join(k+s for k,s in zip(plan,seats)) or "none",
                m1=hours[0],m2=hours[1],m3=hours[2])


def certificate(data,plan,dates,rule):
    # Enumerate simultaneous subsets and expose the largest shortage of reviewer seats.
    candidates = []
    for month in range(1,4):
        together = "".join(k for k,m in zip(plan,dates) if m==month)
        for group in pieces(together):
            lanes = sorted({x for k in group for x in eligible(data,k,month,rule)})
            if len(group)>len(lanes):
                candidates.append((len(lanes)-len(group),month,group,"".join(lanes)))
    if not candidates:
        return dict(month="",projects="",available="",shortage=0)
    gap,month,group,seats = min(candidates)
    return dict(month=month,projects=group,available=seats or "none",shortage=-gap)


def robust(data,plans,states):
    outcomes,witnesses = [],[]
    for level in ("projects","months","reviewers"):
        def match(plan,entry):
            months,seats = entry
            if level=="projects":
                return plan
            if level=="months":
                return plan,months
            return plan,months,seats
        common = None
        for state in states.values():
            signatures = {match(plan,p) for plan in state for p in state[plan]}
            common = signatures if common is None else common & signatures
        survivors = {c if level=="projects" else c[0] for c in common}
        pick = min(survivors,key=lambda p:rank(plans[p]))
        choice = min(c for c in common if (c if level=="projects" else c[0])==pick)
        alternatives = []
        for (late,rule),state in states.items():
            months,seats = min(p for p in state[pick] if match(pick,p)==choice)
            alternatives.append((months,seats))
            witnesses.append(dict(fixed=level,late=late or "none",review=rule,plan=pick or "none",
                                  **calendar(data,pick,months,seats)))
        outcomes.append(dict(fixed=level,states=len(states),feasible_plans=len(survivors),
                             commitments=len(common),**plans[pick],
                             calendars_used=len({a for a,b in alternatives}),
                             assignments_used=len(set(alternatives))))
    return outcomes,witnesses


def controls(reference):
    old = read(SOURCE/"results/feasible.csv")
    def label(x):
        return int(x["budget_usd"]),int(x["monthly_hours"]),("" if x["files"]=="timely" else "BCE")
    rows = {(label(row),row["plan"]):row for row in old}
    recovered = 0
    for key,state in reference.items():
        for plan,record in state.items():
            oldrow = rows[key,plan or "none"]
            for field in ("plan","grants","priorities","hours","award_usd","internal_usd",
                          "schedule","m1","m2","m3"):
                if str(record[field])!=oldrow[field]:
                    raise ValueError("Feasible assignment changed")
            recovered += 1
    if len(old)!=recovered:
        raise ValueError("Incomplete original feasible set")
    decisions = [w for w in read(SOURCE/"results/decisions.csv") if w["policy"]=="calendar"]
    for row in decisions:
        candidates = reference[label(row)]
        pick = min(candidates.values(),key=rank)
        if pick["plan"]!=row["plan"] or len(candidates)!=int(row["eligible"]):
            raise ValueError("Original calendar mismatch")
    supp = read(HERE.parents[1]/"extensions"/"ops"/"results"/"RA-02.csv")
    checked = 0
    for row in supp:
        if row["setting"] in ("base-0-0","base-16-0"):
            candidates = reference[130000,84-int(row["setting"].split("-")[1]),""]
            winner = min(candidates.values(),key=rank)
            mask = sum(2**(ord(k)-65) for k in winner["plan"])
            if mask!=int(row["plan_mask"]) or len(candidates)!=int(row["eligible"]):
                raise ValueError("Supplementary mismatch")
            checked += 1
    return [dict(check=name,rows=n,differences=0) for name,n in
            (("original feasible",recovered),("original calendar",len(decisions)),("supplement controls",checked))]


def study(data,limits):
    letters = "".join(sorted(data))
    plans = {p:price(data,p) for p in pieces(letters)}
    patterns = list(pieces("".join(k for k in letters if data[k]["late_by"])))
    choices,proof,summary = [],[],[]
    states,reference = {},{}
    for cap,late in itertools.product(limits["monthly_hours"],patterns):
        raw = {p:list(timings(data,p,late,cap)) for p in plans
               if plans[p]["internal_usd"]<=max(limits["budgets_usd"])}
        for rule in RULES:
            assigned = {p:[(dates,seats) for dates in options for seats in assign(data,p,dates,rule)]
                        for p,options in raw.items()}
            for budget in limits["budgets_usd"]:
                feasible = {p:items for p,items in assigned.items() if items and plans[p]["internal_usd"]<=budget}
                winner = min(feasible,key=lambda p:rank(plans[p]))
                months,seats = min(feasible[winner])
                baseline = min((p for p in raw if raw[p] and plans[p]["internal_usd"]<=budget),
                               key=lambda p:rank(plans[p]))
                status = ("lost" if baseline not in feasible else "kept" if
                          any(x==raw[baseline][0] for x,y in feasible[baseline]) else "rescheduled")
                choices.append(dict(budget_usd=budget,monthly_hours=cap,late=late or "none",review=rule,
                                    feasible_plans=len(feasible),
                                    calendars=sum(len({a for a,b in opt}) for opt in feasible.values()),
                                    assignments=sum(len(v) for v in feasible.values()),
                                    previous=baseline or "none",previous_calendar=status,**plans[winner],
                                    **calendar(data,winner,months,seats)))
                if rule=="control" and late in ("","BCE"):
                    reference[budget,cap,late] = {p:dict(**plans[p],**calendar(data,p,*min(items)))
                                                  for p,items in feasible.items()}
                if (budget,cap)==(130000,84) and rule!="control":
                    states[late,rule] = feasible
                    if not late:
                        for dates in raw["BCEG"]:
                            candidates = assign(data,"BCEG",dates,rule)
                            witness = candidates[0] if candidates else "----"
                            proof.append(dict(review=rule,**calendar(data,"BCEG",dates,witness),
                                              assignments=len(candidates),**certificate(data,"BCEG",dates,rule)))
    summary,witnesses = robust(data,plans,states)
    return dict(decisions=choices,certificates=proof,commitments=summary,witnesses=witnesses,
                controls=controls(reference))


def main(out):
    verify()
    tables = study(*load())
    out.mkdir(exist_ok=False,parents=True)
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",newline="") as f:
            w = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"results")
