"""AI-02. Exact comparison conditional on one frozen, fictional evaluation panel."""
from collections import defaultdict, Counter
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
from typing import NamedTuple
import argparse
import csv
import hashlib
import io

HERE = Path(__file__).resolve().parent
FORECAST = HERE / "../../forecast"
AUDIT = HERE / "../arrival_audit/results"
DATES = {"early": (151,230), "late": (231,300)}
MODES = ("mature","drop","zero","oracle","future")


def check(test, label):
    if not test:
        raise ValueError(label)


def data(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def load():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        sig, name = line.split("  ")
        check(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == sig, name)
    raw = data(FORECAST / "AI-02/inputs/events.csv")
    panel = {}
    for r in raw:
        d,i,b,opening,flag,y = map(int,r.values())
        check((d,i) not in panel and opening==d+31 and {b,flag,y}<={0,1}, "record")
        panel[d,i] = (b,flag,y)
    check(set(panel) == set(product(range(1,301),range(1,11))), "incomplete panel")
    return panel


def train(panel, day, delay, method, original=False):
    # Full specification of original controls, including purposely invalid modes.
    release = day-delay
    hi = release if method in ("mature","future") else day-1
    lo = hi+1-(120 if original else 90)
    used_hi = release if method=="drop" else hi
    counts = defaultdict(Counter)
    for t in range(lo,used_hi+1):
        for i in range(1,11):
            b,f,y = panel[t,i]
            outcome = 0 if method=="zero" and t>release else y
            counts[b, f if method=="future" else -1][outcome] += 1
    weights = {k: F(1+v[1],2+sum(v.values())) for k,v in counts.items()}
    pending = (hi-release)*10
    clock = [day,lo,hi,release,(release-lo+1)*10,pending,(used_hi-lo+1)*10,
             pending if method=="zero" else 0, pending if method=="oracle" else 0]
    fitted = [[day,*k,sum(v.values()),v[1],weights[k]] for k,v in counts.items()]
    return weights,clock,fitted


def score(panel, probabilities, bins):
    bybin = defaultdict(Counter)
    loss = signed = F()
    for (p,y), n in Counter((p,panel[k][2]) for k,p in probabilities.items()).items():
        loss += n*(p-y)**2
        signed += n*(p-y)
        cell = bybin[int(p*bins)]
        cell["n"] += n
        cell["p"] += p*n
        cell["y"] += y*n
    c = [[j,r["n"],r["p"]/r["n"],F(r["y"],r["n"])] for j,r in bybin.items()]
    n = len(probabilities)
    return [n,loss/n,signed/n,sum(size*abs(p-y) for _,size,p,y in c)/n], c


def reconcile(panel):
    original, o_bins, current, bins, fits, weights = [],[],[],[],[],[]
    allowed = {}
    for label, mode in [("timely","mature"),("future","future")]:
        estimates,_,_ = train(panel,151,31,mode,True)
        for epoch, (start,end) in DATES.items():
            pred = {k:estimates[b,f if mode=="future" else -1] for k,(b,f,y) in panel.items()
                    if start <= k[0] <= end}
            for count in (5,10):
                metrics, points = score(panel,pred,count)
                key = f"{label}-{epoch}-{count}"
                original.append([key,metrics[0],int(mode=="mature"),*metrics[1:]])
                o_bins.extend([key]+row for row in points)
    for step,delay,mode in product((7,28),(31,45),MODES):
        prefix = [step,delay,mode]
        all_probs, clocks = {}, {}
        for anchor in range(151,301,step):
            rates, clock, groups = train(panel,anchor,delay,mode)
            fits.append(prefix+clock)
            clocks[anchor] = clock[-4:]
            weights.extend(prefix+g for g in groups)
            for t in range(anchor,min(301,anchor+step)):
                for i in range(1,11):
                    b,f,_ = panel[t,i]
                    all_probs[t,i] = rates[b,f if mode=="future" else -1]
        for epoch,(start,end) in DATES.items():
            pred = {k:v for k,v in all_probs.items() if start<=k[0]<=end}
            good = mode in ("drop","mature")
            if good and delay==45:
                allowed[epoch,step,mode] = pred
            metrics, points = score(panel,pred,10)
            windows = [c for d,c in clocks.items() if d<=end and d+step>start]
            totals = list(map(sum,zip(*windows)))
            current.append([epoch,*prefix,int(good),*metrics,len(windows),*totals,
                            len(pred) if mode=="future" else 0])
            bins.extend([epoch,*prefix]+row for row in points)
    controls=[]
    def normalized(row):
        return tuple(str(round(float(x),8)) if isinstance(x,F) or
                     isinstance(x,str) and "." in x else str(x) for x in row)
    for path,rows in [(FORECAST/"results/AI-02.csv",original),
                      (FORECAST/"results/calibration.csv",o_bins),
                      (AUDIT/"AI-02.csv",current),(AUDIT/"calibration.csv",bins),
                      (AUDIT/"fits.csv",fits),(AUDIT/"weights.csv",weights)]:
        actual = Counter(normalized(v.values()) for v in data(path))
        rebuilt = Counter(normalized(v) for v in rows)
        check(actual==rebuilt, "control mismatch "+str(path))
        controls.append(dict(file=path.resolve().relative_to(HERE.parents[1]).as_posix(),
                             rows=len(rows),mismatches=0))
    return allowed, controls


class Item(NamedTuple):
    key: tuple
    band: int
    slope: int


def partition(items, totals):
    """One pool, or two pools with separate known event counts."""
    check(len(totals) in (1,2), "totals")
    result = []
    for j,k in enumerate(totals):
        block = [r for r in items if len(totals)==1 or r.band==j]
        check((k is None and len(totals)==1) or
              (type(k) is int and 0<=k<=len(block)), "invalid pending count")
        result.append((block,k))
    check(sum(len(z) for z,_ in result)==len(items), "bands")
    return result


def width(rows,k):
    """Largest attainable residual width over all reviewed outcomes."""
    if k is None:
        return sum(abs(r.slope) for r in rows)
    h = min(len(rows)//2, k[0], k[1])
    v = sorted(r.slope for r in rows)
    return sum(v[len(v)-h:])-sum(v[:h])


def optimal(rows,k,m):
    """Keep m rows unlinked. Return width and rows chosen for review."""
    n = len(rows)
    check(0 <= m <= n, "retained count")
    if k is None:
        selected = sorted(rows,key=lambda r:(-abs(r.slope),r.key))[:n-m]
        return sum(abs(r.slope) for r in rows)-sum(abs(r.slope) for r in selected), selected
    ordered = sorted(rows,key=lambda r:(r.slope,r.key))
    h = min(m//2,k,n-k)
    prefix=[0]
    for r in ordered:
        prefix.append(prefix[-1]+r.slope)
    value,start = min((prefix[j+m]-prefix[j+m-h]-(prefix[j+h]-prefix[j]),j)
                      for j in range(n-m+1))
    return value, ordered[:start]+ordered[start+m:]


def plan(items, totals, budget, method):
    """Only IDs, bands, paired score slopes and permitted totals enter a batch choice."""
    check(0<=budget<=len(items) and len({r.key for r in items})==len(items), "budget or keys")
    blocks = partition(items,totals)
    if method=="minimax":
        choices=[]
        left=blocks[0][0]
        for a in range(max(0,budget-len(items)+len(left)),min(budget,len(left))+1):
            value,review = optimal(*blocks[0],len(left)-a)
            if len(blocks)>1:
                extra,more = optimal(*blocks[1],len(blocks[1][0])-budget+a)
                value += extra
                review += more
            choices.append((value,a,review))
        _,_,selected = min(choices, key=lambda x:x[:2])
    elif method=="disagreement":
        selected = sorted(items,key=lambda r:(-abs(r.slope),r.key))[:budget]
    elif method=="oldest" or (method=="none" and budget==0):
        selected = sorted(items,key=lambda r:r.key)[:budget]
    else:
        raise ValueError("method")
    chosen = frozenset(r.key for r in selected)
    check(len(chosen)==budget,"exact budget")
    worst=0
    for block,k in blocks:
        remaining=[r for r in block if r.key not in chosen]
        worst += width(remaining,None if k is None else (k,len(block)-k))
    return chosen,worst


def bounds(items,totals,reveals):
    """Sharp paired loss and band-event extrema for compatible completions."""
    check(set(reveals)<=set(r.key for r in items) and set(reveals.values()) <= {0,1},"review inputs")
    lower=upper=0
    band_lo=[0,0]
    band_hi=[0,0]
    for block,k in partition(items,totals):
        fixed=[r for r in block if r.key in reveals]
        remaining=[r for r in block if r.key not in reveals]
        weights=sorted(r.slope for r in remaining)
        term=sum(r.slope*reveals[r.key] for r in fixed)
        lower+=term
        upper+=term
        if k is None:
            lower+=sum(min(x,0) for x in weights)
            upper+=sum(max(x,0) for x in weights)
        else:
            h=k-sum(reveals[r.key] for r in fixed)
            check(0<=h<=len(weights),"review incompatible with count")
            lower+=sum(weights[:h])
            upper+=sum(weights[len(weights)-h:])
        for band in (0,1):
            known=sum(reveals[r.key] for r in fixed if r.band==band)
            n=sum(r.band==band for r in remaining)
            band_lo[band]+=known+(0 if k is None else max(0,h-(len(remaining)-n)))
            band_hi[band]+=known+(n if k is None else min(h,n))
    return lower,upper,band_lo,band_hi


def zero_cost(blocks):
    # With a known interior event count a tied-slope block can remain unresolved.
    cost=0
    for rows,k in blocks:
        if k is None:
            cost+=sum(r.slope!=0 for r in rows)
        elif 0<k<len(rows):
            cost+=len(rows)-max(Counter(r.slope for r in rows).values())
    return cost


def authority(panel,pending,information):
    if information=="none":
        return (None,)
    if information=="total":
        return (sum(panel[r.key][2] for r in pending),)
    if information=="band":
        return tuple(sum(panel[r.key][2] for r in pending if r.band==b) for b in (0,1))
    raise ValueError(information)


def verdict(lo,hi):
    if lo>0: return "mature"
    if hi<0: return "drop"
    if lo==hi==0: return "tie"
    return "open"


def fixed(v,scale):
    return f"{v/scale:.10f}"


def scenario(panel,allowed,epoch,step,offset):
    p = allowed[epoch,step,"mature"]
    q = allowed[epoch,step,"drop"]
    start,end = DATES[epoch]
    check(p.keys()==q.keys() and len(p)==10*(end-start+1), "paired records")
    D=lcm(*(v.denominator for v in list(p.values())+list(q.values())))
    denom=D*D*len(p)
    base=known=known_base=0
    n=[0,0]
    forecast=[0,0]
    observed=[0,0]
    pending=[]
    intercept={}
    for key in sorted(p):
        b=panel[key][0]
        pp,qq=int(p[key]*D),int(q[key]*D)
        c=qq**2-pp**2
        w=2*D*(pp-qq)
        base+=c
        n[b]+=1
        forecast[b]+=pp
        if key[0]+45<=end+offset:
            observed[b]+=panel[key][2]
            known+=w*panel[key][2]
            known_base+=c
        else:
            pending.append(Item(key,b,w))
            intercept[key]=c
    check(len(pending)==10*(45-offset), "release clock")
    keys=dict(epoch=epoch,refit_days=step,days_after_end=offset)
    results,work,minimum=[],[],[]
    for name in (("none","total","band") if pending else ("none",)):
        totals=authority(panel,pending,name)
        info=dict(**keys,information=name)
        cap=zero_cost(partition(pending,totals))
        minimum.append(dict(**info, pending=len(pending), checks_to_ensure_zero_width=cap))
        for budget in ((0,10,30,60) if pending else (0,)):
            for method in (("oldest","disagreement","minimax") if budget else ("none",)):
                config=dict(**info,checks=budget,method=method)
                chosen,worst=plan(pending,totals,budget,method)
                labels={key:panel[key][2] for key in chosen}
                low,high,a,b=bounds(pending,totals,labels)
                low+=base+known
                high+=base+known
                apparent=known_base+known+sum(intercept[r.key]+r.slope*labels[r.key]
                                              for r in pending if r.key in labels)
                complete=known+base+sum(r.slope*panel[r.key][2] for r in pending)
                check(low <= complete <= high and high-low <= worst,"bound or width failure")
                scale_seen=(len(p)-len(pending)+budget)*D*D
                out=dict(**config,lower=fixed(low,denom),upper=fixed(high,denom),
                         decision=verdict(low,high),width=fixed(high-low,denom),
                         worst_width=fixed(worst,denom),pending_start=len(pending),
                         band0_checks=sum(panel[k][0]==0 for k in chosen),
                         band1_checks=sum(panel[k][0]==1 for k in chosen),
                         linked_only=fixed(apparent,scale_seen),
                         linked_choice=verdict(apparent,apparent),final=fixed(complete,denom),
                         final_choice=verdict(complete,complete),records=len(p),
                         released_counts="|".join(str(t) for t in totals if t is not None))
                for j in (0,1):
                    out[f"band{j}_mature_gap_lo_pp"]=fixed(100*(forecast[j]-D*(observed[j]+b[j])),D*n[j])
                    out[f"band{j}_mature_gap_hi_pp"]=fixed(100*(forecast[j]-D*(observed[j]+a[j])),D*n[j])
                results.append(out)
                by_day=Counter((day,panel[day,i][0]) for day,i in chosen)
                for (day,band),count in sorted(by_day.items()):
                    work.append(dict(**config,day=day,band=band,linked=count,
                                     positives=sum(labels[k] for k in labels if k[0]==day and panel[k][0]==band)))
    return results,work,minimum


def build():
    panel=load()
    allowed,control=reconcile(panel)
    results,work,minimum=[],[],[]
    for epoch,step,offset in product(DATES,(7,28),(31,38,45)):
        for table,extra in zip((results,work,minimum), scenario(panel,allowed,epoch,step,offset)):
            table.extend(extra)
    return {"controls":control,"comparison":results,"checks":work,"precision":minimum}


def encode(rows):
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def run(out=None):
    tables=build()
    if out is not None:
        Path(out).mkdir(exist_ok=False)
    for name,rows in tables.items():
        blob=encode(rows)
        if out is None:
            check((HERE/"results"/(name+".csv")).read_bytes()==blob, name)
        else:
            (Path(out)/(name+".csv")).write_bytes(blob)
    return {k:len(v) for k,v in tables.items()}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--new")
    print(run(parser.parse_args().new))
