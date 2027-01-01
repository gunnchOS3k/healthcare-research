"""Offline facility-level audit. No inference of clinical counts or national labels."""

import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
from itertools import product
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
HISTORY = HERE.parents[1]/"benchmark"
OLD = HERE.parent/"quality_denominators/results"
LAB = HERE.parents[1]/"labs/HQ-01/comparison.csv"
TARGET = "READM_30_HF"
OTHER = "Hybrid_HWR"
NA = "Not Available"
POLICIES = {(1,0):"Strict",(1,1):"Partial",(100,0):"N100",(300,0):"N300"}
LABELS = {"":"unflagged","1":"small","5":"unavailable","29":"partial"}


def check(test,message):
    if not test:
        raise ValueError(message)


def verify():
    manifest=HERE/"inputs.sha256"
    check(hashlib.sha256(manifest.read_bytes()).hexdigest()==
          (HERE/"frozen.txt").read_text().splitlines()[1].split()[0],"Freeze")
    for line in manifest.read_text().splitlines():
        digest,name=line.split("  ",1)
        check(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,"Changed "+name)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def save(path,rows):
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def panel(source,companion):
    keys={(r["Facility ID"],r["Measure ID"]) for r in source}
    ids={k[0] for k in keys}
    check(len(ids)==114 and len(source)==228 and keys==set(product(ids,[TARGET,OTHER])),
          "Broken source panel")
    check(all(re.fullmatch(r"[0-9A-Z]{6}",k) for k in ids),"Facility key")
    compare={(r["Facility ID"],r["Measure ID"]):r["Compared to National"] for r in companion}
    check(len(companion)==114 and set(compare)==set(product(ids,[TARGET])),"Companion keys")
    parsed=[]
    for r in source:
        i,measure=r["Facility ID"],r["Measure ID"]
        check(r["State"]=="IN" and r["End Date"]=="06/30/2025" and
              r["Start Date"]==("07/01/2023" if measure==TARGET else "07/01/2024"),"Scope or date")
        row=dict(key=i,measure=measure,code=r["Footnote"])
        if measure==TARGET:
            check(row["code"] in LABELS,"Unmapped footnote")
            check(r["Lower Estimate"]==r["Higher Estimate"]==compare[i,measure]==NA,
                  "Agency availability changed")
            row.update(n=None,score=None,token=r["Score"],agency=compare[i,measure],
                       low=r["Lower Estimate"],high=r["Higher Estimate"])
            if row["code"] in ("1","5"):
                check(r["Score"]==r["Denominator"]==NA,"Suppression fields changed")
            else:
                check(r["Denominator"].isdigit() and int(r["Denominator"])>0,"Denominator")
                check(re.fullmatch(r"[0-9]+(?:\.[0-9])?",r["Score"]),"Grid changed")
                score=int(Decimal(r["Score"])*100)  # hundredths of a percentage point
                check(0<=score<=10000,"Score")
                row.update(n=int(r["Denominator"]),score=score)
        parsed.append(row)
    return parsed


def availability(records):
    output=[]
    for code,label in LABELS.items():
        rows=[r for r in records if r["measure"]==TARGET and r["code"]==code]
        visible=[r["n"] for r in rows if r["n"] is not None]
        output.append(dict(code=code or "blank",meaning=label,facilities=len(rows),
          visible_scores=sum(r["score"] is not None for r in rows),
          visible_denominators=len(visible),minimum_visible=min(visible,default=""),
          maximum_visible=max(visible,default=""),visible_below_25=sum(n<25 for n in visible),
          integer_score_tokens=sum(r["token"].isdigit() for r in rows),
          agency_unavailable=sum(r["agency"]==NA for r in rows),
          lower_unavailable=sum(r["low"]==NA for r in rows),
          upper_unavailable=sum(r["high"]==NA for r in rows)))
    return output


def disposition(row,floor,allow):
    if row["measure"] != TARGET:
        return "other_scope"
    if row["code"] in ("1","5") or (row["code"]=="29" and not allow):
        return LABELS[row["code"]]
    return "included" if row["n"]>=floor else "floor"


