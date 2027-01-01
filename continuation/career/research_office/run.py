"""A private, fictional post-award control exercise. No spreadsheet writes or applications."""

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
CASE = HERE / "case"
BASE = HERE.parents[1]
ORIG = BASE.parent / "projects/RA-02"
AUDIT = BASE / "audit/desktop"
AREAS = ("access", "operations", "workforce", "informatics", "methods")
DAYS = [(71, 71), (81, 81), (90, 90), (90, 96)]


def require(criterion, message):
    if not criterion:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze():
    manifest = HERE / "inputs.sha256"
    require(digest(manifest) == (HERE / "frozen.txt").read_text().splitlines()[1].split()[0],
            "Freeze changed")
    for line in manifest.read_text().splitlines():
        expected, name = line.split("  ", 1)
        require(digest(HERE / name) == expected, "Source changed " + name)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def one(rows, **labels):
    selected = [r for r in rows if all(str(r[k]) == str(v) for k, v in labels.items())]
    require(len(selected) == 1, "Ambiguous selector " + str(labels))
    return selected[0]


def save(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def read_sheet():
    with ZipFile(ORIG / "Grant-budget.xlsx") as z:
        book = ET.fromstring(z.read("xl/workbook.xml"))
        require([x.get("name") for x in book.findall(".//{*}sheet")] == ["Grant review"],
                "Workbook sheet")
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    cells = {}
    for c in sheet.findall(".//{*}c"):
        value = c.findtext("{*}v", c.findtext("{*}is/{*}t"))
        if value is not None:
            cells[c.get("r")] = int(value) if value.isdigit() else value
    return cells


def metrics(proposals, selected):
    bids = [proposals[k] for k in selected]
    totals = [sum(int(b[field]) for b in bids) for field in ("internal_usd", "award_usd", "hours")]
    coverage = [sum(int(b[a]) for b in bids) for a in AREAS]
    return (*totals, sum(v > 0 for v in coverage), coverage)


def snapshot(p, schedule, late, budget, capacity):
    start = {} if schedule == "none" else {s[0]: int(s[1:]) for s in schedule.split()}
    require(not start or len(start) == len(schedule.split()), "Repeated grant")
    cost, nominal, hours, areas, _ = metrics(p, start)
    loads = [0, 0, 0]
    entries = []
    for k, r in p.items():
        delay = int(r["late_by"]) if late else 0
        month = start.get(k, 0)
        entries.extend((delay, month))
        if k in start:
            require(int(r["ready"])+delay <= month <= int(r["latest"]), "Grant window")
            loads[month-1] += int(r["hours"])
    require(sum(loads) == hours and max(loads) <= capacity and cost <= budget, "Schedule capacity")
    return ["Fits limits" if start else "No selection", cost, nominal, areas, len(start), 0,
            budget-cost, budget, capacity, "Complete", *loads, *entries]


def reconcile():
    p = {r["id"]: r for r in read(ORIG/"proposals.csv")}
    settings = {k: int(v) for k, v in one(read(CASE/"settings.csv")).items()}
    budget, hours = settings["quarter_ceiling_usd"], settings["hours_per_month"]
    limits = json.loads((ORIG/"limits.json").read_text())
    require(budget in limits["budgets_usd"] and hours in limits["monthly_hours"]
            and limits["months"] == 3 and settings["period_end_day"] == 90, "Limits")
    starts = read(CASE/"opening.csv")
    require(all(int(r["delay_months"]) == 0 for r in starts), "Opening delays")
    plan = "".join(r["id"] for r in starts)
    schedule = " ".join(r["id"]+r["start_month"] for r in starts)
    anchor = snapshot(p, schedule, False, budget, hours)

    # Bind the prior Calc receipt to the original file digests, not just its headline.
    receipt = json.loads((AUDIT/"receipt.json").read_text())
    require(receipt["digests"]["inputs.sha256"] == digest(AUDIT/"inputs.sha256"), "Receipt source")
    manifest = {line.split("  ")[1]: line.split("  ")[0]
                for line in (AUDIT/"inputs.sha256").read_text().splitlines()}
    for name in ("Grant-budget.xlsx", "proposals.csv", "results/feasible.csv"):
        require(manifest["../../../projects/RA-02/"+name] == digest(ORIG/name), "Prior source")
    prior = receipt["RA-02"]
    require(prior[0] == prior[-1] == anchor, "Original and restored receipt")
    sheet = read_sheet()
    require([sheet[c+"8"] for c in "BCDEFGHIJK"] == anchor[:10], "Workbook summary")
    require([sheet["C"+str(n)] for n in range(25,28)] == anchor[10:13], "Monthly hours")
    require([sheet[c+str(n)] for n in range(13,21) for c in "HI"] == anchor[13:], "Start cells")
    for n, (k,r) in enumerate(p.items(), 13):
        require(sheet["B"+str(n)].split()[0] == k, "Proposal ID")
        require([sheet[c+str(n)] for c in "CDEFG"] == [int(r[f]) for f in
                ("internal_usd","award_usd","hours","ready","latest")], "Proposal facts")
        require([sheet[c+str(n+18)] for c in "CDEFGH"] ==
                [*[int(r[a]) for a in AREAS], int(k in plan)], "Priority cells")
    require([sheet[c+"40"] for c in "CDEFG"] == metrics(p, plan)[4], "Coverage")
    for n, load in enumerate(anchor[10:13], 25):
        require([sheet[c+str(n)] for c in "BDE"] == [n-24, hours, hours-load], "Capacity")
    feasible = read(ORIG/"results/feasible.csv")
    require(len(feasible) == 2246 and len(prior) == len(feasible)+11, "Receipt length")
    for i, r in enumerate(feasible, 1):
        observed = snapshot(p, r["schedule"], r["files"] == "delayed",
                            int(r["budget_usd"]), int(r["monthly_hours"]))
        expected = [int(r[k]) for k in ("internal_usd","award_usd","priorities","grants",
                                          "m1","m2","m3")]
        letters = "".join(s[0] for s in r["schedule"].split()) if r["schedule"] != "none" else "none"
        require(prior[i] == observed and observed[1:5]+observed[10:13] == expected
                and sum(observed[10:13]) == int(r["hours"]) and letters == r["plan"],
                "Schedule or saved receipt row " + str(i))
    controls = []

    def add(family, label, selected, count="", basis="", schedule="", expected=None):
        cost, nominal, effort, areas, _ = metrics(p, selected)
        if expected is not None:
            require([cost, nominal, effort, areas] == [int(x) for x in expected], "Variant values")
        controls.append(dict(source=family, setting=label, plan=selected, internal_usd=cost,
                            nominal_usd=nominal, hours=effort, priorities=areas, schedule=schedule,
                            count=count, count_unit=basis))

    opts = dict(budget_usd=budget, monthly_hours=hours)
    decisions = read(ORIG/"results/decisions.csv")
    for files, policy in (("timely","calendar"), ("timely","pooled"), ("delayed","calendar")):
        r = one(decisions, **opts, files=files, policy=policy)
        if files == "timely" and policy == "calendar":
            require((r["schedule"], r["plan"]) == (schedule, plan), "Original assignment")
        add("original",files+" "+policy,r["plan"],r["eligible"],"eligible sets",
            r["schedule"] if r["missed"] == "0" else "",
            [r[k] for k in ("internal_usd","award_usd","hours","priorities")])
        if policy == "pooled":
            add("original","retained after pooled",r["retained"],schedule=r["schedule"])
            require(int(r["retained_usd"]) == controls[-1]["nominal_usd"], "Pooled retained")
    r = one(read(ORIG/"results/stress.csv"), **opts, policy="calendar", plan=plan, late="BC")
    add("original stress","B and C late after selection",r["retained"],schedule=r["schedule"])
    require(int(r["retained_usd"]) == controls[-1]["nominal_usd"], "Stress retained")
    add("workbook cache","Grant review opening",plan,schedule=schedule)
    add("Calc archive","original and restored opening",plan,len(feasible),"archived feasible rows",schedule)

    supplement = read(BASE/"extensions/ops/results/RA-02.csv")
    require(supplement == read(BASE/"labs/RA-02/comparison.csv"), "Lab crosswalk")
    for r in supplement:
        if not r["setting"].startswith("base-"):
            continue
        selected = "".join(k for i,k in enumerate(p) if int(r["plan_mask"]) & (1<<i))
        add("extension and lab",r["setting"],selected,r["eligible"],"eligible sets","",
            [r[k] for k in ("internal_usd","award_usd","hours","priorities")])
    reviews = BASE/"review/grant_calendar/results"
    for r in read(reviews/"decisions.csv"):
        if all(r[k] == str(v) for k,v in opts.items()) and r["late"] == "none":
            add("reviewers",r["review"],r["plan"],r["feasible_plans"],"feasible sets",r["schedule"],
                [r[k] for k in ("internal_usd","award_usd","hours","priorities")])
    for r in read(reviews/"commitments.csv"):
        add("reviewer commitments",r["fixed"],r["plan"],r["feasible_plans"],"sets across 40 states","",
            [r[k] for k in ("internal_usd","award_usd","hours","priorities")])
    common = BASE/"review/reading_g13/results"
    for h in (0,100):
        r = one(read(common/"comparison.csv"),budget=budget,cap=hours,late_bc="none",recusal=0,charge=h)
        for method in ("advance","common"):
            add("timing","%s charge %d" % (method,h),r[method],r[method+"_count"],"sets across 4 futures")
            require(controls[-1]["nominal_usd"] == int(r[method+"_nominal"]), "Timing face value")
            if method == "common":
                require(controls[-1]["internal_usd"] == int(r["common_cost"]), "Timing cost")
    witness = [r for r in read(common/"witness.csv") if (r["plan"],r["charge"],r["mode"],
               r["late_e"],r["absent"]) == (plan,"0","common","0","X")]
    opening = " ".join(sorted(k+r["month"] for r in witness for k in r["starts"]))
    check = snapshot(p, opening, False, budget, hours)
    require(check[10:13] == [int(r["total"]) for r in witness], "Common opening")
    add("timing","example common opening",plan,schedule=opening)
    return settings, {k:int(p[k]["internal_usd"]) for k in plan}, controls


def outcome(margin, mismatch, quote):
    if mismatch:
        return "hold for controller review"
    if margin < quote:
        return "hold for funding or repricing"
    return "forward for separate decision"


def close(opening, settings, activity, statement, number, period, known):
    require(0 < period <= settings["period_end_day"] and period <= known, "Invalid cut")
    require(sorted(r["id"] for r in statement) == sorted(opening), "Missing or repeated project")
    require(all((int(r["period_through"]),int(r["known_through"])) == (period,known)
                for r in statement), "Wrong statement vintage")
    book = {r["id"]:int(r["posted_net_usd"]) for r in statement}
    stamp = dict(round=number, period_through=period, known_through=known)
    entries, audit, transmissions, seen = {}, [], set(), {}
    for r in activity:
        if int(r["received"]) > known:
            continue
        fid, eid = r["feed"], r["event"]
        require(fid and fid not in transmissions and eid, "Transmission identity")
        transmissions.add(fid)
        economic = {k:v for k,v in r.items() if k != "feed"}
        require(min(int(r["effective"]), int(r["received"])) > 0, "Invalid activity day")
        require(seen.setdefault(eid,economic) == economic, "Conflicting copies "+eid)
        if int(r["effective"]) > period:
            status = "later period"
        elif eid in entries:
            status = "identical copy"
        else:
            status = "included"
            entries[eid] = economic
        audit.append(dict(**stamp,**r,treatment=status))
    balances = {k:Counter(opening=v,open=v) for k,v in opening.items()}
    pending, invoices, credited = {}, {}, Counter()
    for event in sorted(entries.values(),key=lambda r:(int(r["effective"]),r["event"])):
        k, kind, ref, value, eid = (event[x] for x in ("id","kind","ref","dollars","event"))
        require(k in opening and value.isdigit() and int(value)>0, "Project or amount")
        value = int(value)
        b = balances[k]
        if kind == "invoice" and not ref:
            b["invoice_total"] += value
            b["posted"] += value
            b["open"] -= value
            invoices[eid] = k, value
        elif kind == "credit":
            require(ref in invoices and invoices[ref][0] == k, "Missing or mismatched invoice")
            credited[ref] += value
            require(credited[ref] <= invoices[ref][1], "Excess credit")
            b["credits"] += value
            b["posted"] -= value
        elif kind in ("estimate_add","estimate_release") and not ref:
            pending[eid] = k, kind, value
        elif kind in ("expand","release"):
            expected = "estimate_add" if kind == "expand" else "estimate_release"
            require(ref in pending and pending[ref][:2] == (k,expected), "Unmatched change")
            del pending[ref]
            if kind == "expand":
                b["expansions"] += value
                b["open"] += value
            else:
                b["releases"] += value
                b["open"] -= value
        else:
            raise ValueError("Unexpected event or reference "+eid)
        require(min(b["open"],b["posted"]) >= 0, "Overdrawn project "+k)
    for k, kind, value in pending.values():
        balances[k]["pending_add" if kind == "estimate_add" else "pending_return"] += value

    details = []
    for k,b in balances.items():
        b["statement"] = book[k]
        b["difference"] = book[k]-b["posted"]
        b["exposure"] = b["posted"]+b["open"]
        require(b["exposure"] == b["opening"]+b["expansions"]-b["releases"]-b["credits"],
                "Project bridge "+k)
        labels = ("opening","invoice_total","credits","expansions","releases","posted","open",
                  "pending_add","pending_return","statement","difference","exposure")
        details.append(dict(**stamp,id=k,**{f:b[f] for f in labels}))
    totals = Counter()
    for b in balances.values():
        totals.update(b)
    absolute = sum(abs(b["difference"]) for b in balances.values())
    margin = settings["quarter_ceiling_usd"]-totals["exposure"]-totals["pending_add"]
    quote = settings["quote_usd"]
    row = dict(**stamp,**{k:totals[k] for k in ("posted","open","pending_add","pending_return",
               "exposure","statement")},headroom=margin,arithmetic_max=max(0,margin),quote=quote,
               quote_balance=margin-quote,net_difference=totals["difference"],
               absolute_difference=absolute,action=outcome(margin, absolute, quote))
    return row, details, audit


def bridge(ledger):
    moves = []
    previous = {}
    for line in ledger:
        key = line["id"]
        before = previous.get(key, Counter(open=line["opening"]))
        delta = {k:line[k]-before[k] for k in ("invoice_total","credits","expansions","releases",
                                               "posted","open","pending_add")}
        dm = delta["credits"] + delta["releases"] - delta["expansions"] - delta["pending_add"]
        require(dm == -delta["posted"]-delta["open"]-delta["pending_add"], "Change bridge")
        moves.append(dict(round=line["round"], id=key, **{"delta_"+k:v for k,v in delta.items()},
                          delta_headroom=dm))
        previous[key] = line
    return moves


def challenges(views, trace):
    first, second, initial, revised = views
    def trial(row, label, adj=0, only_net=False):
        head = row["headroom"] + adj
        discrepancy = abs(row["net_difference"]) if only_net else row["absolute_difference"]
        return dict(round=row["round"],scenario=label,headroom=head,after_quote=head-row["quote"],
                    discrepancy_test=discrepancy,decision=outcome(head,discrepancy,row["quote"]))
    answers = []
    for r in views:
        answers.append(trial(r, "as recorded"))
    answers.append(trial(first, "incorrect early release", first["pending_return"]))
    answers.append(trial(second, "incorrect net-only control", only_net=True))
    later = sum(int(r["dollars"]) for r in trace if r["round"] == revised["round"]
                and r["treatment"] == "later period" and r["kind"] == "credit")
    answers.append(trial(revised, "incorrect later credit", later))
    threshold = initial["headroom"] + initial["pending_add"] - initial["quote"]
    final = int(one(trace,round=4,event="E04")["dollars"])
    for value in (initial["pending_add"], threshold, threshold+1, final):
        answers.append(trial(initial,"alternative final E change "+str(value),
                             initial["pending_add"]-value))
    return answers


def packet(path):
    files = {str(f.relative_to(CASE)):f for f in CASE.rglob("*")
             if f.is_file() and f.suffix in {".csv",".md"}}
    files.update({name:ORIG / name for name in ("proposals.csv","limits.json")})
    require(len(files) == 17, "Unexpected packet content")
    with ZipFile(path, "x") as output:
        for name, source in sorted(files.items()):
            info = ZipInfo(name, date_time=(2027,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100600 << 16
            output.writestr(info,source.read_bytes())


def build(dest):
    freeze()
    settings, opening, controls = reconcile()
    views, ledger, trace, activity = [], [], [], []
    for number, (period,known) in enumerate(DAYS,1):
        folder = CASE/f"{number:02d}"
        new = read(folder/"activity.csv")
        require(all((DAYS[number-2][1] if number>1 else 0) < int(e["received"]) <= known
                    for e in new), "Misfiled update")
        activity.extend(new)
        summary, records, log = close(opening,settings,activity,read(folder/"statement.csv"),
                                      number,period,known)
        views.append(summary)
        ledger.extend(records)
        trace.extend(log)
    moves = bridge(ledger)
    experiments = challenges(views,trace)
    dest.mkdir(exist_ok=False)
    for name, data in (("controls",controls),("decisions",views),("accounts",ledger),
                       ("changes",moves),("feed",trace),("challenges",experiments)):
        save(dest/(name+".csv"),data)
    packet(dest/"Practice.zip")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path,help="choose a new directory")
    build(parser.parse_args().destination)
