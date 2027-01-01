"""Private OR-01 teaching experiment. Independent stdlib-only reconstruction."""
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from math import sqrt
from pathlib import Path
from random import Random
import sys
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE / "../../../projects/OR-01"
BUFFERS = tuple(range(0, 26, 5))
PENALTIES = (15, 60, 120)
SAMPLES = ("original", "new")
PAIRS = ("linked", "rotated")
BEDS = (1, 2, 3)
CLOCKS = ("delay", "displacement")
QUARTERS = (0, 1, 4)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def verify():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Input mismatch " + name)


def write(folder, name, rows):
    with (folder / (name + ".csv")).open("x", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def require(flag, message):
    if not flag:
        raise ValueError(message)


def generate(seed, n):
    r = Random(seed)
    days = []
    for _ in range(n):
        day = []
        for _ in range(4 + int(r.random() * 3)):
            p = 45 + int(r.random() * 61)
            day.append((p, p + 10 + int(r.random() * 71)))
        days.append(tuple(day))
    return days


def streams():
    days = generate(271828, 200)
    expected = [(i, j, p, q) for i, day in enumerate(days, 1) for j, (p, q) in enumerate(day, 1)]
    loaded = [tuple(map(int, r.values())) for r in read(ORIGINAL / "cases.csv")]
    require(loaded == expected, "historical sequence")
    new = generate(125173771, 200)
    other = generate(9300000, 400)
    require(len(set(days + other + new)) == 800, "duplicate list")
    return {"original": days, "new": new}, other


def simulate(day, beds, buffer, clean=10, policy="full"):
    """Bed occupancy is half-open. A candidate is not necessarily a start."""
    if beds not in BEDS or buffer not in BUFFERS or clean not in (10, 20):
        raise ValueError("unsupported setting")
    if policy not in ("full", "once", "once_reserved", "reserved"):
        raise ValueError("unknown access")
    releases = [0] * beds
    used = False
    ready = 0
    events = []
    for k, (length, recovery) in enumerate(day):
        require(length > 0 and recovery > 0, "durations")
        plan = (80 + buffer) * k
        proposed = max(plan, ready)
        status = "done"
        if proposed > 410:
            status = "cutoff"
        elif proposed > plan + 45:
            status = "late"
        e = dict(position=k+1, planned=plan, ready_before=ready, candidate=proposed, procedure=length,
                 recovery=recovery, status=status, finish="", bed="", transfer="", release="",
                 blocked="", delay="")
        if status == "done":
            finish = proposed + length
            options = []
            for j, release in enumerate(releases):
                if j and used and policy.startswith("once"):
                    continue
                enter = max(finish, release)
                if j and policy.endswith("reserved") and enter < 360 and enter + recovery > 240:
                    enter = 360
                options.append((enter, j if policy.startswith("once") else release, j))
            transfer, _, bed = min(options)
            releases[bed] = transfer + recovery
            used |= bed == 1
            ready = transfer + clean
            e.update(finish=finish, bed=bed+1, transfer=transfer, release=releases[bed],
                     blocked=transfer-finish, delay=proposed-plan)
        e["ready_after"] = ready
        events.append(e)
    done = [e for e in events if e["status"] == "done"]
    counts = Counter(e["status"] for e in events)
    late = sum(e["delay"] for e in done)
    shift = buffer * sum(e["position"] - 1 for e in done)
    fixed = sum(e["candidate"] - 80 * (e["position"]-1) for e in done)
    require(late + shift == fixed, "timing identity")
    return dict(scheduled=len(day), completed=len(done), late=counts["late"], cutoff=counts["cutoff"],
                cancelled=len(day)-len(done), overtime=max(ready-480, 0),
                blocked=sum(e["blocked"] for e in done), delay=late, moved=shift,
                displacement=fixed), events


def sums(rows):
    return {k: sum(a[k] for a in rows) for k in rows[0]}


def indexed(path, fields):
    data = {}
    for r in read(path):
        k = tuple(r.pop(f) for f in fields.split())
        require(k not in data, "duplicate reference")
        data[k] = r
    return data


def check(table, key, row):
    ref = table.pop(tuple(map(str, key)))
    for k, x in ref.items():
        y = row[k]
        ok = abs(float(x)-y) < .000000501 if isinstance(y, float) else str(y) == x
        require(ok, (key, k, x, y))


def interval(rows, base):
    sizes = [x["scheduled"] for x in rows]
    n = len(rows)
    changes = [x["overtime"] - y["overtime"] + 60 * (x["cancelled"] - y["cancelled"])
               for x, y in zip(rows, base)]
    delta = sum(changes) / sum(sizes)
    se = sqrt(sum((x - delta*w)**2 for x, w in zip(changes, sizes)) * n / (n-1)) / sum(sizes)
    return delta, delta-1.96*se, delta+1.96*se


def efficient(row, candidates, fields):
    return int(not any(all(x[k] <= row[k] for k in fields) and any(x[k] < row[k] for k in fields)
                       for x in candidates))


def check_extensions(other):
    """Keep failed attempts separate from unresolved original bookings."""
    old = indexed(HERE / "../../extensions/ops/results/OR-01.csv", "setting")
    restricted = indexed(HERE / "../overflow/results/totals.csv", "clean_min buffer access")
    controls = []
    for clean, access, carry in product((10,20), ("one","two","once","once_reserved","reserved"), (0,1)):
        ordinary = access in ("one","two")
        if not carry and not (ordinary and clean == 10):
            continue
        beds = 1 if access == "one" else 2
        style = "full" if ordinary else access
        for buf in BUFFERS:
            pairs = []
            for first, second in zip(other[::2], other[1::2]):
                x, trace = simulate(first, beds, buf, clean, style)
                retry = tuple(c for c,e in zip(first,trace) if e["status"] != "done") if carry else ()
                y, _ = simulate(retry + second, beds, buf, clean, style)
                n = len(first) + len(second)
                pairs.append(dict(scheduled=n, unresolved=n-x["completed"]-y["completed"],
                                  cancelled=x["cancelled"]+y["cancelled"], overtime=x["overtime"]+y["overtime"],
                                  blocked=x["blocked"]+y["blocked"], delay=x["delay"]+y["delay"]))
            if not buf:
                base = pairs
            t = sums(pairs)
            score = (t["overtime"]+60*t["cancelled"]) / t["scheduled"]
            shared = dict(original_cases=t["scheduled"], unresolved=t["unresolved"],
                          deferrals=t["cancelled"], score_min=score)
            if clean == 10 and ordinary:
                delta, lo, hi = interval(pairs, base)
                check(old, (f"{beds}-{carry}-{buf}",), dict(shared, overtime_min=t["overtime"],
                                                            diff_min=delta,lower=lo,upper=hi))
            if carry:
                ref = restricted.pop((str(clean),str(buf),access))
                for k, y in dict(shared, overtime=t["overtime"], blocked=t["blocked"], delay=t["delay"]).items():
                    require(abs(y-float(ref[k])) < .000000501, (access, buf, k))
            controls.append(dict(clean=clean, access=access, carry=carry, buffer=buf, **shared,
                                 overtime=t["overtime"], blocked=t["blocked"], delay=t["delay"]))
    require(not old and not restricted, "uncounted extension")
    return controls


def panel(stream):
    path = ORIGINAL / "results"
    head = "pairing beds buffer"
    historical = indexed(path/"daily.csv", head+" day")
    first = indexed(path/"trace.csv", head+" day position")
    policies = indexed(path/"frontier.csv", head)
    aggregate, by_day = {}, {}
    for sample, link, beds in product(SAMPLES, PAIRS, BEDS):
        label = sample, link, beds
        group, daily = {}, {}
        for buf in BUFFERS:
            dates, times = [], {}
            for i, day in enumerate(stream[sample],1):
                if link == "rotated":
                    day = [(p, day[(j+1)%len(day)][1]) for j,(p,_) in enumerate(day)]
                r, events = simulate(day, beds, buf)
                dates.append(r)
                key = link, beds, buf, i
                if sample == "original":
                    check(historical, key, r)
                for e in events:
                    if sample == "original" and i == 1:
                        check(first, key+(e["position"],), e)
                    if e["status"] == "done":
                        times[i,e["position"]] = e["candidate"]
            if buf == 0:
                zero = times
            common = times.keys() & zero.keys()
            stats = sums(dates)
            stats.update(common=len(common), gained=len(times)-len(common), lost=len(zero)-len(common),
                         common_shift=sum(times[k]-zero[k] for k in common),
                         common_lateness=sum(times[k]-zero[k]-buf*(k[1]-1) for k in common))
            group[buf] = stats
            daily[buf] = dates
        for buf, row in group.items():
            two = ["overtime", "cancelled"]
            row["efficient"] = efficient(row,group.values(),two)
            for clock in CLOCKS:
                row["front_"+clock] = efficient(row,group.values(),two+["blocked",clock])
            if sample != "original":
                continue
            n = row["scheduled"]
            delta, lo, hi = interval(daily[buf],daily[0])
            scores = {"score"+str(c):(row["overtime"]+c*row["cancelled"])/n for c in PENALTIES}
            check(policies, (link,beds,buf), dict(row,days=200, cancel_pct=100*row["cancelled"]/n,
                  ot_per_case=row["overtime"]/n, block_per_case=row["blocked"]/n,
                  delay_per_done=row["delay"]/row["completed"], **scores,
                  delta60=delta, lower60=lo, upper60=hi))
        aggregate[label], by_day[label] = group, daily
    require(not historical and not first and not policies, "uncounted historical rows")
    return aggregate, by_day


def intercept(row, w, v, clock):
    return 4*row["overtime"] + w*row["blocked"] + v*row[clock]


def bounds(lines, buf):
    """Intervals for lower envelope, in ordinary units, including shared endpoints."""
    a, slope = lines[buf]
    lo, hi = F(0), F(240)
    for y, m in lines.values():
        if slope > m:
            hi = min(hi, F(y-a,slope-m))
        elif slope < m:
            lo = max(lo, F(y-a,slope-m))
        elif a > y:
            return None
    return None if lo > hi else (lo,hi)


def loss(row, clock, w, v, c):
    return intercept(row,w,v,clock) + 4*c*row["cancelled"]


def experiments(agg, daily):
    regions, transfer = [], []
    for link,beds,clock,w,v in product(PAIRS,BEDS,CLOCKS,QUARTERS,QUARTERS):
        label = dict(pairing=link,beds=beds,clock=clock,block_weight=w/4,start_weight=v/4)
        fits = {}
        for sample in SAMPLES:
            g = agg[sample,link,beds]
            lines = {b:(intercept(r,w,v,clock),4*r["cancelled"]) for b,r in g.items()}
            fits[sample] = lines
            for b,(a,m) in lines.items():
                interval_ = bounds(lines,b)
                lo, hi = interval_ if interval_ else ("","")
                regions.append(dict(sample=sample,**label,buffer=b,intercept_quarters=a,
                                    cancelled=m//4,can_win=int(bool(interval_)),low=lo,high=hi))
        for c in PENALTIES:
            solutions = []
            for sample in SAMPLES:
                q = {b:a+c*m for b,(a,m) in fits[sample].items()}
                solutions.append([b for b in BUFFERS if q[b] == min(q.values())])
            pick, best = (s[0] for s in solutions)
            days = daily["new",link,beds]
            gap = [loss(x,clock,w,v,c)-loss(y,clock,w,v,c) for x,y in zip(days[pick],days[best])]
            n = agg["new",link,beds][0]["scheduled"]
            require(sum(gap)>=0, "negative regret")
            transfer.append(dict(**label,cancel_weight=c,original_pick=pick,new_pick=best,
                  original_ties="/".join(map(str,solutions[0])),new_ties="/".join(map(str,solutions[1])),
                  new_bookings=n,regret_quarters=sum(gap),regret_per_booking=f"{sum(gap)/(4*n):.6f}",
                  better_days=sum(x<0 for x in gap),same_days=gap.count(0),worse_days=sum(x>0 for x in gap)))
    return regions, transfer


def calculate():
    verify()
    samples, other = streams()
    controls = check_extensions(other)
    agg, daily = panel(samples)
    regions, transfer = experiments(agg,daily)
    totals = [dict(sample=s,pairing=p,beds=k,buffer=b,**r)
              for (s,p,k),points in agg.items() for b,r in points.items()]
    cases = [dict(day=i,position=j,procedure_min=p,recovery_min=q)
             for i,d in enumerate(samples["new"],1) for j,(p,q) in enumerate(d,1)]
    return dict(totals=totals,thresholds=regions,transfer=transfer,new_cases=cases,
                earlier_controls=controls),samples


def build(location):
    files, samples = calculate()
    location.mkdir(exist_ok=True)
    folder = location / "results"
    folder.mkdir()
    for name, rows in files.items():
        write(folder,name,rows)
    with ZipFile(location/"practice.zip","x") as packet:
        for source in (HERE/"learn.md", ORIGINAL/"cases.csv", folder/"new_cases.csv"):
            meta = ZipInfo(source.name, (2027,1,1,0,0,0))
            meta.create_system = 3
            meta.external_attr = 0o100644 << 16
            packet.writestr(meta,source.read_bytes())
    payload = json.dumps(dict(days=samples,rows=files["totals"]),separators=(",",":"))
    page = (HERE/"page.in").read_text().replace("@@PAYLOAD@@",payload)
    with (location/"index.html").open("x",encoding="utf8") as f:
        f.write(page)


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
