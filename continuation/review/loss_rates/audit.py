"""E02 published aggregates and existing fictional checks, offline and read-only."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import argparse
import csv
import io
import hashlib

HERE=Path(__file__).resolve().parent
EARLIER=HERE/"../reading_e02/results"


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def bounds(r,mode="nearest"):
    """Half-open interval in fractions, not percentage points."""
    check(0<r<10000,"rate")
    if mode=="nearest":
        return Q(2*r-1,20000),Q(2*r+1,20000)
    check(mode=="truncate","mode")
    return Q(r,10000),Q(r+1,10000)


def counts(r,n,mode):
    check(n>=1,"denominator")
    lo,hi=bounds(r,mode)
    return -((-lo.numerator*n)//lo.denominator), (hi.numerator*n-1)//hi.denominator


def first(required,mode):
    for n in range(1,10001):
        outcomes=[counts(r,n,mode) for r in required]
        if all(a<=b for a,b in outcomes):
            return n,[a for a,b in outcomes]
    raise ValueError("10,000 must work")


def show(value):
    return f"{float(value):.8f}"


def reconcile():
    values={s:{} for s in ["5A","5B"]}
    for row in read(HERE/"figures.csv"):
        values[row["section"]][row["method"]]=int(row["hundredths_of_percent"])
    a,b=values["5A"],values["5B"]
    check(a["constant_TPC"]==b["constant_TPC"],"constant comparison")
    contrasts=[]
    for s,r in values.items():
        low,high=bounds(r["ETPC"])
        for name,value in r.items():
            if name=="ETPC":
                continue
            left,right=bounds(value)
            contrasts.append(dict(section=s,against=name,printed_difference_pp=show(Q(r["ETPC"]-value,100)),
                difference_above_pp=show(100*(low-right)),difference_below_pp=show(100*(high-left))))
    changes=[]
    for mode in ("nearest","truncate"):
        for method in ("ETPC","constant_TPC"):
            al,ah=bounds(a[method],mode)
            bl,bh=bounds(b[method],mode)
            # Assume the larger figure is loss per received, the smaller loss per sent.
            new_lo,new_hi=bl/(1-bl),bh/(1-bh)
            changes.append(dict(mode=mode,method=method,overlap=int(max(al,bl)<min(ah,bh)),
                     denominator_B_over_A_above=show(al/bh),denominator_B_over_A_below=show(ah/bl),
                     converted_B_per_received_low_pct=show(100*new_lo),
                     converted_B_per_received_high_pct=show(100*new_hi),
                     converted_overlaps_A=int(max(al,new_lo)<min(ah,new_hi))))
    witnesses=[]
    for mode in ("nearest","truncate"):
        for case,required in [("5A",a),("5B",b),("both_distinct_loss_counts",
                        {"ETPC_5A":a["ETPC"],"ETPC_5B":b["ETPC"],"constant_TPC":a["constant_TPC"],
                         "Gao":b["Gao"],"Xiao":b["Xiao"]})]:
            n,nums=first(list(required.values()),mode)
            for (method,r),k in zip(required.items(),nums):
                witnesses.append(dict(mode=mode,case=case,method=method,printed_pct=show(Q(r,100)),
                    first_feasible_denominator=n,one_numerator=k,unrounded_pct_8dp=show(Q(100*k,n))))
    batch=[]
    for size in range(1,15001):
        if 15000%size:
            continue
        n=15000//size
        row=dict(instants_per_batch=size,hypothetical_sent=n)
        for label,rates in values.items():
            ok=True
            for name,r in rates.items():
                least,most=counts(r,n,"nearest")
                row[label+"_"+name]=str(least)+".."+str(most) if least<=most else "none"
                ok=ok and least<=most
            row[label+"_possible"]=int(ok)
        batch.append(row)
    return dict(contrasts=contrasts,definitions=changes,witnesses=witnesses,batches=batch)


def selected(name):
    return [r for r in read(EARLIER/(name+".csv"))
            if (r["shape"],r["grace"],r["hidden_notices"],r["failed_slot"])
            ==("Burst","12","4","last")]


def retry():
    # Recover the two case sets from their saved actions, ignoring computed rates.
    details=selected("examples")
    paired,=selected("pairs")
    denominators=[]
    traces={}
    for rule in ("oldest","certified"):
        target,=[r for r in selected("metrics") if r["rule"]==rule]
        cases={}
        tally=Counter()
        for row in details:
            if row["rule"]!=rule:
                continue
            loss,notice=int(row["loss_start"]),int(row["notice_start"])
            check((loss,notice) not in cases,"duplicate")
            absent={(loss+i)%12 for i in range(4)}
            blocked={(notice+i)%12 for i in range(4)}
            check(absent==set(map(int,row["loss"].split("|"))),"mask")
            initial=3-len({i//4 for i in absent})
            a,b=int(row["tick12"]),int(row["tick13"])
            if a!=-1:
                check(a in absent-blocked,"early action")
                absent.remove(a)
            if b!=-1:
                check(b in absent,"last action")
            incomplete=len({i//4 for i in absent})
            gained=3-incomplete-initial
            check(gained==int(row["rescues"]),"recovered report count")
            tally.update(dict(frames=1,initial_total=initial,rescues=gained,
                  attempts=int(a!=-1)+int(b!=-1),failed_attempts=int(b!=-1),
                  remaining=len(absent),incomplete=incomplete))
            cases[loss,notice]=gained
        check(set(cases)=={(a,b) for a in range(12) for b in range(12)},"frame set")
        traces[rule]=cases
        for metric in ("frames","initial_total","rescues","attempts","failed_attempts"):
            check(int(target[metric])==tally[metric],metric)
        n=tally["frames"]
        attempted=tally["attempts"]
        failed=tally["failed_attempts"]
        for unit,lost,base in [
             ("initial_positions",4*n,12*n),
             ("retry_attempts",failed,attempted),
             ("all_attempts",4*n+failed,12*n+attempted),
             ("positions_after_retry",tally["remaining"],12*n),
             ("incomplete_reports",tally["incomplete"],3*n)]:
            denominators.append(dict(rule=rule,unit=unit,missing_or_failed=lost,denominator=base,
                                     percentage=show(Q(100*lost,base))))
    diffs=[traces["certified"][k]-v for k,v in traces["oldest"].items()]
    for key,value in (("wins",sum(d>0 for d in diffs)),("ties",diffs.count(0)),
                      ("losses",sum(d<0 for d in diffs)),("delta_certified",sum(diffs))):
        check(value==int(paired[key]),"paired "+key)
    return denominators


def build():
    for row in (HERE/"inputs.sha256").read_text().splitlines():
        sig,name=row.split("  ")
        check(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==sig,"drift "+name)
    return dict(reconcile(),fictional=retry())


def run(dest=None):
    tables=build()
    if dest is not None:
        Path(dest).mkdir(exist_ok=False)
    for name,rows in tables.items():
        buf=io.StringIO(newline="")
        writer=csv.DictWriter(buf,list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        raw=buf.getvalue().encode()
        if dest is None:
            check(raw==(HERE/"results"/(name+".csv")).read_bytes(),name)
        else:
            (Path(dest)/(name+".csv")).write_bytes(raw)
    return {k:len(v) for k,v in tables.items()}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--new")
    print(run(parser.parse_args().new))
