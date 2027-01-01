"""Decision denominators from archived exercise tables. No empirical probabilities."""
import csv
import hashlib
from pathlib import Path
from fractions import Fraction as Q
from collections import defaultdict

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent


def need(condition, key):
    if not condition:
        raise ValueError(key)


def read(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t" if p.suffix == ".tsv" else ","))
    need(rows and all(None not in r and None not in r.values() for r in rows), p)
    return rows


def index(rows, field):
    d = {r[field]: r for r in rows}
    need(len(d) == len(rows), field)
    return d


def keyed(rows, fields):
    keys = fields.split()
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[x] for x in keys)].append(row)
    return groups


def pair(rows, fields, variable, low, high):
    groups = keyed(rows, fields)
    for key, group in groups.items():
        d = index(group, variable)
        need({low, high} <= d.keys(), (variable, key))
        yield d[low], d[high]


def files():
    pinned = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        code, name = line.split("  ")
        p = (REVIEW / name).resolve()
        need(REVIEW in p.parents and hashlib.sha256(p.read_bytes()).hexdigest() == code, name)
        pinned[name] = p
    return pinned


def score():
    pinned = files()
    inputs = index(read(HERE / "sources.tsv"), "candidate")
    tables = {}
    for i, row in inputs.items():
        data = read(pinned[row["file"]])
        for n, item in enumerate(data, 2):
            item["_line"] = str(n)
        tables[i] = data
    result, traces = [], []

    def count(question, unit, cases, numerator, denominator):
        # A case contains the source row(s), represented multiplicity and named flags.
        i = question[:3]
        total = eligible = hits = 0
        for rows, w, flags in cases:
            need(w > 0, question)
            ok = denominator is None or flags[denominator]
            yes = ok and flags[numerator]
            total += w
            eligible += w * ok
            hits += w * yes
            traces.append(dict(check=question, lines="|".join(r["_line"] for r in rows),
                               units=w, in_denominator=int(ok), in_numerator=int(yes)))
        need(eligible, question)
        result.append(dict(candidate=i, check=question, source=inputs[i]["file"], unit=unit, total=total,
                           subset=denominator or "all", denominator=eligible, outcome=numerator, numerator=hits))

    cases = []
    for key, rows in keyed(tables["A04"], "other_pct shift_each_unit").items():
        need(len(keyed(rows, "target_rr voluntary_rr")) == len(rows) == 10, key)
        vals = {(Q(r["voluntary_std_pp"]),Q(r["all_std_pp"]),Q(r["voluntary_pool_pp"])) for r in rows}
        need(len(vals) == 1, key)
        v, a, raw = vals.pop()
        cases.append((rows, 1, dict(sign_flip=v*a < 0, pooled_nonnegative=raw >= 0)))
    count("A04_exit_definition","exit allocation",cases,"sign_flip",None)
    count("A04_pool","exit allocation",cases,"pooled_nonnegative","sign_flip")

    cases = []
    for r in tables["A05"]:
        low, cap, op, both = [Q(r[f]) for f in ("LL","HL","LH","HH")]
        error = cap + op - low - both
        need(error == Q(r["overlap"]),r["_line"])
        cases.append(([r],1,dict(overstatement=error>0, two_gains=min(op,cap)>low)))
    count("A05_all","authorization setting",cases,"overstatement",None)
    count("A05_two","authorization setting",cases,"overstatement","two_gains")

    cases = []
    for a,b in pair(tables["A06"],"local_nights startup_weeks dispatch group","pool","2","3"):
        need(a["profiles"] == b["profiles"] and a["held"] == b["held"] == "none","profiles")
        x,y = [int(r["score_last"])-int(r["minimum_last"]) for r in (a,b)]
        cases.append(([a,b],int(a["profiles"]),dict(same_at_two=x==0, faster_at_three=y>0, slower_at_three=y<0)))
    count("A06_faster","weighted profile-setting",cases,"faster_at_three","same_at_two")
    count("A06_slower","weighted profile-setting",cases,"slower_at_three","same_at_two")

    def winners(r):
        scores = {k:Q(r[k]) for k in ("protect","commit","reserve")}
        low = min(scores.values())
        choices = {k for k,v in scores.items() if v == low}
        need(choices == set(r["choose"].split()) and low == Q(r["minimax"]),r["_line"])
        return choices
    cases = []
    for a,b in pair(tables["A07"],"weight deposit linked","range","wide","narrow"):
        x,y = winners(a),winners(b)
        cases.append(([a,b],1,dict(changed=x!=y, disjoint=not (x & y))))
    count("A07_change","forecast pair",cases,"changed",None)
    count("A07_forced","forecast pair",cases,"disjoint","changed")

    cases = []
    for a,b in pair(tables["G04"],"gate structure fee revision_usd","withhold_pct","0","100"):
        need(Q(a["final_cash"]) == Q(b["final_cash"]),"cash")
        cases.append(([a,b],1,dict(sign_flip=Q(a["december_cash"])*Q(b["december_cash"])<0,
                                   trough_changed=Q(a["lowest_cash"])!=Q(b["lowest_cash"]))))
    count("G04_close","withholding pair",cases,"sign_flip",None)
    count("G04_trough","withholding pair",cases,"trough_changed","sign_flip")

    cases = []
    for r in tables["G08"]:
        change = int(r["after"])-int(r["before"])
        need(change == int(r["verified_change"]) and int(r["to_workers"])-int(r["from_workers"])==1,r["_line"])
        cases.append(([r],1,dict(early_tie=int(r["first_reply_change"])==0, worse=change>0)))
    count("G08_ownership","adjacent staffing comparison",cases,"worse","early_tie")

    cases = []
    for a,b in pair(tables["G11"],"cap_usd extra_per_item rush_capacity late_limit supplier_g","floor_kwh","14100","15000"):
        x,y = int(a["feasible_pairs"]), int(b["feasible_pairs"])
        need(x >= y and bool(y)==bool(b["combined_peak_g"]) and bool(x)==bool(a["combined_peak_g"]), "feasible")
        cases.append(([a,b],1,dict(lower_fits=x>0, both_fit=y>0, lost=y==0,
                                   heavier=y>0 and int(b["combined_peak_g"])>int(a["combined_peak_g"]))))
    count("G11_lost","floor pair",cases,"lost","lower_fits")
    count("G11_mass","floor pair",cases,"heavier","both_fit")

    cases = []
    for k, group in keyed(tables["G12"],"age_days term_years maintenance annual_tasks fallback_cap fallback_usd").items():
        selected = []
        for d in (0,1):
            match = [r for r in group if int(r["start_day"])<=d and (not r["last_day"] or int(r["last_day"])>=d)]
            need(len(match)==1,k)
            selected.append(match[0])
        x,y = (r["choice"] for r in selected)
        need(x!="hold" or y=="hold",k)
        cases.append((selected,1,dict(available=x!="hold",initial_A=x=="A",changed=x!=y)))
    count("G12_available","procurement setting",cases,"available",None)
    count("G12_day","procurement setting",cases,"changed","available")
    count("G12_A","procurement setting",cases,"changed","initial_A")

    cases = []
    for r in tables["G13"]:
        loss = int(r["advance_count"])-int(r["common_count"])
        need(loss==int(r["lost"])>=0,r["_line"])
        cases.append(([r],1,dict(shrinks=loss>0, winner_changes=r["advance"]!=r["common"])))
    count("G13_options","calendar setting",cases,"shrinks",None)
    count("G13_winner","calendar setting",cases,"winner_changes","shrinks")

    cases = []
    for a,b in pair(tables["G14"],"source destination second weeks relief_h transfer_train_h price_usd through_week policy cap_h","minimum_h","0","40"):
        for r in (a,b):
            full = int(r["base_short_h"])==int(r["plan_short_h"])==0
            need(full == bool(int(r["comparable"])) == bool(r["net_usd"]),r["_line"])
            if full:
                need(Q(r["base_usd"])-Q(r["plan_usd"])-Q(r["price_usd"])==Q(r["net_usd"]),r["_line"])
        both = bool(a["net_usd"] and b["net_usd"])
        cases.append(([a,b],1,dict(full=both, gain=both and Q(a["net_usd"])>0, loss=both and Q(b["net_usd"])<0)))
    count("G14_full","term pair",cases,"full",None)
    count("G14_gain","term pair",cases,"gain","full")
    count("G14_reversal","term pair",cases,"loss","gain")

    cases = []
    for r in tables["G17"]:
        if r["shown"]!="2":
            continue
        v,p,f = (int(r[k]) for k in ("appearances","passes","fails"))
        need(v==p+f and v>0,r["_line"])
        cases.append(([r],1,dict(accepted=r["observed"]=="pass", may_fail=f>0, only_fails=p==0)))
    count("G17_form","distinct form",cases,"may_fail","accepted")
    count("G17_no_pass","distinct form",cases,"only_fails","accepted")
    weighted = []
    for rows,_,flags in cases:
        for col in ("passes","fails"):
            w = int(rows[0][col])
            if w:
                weighted.append((rows,w,dict(accepted=flags["accepted"],incorrect=col=="fails")))
    count("G17_views","complete-response view",weighted,"incorrect","accepted")
    [row] = [r for r in read(pinned["reading_g17/summary.csv"]) if r["shown"]=="2" and r["rule"]=="observed"]
    need((len(cases),result[-1]["total"],result[-1]["denominator"],result[-1]["numerator"]) ==
         (int(row["forms"]),int(row["views"]),int(row["wrong_pass"])+int(row["pass_ok"]),int(row["wrong_pass"])),"G17")
    return result, traces
