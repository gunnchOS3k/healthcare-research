"""Two isolated service and purchasing exercises. No network or external packages."""
from fractions import Fraction as F
from pathlib import Path
import csv
import hashlib
import itertools
import sys

HERE = Path(__file__).resolve().parent
HS = HERE.parents[1]/"growth"
DH = HERE.parents[1]/"transfers"
CAPS = (0,1,2,4,30)
MONTH = tuple(m for m in range(1,13) for _ in range(5 if m%3==0 else 4))
VISITS = ("booked","attended","moved","refilled","day_lost","missed","added_visits","margin_usd")
CONTROLS = ("privacy","support","exit")


def verify():
    for row in (HERE/"inputs.sha256").read_text().splitlines():
        digest,name = row.split("  ",1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Changed source "+name)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def ceil(n,d):
    if d<=0:
        raise ValueError("Positive exposure needed")
    return -(-n//d)


def display(value,places=2):
    ratio = F(value)
    scale = 10**places
    units,remainder = divmod(abs(ratio.numerator)*scale,ratio.denominator)
    units += int(2*remainder>=ratio.denominator)
    return ("-" if ratio<0 and units else "")+f"{units//scale}.{units%scale:0{places}d}"


def queues(records):
    ids = set()
    weeks = [[] for _ in MONTH]
    for r in records:
        i = int(r["week"])-1
        row = tuple(int(r[k]) for k in ("switch","attend","can_refill"))
        if (not r["request"] or r["request"] in ids or not 0<=i<52 or int(r["month"])!=MONTH[i]
                or int(r["position"])!=len(weeks[i])+1 or any(v not in (0,1) for v in row)
                or row[2]>row[0]):
            raise ValueError("Bad request")
        weeks[i].append(row)
        ids.add(r["request"])
    if not all(weeks):
        raise ValueError("Missing week")
    return weeks


def book(requests,switch_cap):
    chosen = []
    moves = 0
    for s,a,b in requests:
        if len(chosen)==30:
            break
        if s and moves>=switch_cap:
            continue
        chosen.append((s,a,b))
        moves += s
    return chosen


def total(records):
    return {field:sum(r[field] for r in records) for field in VISITS}


def reserve(months):
    return -min(0,*itertools.accumulate(months))


def annual(weeks,cap,refill,rate,fee):
    booked = [book(queue,cap) for queue in weeks]
    observations = []
    for w,selected in enumerate(booked,1):
        n = len(selected)
        moved = sum(s for s,a,b in selected)
        attended = sum(a for s,a,b in selected)
        filled = min(refill,sum(b for s,a,b in selected))
        lost = moved-filled
        observations.append(dict(week=w,month=MONTH[w-1],booked=n,attended=attended,moved=moved,
                                 refilled=filled,day_lost=lost,missed=n-attended,
                                 added_visits=attended-lost,margin_usd=(rate-30)*attended-40*lost))
    monthly = []
    for month in range(1,13):
        record = total([r for r in observations if r["month"]==month])
        record["margin_usd"] -= fee
        monthly.append(dict(month=month,**record))
    summary = total(monthly)
    cash = [r["margin_usd"] for r in monthly]
    summary.update(weekly_floor=ceil(12*fee,52*(rate-30)),loss_months=sum(x<0 for x in cash),
                   cash_need_usd=reserve(cash))
    summary["fits_capacity"] = int(summary["weekly_floor"]<=30)
    closures = []
    for row in observations:
        revised = cash.copy()
        lost_revenue = row["attended"]*(rate-30)
        revised[row["month"]-1] -= lost_revenue
        closures.append(dict(week=row["week"],month=row["month"],cancelled_bookings=row["booked"],
                            removed_attendances=row["attended"],net_visits=summary["added_visits"]-row["attended"],
                            margin_usd=sum(revised),cash_need_usd=reserve(revised)))
    worst = min(closures,key=lambda x:(x["margin_usd"],x["week"]))
    coverage_rate = 30+ceil(12*fee+40*summary["day_lost"],summary["attended"]-worst["removed_attendances"])
    summary.update(worst_week=worst["week"],worst_margin_usd=worst["margin_usd"],
                   worst_added_visits=worst["net_visits"],min_receipt_usd=coverage_rate,
                   max_cash_need_usd=max(x["cash_need_usd"] for x in closures),
                   eligible=int(worst["margin_usd"]>=0 and summary["day_lost"]<=52))
    return summary,monthly,closures


def clinic(weeks):
    results,ledger,closures,selections = [],[],[],[]
    for rate,fee,refill in itertools.product((65,80),(4200,5000),CAPS):
        keys = dict(receipt_usd=rate,fixed_usd=fee,refill_cap=refill)
        plans = []
        for cap in CAPS:
            label = dict(**keys,switch_cap=cap)
            result,months,stress = annual(weeks,cap,refill,rate,fee)
            plans.append(dict(**label,**result))
            ledger.extend(dict(**label,**r) for r in months)
            closures.extend(dict(**label,**r) for r in stress)
        ok = [r for r in plans if r["eligible"]]
        winner = min(ok,key=lambda r:(-r["worst_added_visits"],r["day_lost"],-r["worst_margin_usd"],
                                      r["switch_cap"]),default={})
        selections.append(dict(**keys,feasible=len(ok),choice=winner.get("switch_cap","hold"),
                               worst_added_visits=winner.get("worst_added_visits",""),
                               worst_margin_usd=winner.get("worst_margin_usd","")))
        for row in plans:
            row["selected"] = int(row is winner)
            results.append(row)
    return {"HS-02":results,"clinic_months":ledger,"clinic_closures":closures,"clinic_choices":selections}


def bids_from(offers,evidence):
    bids = {}
    for row in offers:
        k = row["bid"]
        values = {name:int(v) for name,v in row.items() if name!="bid"}
        if (k in bids or not k or min(values.values())<0 or values["attempts"]!=20 or
                values["scripted_successes"]>20):
            raise ValueError("Bad offer")
        bids[k] = values
    proof = {(r["bid"],r["control"]):r for r in evidence}
    docs = [r["artifact"].strip() for r in evidence if r["artifact"].strip()]
    if (len(proof)!=len(evidence) or set(proof)!=set(itertools.product(bids,CONTROLS))
            or len(set(docs))!=len(docs) or any(int(r["age_days"])<0 for r in evidence)):
        raise ValueError("Incomplete or ambiguous evidence")
    return bids,proof


def gates(proof,bid,age):
    failed = []
    for field in CONTROLS:
        r = proof[bid,field]
        if (not r["artifact"].strip() or r["promise"]!="yes" or r["review"]!="verified"
                or int(r["age_days"])>age):
            failed.append(field)
    return " ".join(failed)


def cost(bid,term,maintenance,years,annual_volume=0,fallback=0):
    if years<=0 or term<=0 or years%term or annual_volume%20 or min(annual_volume,fallback,maintenance)<0:
        raise ValueError("Invalid contract or unsupported volume")
    factors = [F(20,21)**t for t in range(years+1)]
    annuity = sum(factors[1:])
    setup = bid["start_usd"]*sum(factors[:-1:term])
    exits = bid["exit_usd"]*sum(factors[term::term])
    operating = (bid["annual_usd"]+bid["maintenance_usd"]*maintenance)*annuity
    failed = annual_volume*(20-bid["scripted_successes"])//20
    extra = failed*fallback*annuity
    base = setup+exits+operating
    return dict(setup=setup,exits=exits,annual=operating,failures=failed,extra=extra,
                base=base,pv=base+extra,annuity=annuity)


def vendor(bids,proof):
    scenarios,ledger = [],[]
    for age,term,mult,volume,cap,unit in itertools.product((30,60,90),(2,5),(F(1),F(3,2)),
                                                          (100,400,1000),(40,300),(0,25,100)):
        label = dict(age_days=age,term_years=term,maintenance=str(float(mult)),
                     annual_tasks=volume,fallback_cap=cap,fallback_usd=unit)
        terms = {k:cost(b,term,mult,10,volume,unit) for k,b in bids.items()}
        docs = {k:gates(proof,k,age) for k in bids}
        ok = []
        for k,breakdown in terms.items():
            over = max(0,breakdown["failures"]-cap)
            if not docs[k] and not over:
                ok.append(k)
            prices = {name+"_pv_usd":display(breakdown[name]) for name in ("setup","annual","exits","extra")}
            ledger.append(dict(**label,bid=k,failed_controls=docs[k],failures_year=breakdown["failures"],
                               annual_shortfall=over,eligible=int(not docs[k] and not over),**prices,
                               total_pv_usd=display(breakdown["pv"])))
        order = lambda k:(terms[k]["pv"],k)
        selected = min(ok,key=order,default="hold")
        raw = min(terms,key=order)
        threshold = ""
        if "A" in ok and "B" in ok:
            a,b = terms["A"],terms["B"]
            threshold = display((b["base"]-a["base"])/((a["failures"]-b["failures"])*a["annuity"]),4)
        scenarios.append(dict(**label,documented=sum(not v for v in docs.values()),qualified=len(ok),
                             choice=selected,selected_pv_usd=display(terms[selected]["pv"]) if ok else "",
                             failures_year=terms[selected]["failures"] if ok else "",
                             ungated=raw,ungated_fails=int(raw not in ok),ab_tie_usd=threshold))
    return {"DH-02":scenarios,"vendor_ledger":ledger}


def controls(weeks,bids,proof):
    old_months = read(HS/"results/months.csv")
    old_annual = read(HS/"results/HS-02.csv")
    for old in old_annual:
        rule,backfill,rate,fee = old["setting"].split("-")
        result,months,_ = annual(weeks,30 if rule=="open" else 0,30*int(backfill),int(rate),int(fee))
        if any(str(result[k])!=v for k,v in old.items() if k!="setting"):
            raise ValueError("Annual pilot mismatch")
        for record in (r for r in old_months if r["setting"]==old["setting"]):
            if any(str(months[int(record["month"])-1][k])!=v for k,v in record.items() if k!="setting"):
                raise ValueError("Monthly pilot mismatch")
    old_vendor = read(DH/"results/DH-02.csv")
    audit = read(DH/"results/bid-audit.csv")
    by_key = {(row["setting"],row["bid"]):row for row in audit}
    for old in old_vendor:
        age,years,_,factor,_,weight = old["setting"].split()
        y,w = int(years[:-1]),int(weight[:-1])
        raw,ok = {},{}
        for k,b in bids.items():
            value = cost(b,y,F(factor[:-1]),y)["pv"]
            price = max(F(0),100-value/F(1200))
            ease = b["scripted_successes"]*5
            points = (price*w+ease*(100-w))/100
            failure = gates(proof,k,int(age[:-1]))
            raw[k] = (-points,value,k)
            if not failure:
                ok[k] = raw[k]
            prior = by_key[old["setting"],k]
            values = (failure,display(value),display(price,4),str(ease),display(points,4))
            if values!=tuple(prior[h] for h in ("failed_controls","cost_usd","price_points","ease_pct","points")):
                raise ValueError("Bid trace mismatch")
        negative,amount,choice = min(ok.values(),default=(1,0,"hold"))
        any_choice = min(raw.values())[2]
        answers = (str(len(ok)),choice,display(-negative,4),display(amount),any_choice,str(int(any_choice not in ok)))
        if tuple(old[k] for k in ("qualified","choice","points","selected_cost_usd","ungated","ungated_fails"))!=answers:
            raise ValueError("Offer pilot mismatch")
    return [dict(table=label,records=len(rows),differences=0) for label,rows in
            (("HS-02",old_annual),("monthly",old_months),("DH-02",old_vendor),("bid-audit",audit))]


def source():
    weeks = queues(read(HS/"HS-02/inputs/appointments.csv"))
    bids,proof = bids_from(read(DH/"DH-02/inputs/bids.csv"),read(DH/"DH-02/inputs/evidence.csv"))
    return weeks,bids,proof


def main(out):
    verify()
    weeks,bids,proof = source()
    tables = {"controls":controls(weeks,bids,proof),**clinic(weeks),**vendor(bids,proof)}
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",newline="") as f:
            w = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"results")