def middle_twice(scores):
    q=sorted(scores)
    if not q:
        raise ValueError("Empty score set")
    return q[(len(q)-1)//2]+q[len(q)//2]


def display(value):
    return f"{Decimal(value)/200:.3f}"


def same(x,y):
    if str(x)==str(y):
        return True
    if isinstance(x,(int,Decimal)):
        return x==Decimal(y)
    return False


def compare(path,rebuilt,key):
    original=read(path)
    ordered=lambda r:tuple(str(r[k]) for k in key)
    table={ordered(r):r for r in rebuilt}
    check(len(table)==len(rebuilt)==len(original) and set(table)=={ordered(r) for r in original},
          "Key mismatch "+path.name)
    for r in original:
        new=table[ordered(r)]
        check(all(same(new[k],r[k]) for k in r),"Control "+path.name+str(ordered(r)))
    return dict(source=str(path.relative_to(HERE.parents[1])),rows=len(original),differences=0)


def history(records):
    cards,logs,original,initial=[],[],[],[]
    cohorts={}
    for floor,allow in product((1,50,100,150,200,250,300,400),(0,1)):
        chosen={}
        totals=Counter()
        anchor=POLICIES.get((floor,allow))
        flags=0
        for r in records:
            code=disposition(r,floor,allow)
            if code=="included":
                chosen[r["key"]]=r["score"]
                flags+=int(r["code"]=="29")
            totals[code]+=1
            event=dict(facility=r["key"],measure=r["measure"],footnote=r["code"],disposition=code)
            logs.append(dict(floor=floor,allow_partial=allow,**event))
            if anchor:
                initial.append(dict(setting=anchor,**event))
        cohorts[floor,allow]=chosen
        sorted_scores=sorted(chosen.values())
        n=len(sorted_scores)
        base=dict(included=n,small=totals["small"],unavailable=totals["unavailable"],
                  partial=totals["partial"],below_floor=totals["floor"],
                  other_measure=totals["other_scope"],complete_intervals=0,
                  median_pct=Decimal(middle_twice(sorted_scores))/200,
                  minimum_pct=Decimal(sorted_scores[0])/100,maximum_pct=Decimal(sorted_scores[-1])/100)
        if anchor:
            original.append(dict(setting=anchor,**base))
        for omit in (0,1,5,10):
            low=Decimal(middle_twice(sorted_scores[:n-omit]))/200
            high=Decimal(middle_twice(sorted_scores[omit:]))/200
            cards.append(dict(floor=floor,allow_partial=allow,omit=omit,**base,wrong_window=0,
                 target_sites=114,retained=n-omit,retained_pct=round(Decimal(100*(n-omit))/114,2),
                 low_median_pct=low,high_median_pct=high,width_pp=high-low,included_partial=flags))
    controls=[compare(HISTORY/"results/HQ-01.csv",original,["setting"]),
              compare(HISTORY/"results/exclusions.csv",initial,["setting","facility","measure"]),
              compare(LAB,original,["setting"]),compare(OLD/"HQ-01.csv",cards,["floor","allow_partial","omit"]),
              compare(OLD/"exclusions.csv",logs,["floor","allow_partial","facility","measure"])]
    return cohorts,controls


def middle_positions(cohort):
    # Within-score indices are one-based. Duplicate the central index for odd n.
    values=sorted(cohort.values())
    positions={}
    for index in ((len(values)-1)//2,len(values)//2):
        score=values[index]
        positions.setdefault(score,[]).append(index-values.index(score)+1)
    return positions


def bound(reference,candidate,radius):
    """Exact joint extrema of twice the difference, in hundredths of a point."""
    check(reference and candidate and 0<=radius<=5,"Invalid grid or sample")
    check(all(x%10==0 for x in [*reference.values(),*candidate.values()]),"Off grid")
    check(all(reference[i]==candidate[i] for i in reference.keys() & candidate.keys()),"Changed common score")
    ref_pos,alt_pos=middle_positions(reference),middle_positions(candidate)
    diff=middle_twice(candidate.values())-middle_twice(reference.values())
    lower=upper=diff
    blocks=[]
    for score in sorted(ref_pos.keys()|alt_pos.keys()):
        ref={k for k,v in reference.items() if v==score}
        alt={k for k,v in candidate.items() if v==score}
        sizes=(len(ref-alt),len(ref&alt),len(alt-ref))
        choices=[]
        for r,b,a in product(*(range(n+1) for n in sizes)):
            plus_ref=sum(j>len(ref)-r-b for j in ref_pos.get(score,()))
            plus_alt=sum(j>len(alt)-a-b for j in alt_pos.get(score,()))
            shift=(2*plus_alt-len(alt_pos.get(score,())))-(2*plus_ref-len(ref_pos.get(score,())))
            choices.append((radius*shift,(r,b,a)))
        lo,low_counts=min(choices)
        hi,high_counts=max(choices)
        lower+=lo
        upper+=hi
        join=lambda counts:" ".join(map(str,counts)) or "-"
        blocks.append(dict(display_pct=display(2*score),reference_positions=join(ref_pos.get(score,())),
                           candidate_positions=join(alt_pos.get(score,())),group_sizes=join(sizes),
                           low_plus_counts=join(low_counts),high_plus_counts=join(high_counts),
                           low_change_pp=display(lo),high_change_pp=display(hi)))
    check(diff-4*radius<=lower<=diff<=upper<=diff+4*radius,"Independent envelope")
    return lower,upper,blocks


def sensitivity(cohorts):
    ref=cohorts[1,0]
    result,work,certificates=[],[],[]
    for (floor,allow),cohort in cohorts.items():
        header=dict(floor=floor,allow_partial=allow)
        reference=middle_twice(ref.values())
        selected=middle_twice(cohort.values())
        delta=selected-reference
        for radius in (4,5):
            keys=dict(**header,radius_pp=display(2*radius))
            low,high,blocks=bound(ref,cohort,radius)
            certificates.extend(dict(**keys,**b) for b in blocks)
            result.append(dict(**keys,included=len(cohort),shared=len(ref.keys()&cohort.keys()),
                  reference_only=len(ref.keys()-cohort.keys()),candidate_only=len(cohort.keys()-ref.keys()),
                  reference_pct=display(reference),candidate_pct=display(selected),
                  displayed_shift_pp=display(delta),paired_low_pp=display(low),paired_high_pp=display(high),
                  independent_low_pp=display(delta-4*radius),independent_high_pp=display(delta+4*radius),
                  can_fall=int(low<0),can_rise=int(high>0)))
        above=sum(x>2100 for x in cohort.values())
        tied=sum(x==2100 for x in cohort.values())
        low=sum(x-4>2100 for x in cohort.values())
        high=sum(x+4>2100 for x in cohort.values())
        work.append(dict(**header,included=len(cohort),threshold_pct="21.00",display_above=above,
                        display_equal=tied,display_below=len(cohort)-above-tied,
                        possible_min=low,possible_max=high,review_slots=40,
                        min_shortfall=max(0,low-40),max_shortfall=max(0,high-40)))
    return result,work,certificates


def key_loss(records,cohorts):
    all_ids={x["key"] for x in records if x["measure"]==TARGET}
    numeric={k for k in all_ids if k.isdigit()}
    pct=lambda a,b:f"{100*Decimal(a)/b:.2f}"
    output=[]
    for (floor,allow),cohort in cohorts.items():
        subset=[v for k,v in cohort.items() if k in numeric]
        output.append(dict(floor=floor,allow_partial=allow,correct_base=len(all_ids),numeric_only_base=len(numeric),
            eligible=len(cohort),survived=len(subset),lost=len(cohort)-len(subset),
            original_coverage_pct=pct(len(cohort),len(all_ids)),
            remaining_true_base_pct=pct(len(subset),len(all_ids)),remaining_shrunken_base_pct=pct(len(subset),len(numeric)),
            original_median_pct=display(middle_twice(cohort.values())),after_loss_pct=display(middle_twice(subset))))
    return output


def card(availability_rows,loss_rows,paired_rows):
    page=(HERE/"card.in").read_text()
    val={f"count{i}":str(row["facilities"]) for i,row in enumerate(availability_rows)}
    val["total"]=str(sum(r["facilities"] for r in availability_rows))
    loss={(r["floor"],r["allow_partial"]):r for r in loss_rows}
    comparison=next(r for r in paired_rows if (r["floor"],r["allow_partial"],r["radius_pp"])==(1,1,"0.040"))
    def fixed(x):
        return f"{Decimal(x):.2f}".replace("-","−")
    val["rows"]=""
    for k,label in (((1,0),"Strict"),((1,1),"Include code 29"),((300,0),"Strict, floor 300")):
        r=loss[k]
        val["rows"]+=(f'<tr><th scope="row">{label}</th><td>{r["eligible"]}</td>'
                      f'<td>{r["original_coverage_pct"]}%</td><td>{fixed(r["original_median_pct"])}%</td></tr>')
    strict=loss[1,0]
    val.update(survived=str(strict["survived"]),actual=strict["remaining_true_base_pct"],
               reduced=str(strict["numeric_only_base"]),wrong=strict["remaining_shrunken_base_pct"],
               before=fixed(loss[1,1]["original_median_pct"]),after=fixed(loss[1,1]["after_loss_pct"]),
               gap=fixed(comparison["displayed_shift_pp"]),lo=fixed(comparison["paired_low_pp"]),
               hi=fixed(comparison["paired_high_pp"]))
    for label,value in val.items():
        page=page.replace("@"+label+"@",value)
    check(not re.search("@[a-z0-9]+@",page),"Unfilled card marker")
    return page


def build(destination):
    verify()
    records=panel(read(HISTORY/"input.csv"),read(HERE/"agency.csv"))
    cohorts,controls=history(records)
    paired,work,blocks=sensitivity(cohorts)
    status,losses=availability(records),key_loss(records,cohorts)
    destination.mkdir(exist_ok=False)
    (destination/"scorecard.html").write_text(card(status,losses,paired),encoding="utf-8")
    for name,content in (("availability",status),("controls",controls),("paired",paired),
                         ("workload",work),("blocks",blocks),("key_loss",losses)):
        save(destination/(name+".csv"),content)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    build(parser.parse_args().destination)
