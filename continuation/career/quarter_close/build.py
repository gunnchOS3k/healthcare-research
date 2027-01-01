"""Reconcile the frozen synthetic evidence and produce one offline rehearsal."""

import argparse
from base64 import b64encode
import csv
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
CASE = HERE.parent / "research_office"
RESULTS = CASE / "results"
ACTIONS = {"funds": "hold for funding or repricing", "review": "hold for controller review",
           "forward": "forward for separate decision"}
NUMERIC = {"opening", "invoice_total", "credits", "expansions", "releases", "pending_add",
           "pending_return", "posted", "open", "exposure", "statement", "difference"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify():
    frozen = HERE / "inputs.sha256"
    check(digest(frozen) == (HERE / "frozen.txt").read_text().splitlines()[1].split()[0],
          "Freeze mismatch")
    for line in frozen.read_text().splitlines():
        checksum, name = line.split("  ", 1)
        check(digest(HERE / name) == checksum, f"Source changed {name}")
    for ledger in ("inputs.sha256", "proof.sha256"):
        for line in (CASE / ledger).read_text().splitlines():
            checksum, name = line.split("  ", 1)
            if name.startswith(("case/", "results/")):
                check(digest(CASE / name) == checksum, "Case digest " + name)


def reconcile(group, decision, ceiling, quote):
    check([x["id"] for x in group] == list("BCEG"), "Project identities")
    amounts = []
    for x in group:
        posted = x["invoice_total"] - x["credits"]
        reserved = x["opening"] + x["expansions"] - x["releases"] - x["invoice_total"]
        gap = x["statement"] - posted
        check((posted, reserved, gap, posted+reserved) ==
              (x["posted"], x["open"], x["difference"], x["exposure"]), "Line mismatch")
        check(min(posted, reserved, x["pending_add"], x["pending_return"]) >= 0, "Negative line")
        amounts.append((posted, reserved, x["pending_add"], x["pending_return"], gap, abs(gap)))
    posted, reserved, pending, potential, net, absolute = map(sum, zip(*amounts))
    room = ceiling-posted-reserved-pending
    action = "review" if absolute else ("funds" if room < quote else "forward")
    expected = dict(posted=posted, open=reserved, pending_add=pending, pending_return=potential,
                    exposure=posted+reserved, statement=posted+net, headroom=room,
                    arithmetic_max=max(room,0), quote=quote, quote_balance=room-quote,
                    net_difference=net, absolute_difference=absolute)
    check(all(int(decision[k]) == v for k,v in expected.items()), "Decision amount mismatch")
    check(decision["action"] == ACTIONS[action], "Decision route mismatch")
    return dict(posted=posted, open=reserved, pending=pending, gap=absolute, headroom=room,
                route=action)


def evidence():
    verify()
    setup, = rows(CASE / "case/settings.csv")
    limit, fee = int(setup["quarter_ceiling_usd"]), int(setup["quote_usd"])
    decisions = rows(RESULTS / "decisions.csv")
    accounts = rows(RESULTS / "accounts.csv")
    audit = rows(RESULTS / "feed.csv")
    check((len(accounts), len(decisions), len(audit)) == (16,4,50), "Coverage changed")
    packet, seen, previous = [], {}, 0
    for n, decision in enumerate(decisions,1):
        folder = CASE / "case" / f"{n:02d}"
        report, received = int(decision["period_through"]), int(decision["known_through"])
        check(int(decision["round"]) == n and report <= received, "Wrong cutoff")
        lines = []
        for x in rows(folder / "statement.csv"):
            line, = [a for a in accounts if a["round"] == str(n) and a["id"] == x["id"]]
            check((x["period_through"],x["known_through"],x["posted_net_usd"]) ==
                  (str(report),str(received),line["statement"]), "Statement mismatch")
            check((line["period_through"],line["known_through"]) == (str(report),str(received)),
                  "Account cut")
            lines.append(dict(id=x["id"], note=x["source_note"],
                              **{k:int(line[k]) for k in sorted(NUMERIC)}))
        answer = reconcile(lines,decision,limit,fee)
        latest = rows(folder / "activity.csv")
        for item in latest:
            check(previous < int(item["received"]) <= received, "Out-of-order receipt")
            check(item["feed"] not in seen, "Repeated feed")
            seen[item["feed"]] = item
        saved = [x for x in audit if x["round"] == str(n)]
        check([x["feed"] for x in saved] == list(seen), "Feed scope")
        recognized = {}
        for item in saved:
            check((item["period_through"],item["known_through"]) == (str(report),str(received)),
                  "Trace cut")
            raw = seen[item["feed"]]
            check(all(item[k] == v for k,v in raw.items()), "Trace content")
            signature = {k:v for k,v in raw.items() if k != "feed"}
            event = item["event"]
            if int(item["effective"]) > report:
                status = "later period"
            elif event in recognized:
                check(signature == recognized[event], "Inconsistent copies")
                status = "identical copy"
            else:
                recognized[event] = signature
                status = "included"
            check(item["treatment"] == status, "Treatment changed")
        refs = {r["ref"] for r in recognized.values()}
        for line in lines:
            for kind, field in (("estimate_add","pending_add"), ("estimate_release","pending_return")):
                amount = sum(int(r["dollars"]) for event,r in recognized.items()
                             if r["id"] == line["id"] and r["kind"] == kind and event not in refs)
                check(amount == line[field], "Unsettled change")
        packet.append(dict(report=report,received=received,lines=lines,news=latest,answer=answer))
        previous = received
    return dict(limit=limit,quote=fee,stages=packet)


def policy_hash(text):
    return "sha256-"+b64encode(sha256(text.encode("utf-8")).digest()).decode("ascii")


def render():
    data = json.dumps(evidence(), sort_keys=True, separators=(",",":")).replace("<","\\u003c")
    script = (HERE/"app.js").read_text().replace("@@CASE@@",data)
    style = (HERE/"page.css").read_text()
    page = (HERE/"shell.in").read_text()
    for tag, value in (("JS_DIGEST",policy_hash(script)), ("CSS_DIGEST",policy_hash(style)),
                       ("STYLE",style), ("SCRIPT",script)):
        check(page.count("@@"+tag+"@@") == 1, "Template marker")
        page = page.replace("@@"+tag+"@@",value)
    return page.encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path,help="new HTML path")
    page = render()
    with parser.parse_args().output.open("xb") as f:
        f.write(page)
