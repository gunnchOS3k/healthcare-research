"""Shared research desk and posting queue. Integer minutes, dollars, Python 3.9+."""
import csv
import hashlib
import itertools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPS = HERE.parents[1] / "operations"
GRID = ((9, 16), (16, 19), ("first", "last"), (0, 30, 60), (0, 120))
DAY = 1440
GROUPS = {"I": "initial", "E": "early", "L": "late"}
SHARED = 16 * 30 + 2 * 20 + 8 * 32 + 2 * 48 + 25
FEES = {"teach": 40, "post": 0, "audit": 8, "desk": 0}
DIFF = ("wait_min", "early_min", "late_min", "authorization_hold_min", "boarders",
        "unposted_at48", "academic_gap_at48", "classes48", "spend48_usd", "days",
        "desk_min", "audits", "classes", "spend_usd", "bridge_usd", "settled_usd")


def verify(manifest=HERE / "inputs.sha256"):
    for line in manifest.read_text().splitlines():
        wanted, name = line.split(maxsplit=1)
        actual = hashlib.sha256((manifest.parent / name).read_bytes()).hexdigest()
        if actual != wanted:
            raise ValueError("Frozen file changed: " + name)


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def encode(combo):
    return "-".join(map(str, combo))


def roster(day, hour, order, burden, outage):
    """Label every paid or closed minute. Never cross a gap, reservation or outage."""
    start = hour * 60
    desk = start if order == "first" else start + 120 - burden
    status = ["closed"] * DAY
    status[480:960] = ["available"] * 480
    status[720:750] = ["break"] * 30
    if day == 1:
        status[540:540 + outage] = ["outage"] * outage
    status[start:start + 120] = ["available"] * 120
    status[desk:desk + burden] = ["desk"] * burden
    return status, desk


def replay(early, hour, order, burden, outage):
    factors = early, hour, order, burden, outage
    if any(x not in allowed for x, allowed in zip(factors, GRID)):
        raise ValueError("Unknown scenario")
    key = encode(factors)
    source = rows(OPS / "HA-03/requests.csv")
    queue = sorted(source[:early] + source[16:], key=lambda x: (int(x["arrival"]), x["visit"]))
    records = {}
    office, daily, postings = [], [], []
    audited, taught = set(), set()
    next_clean = 0
    count = early + 12

    def place(person, room, t):
        visit = person["visit"]
        if visit in records:
            raise ValueError("Duplicate visit")
        clear = int(person["clear"]) if "clear" in person else t + int(person["stay"])
        depart = clear + max(int(person["transport"]), int(person["forms"]))
        records[visit] = dict(setting=key, visit=visit, room=room,
                              arrival=int(person.get("arrival", 0)), placed=t, clear=clear,
                              depart=depart, start=None, clean=None, release=None, post=None)

    for person in rows(OPS / "HA-04/discharges.csv"):
        place(person, int(person["room"]), 0)
    for day in range(6):
        base = day * DAY
        status, desk = roster(day, hour, order, burden, outage)
        lesson = True
        kits = 0
        first_job = len(office)

        def fits(length):
            return m + length <= DAY and status[m:m + length] == ["available"] * length

        def assign(kind, duration, visit):
            status[m:m + duration] = [kind] * duration
            office.append(dict(setting=key, day=day, visit=visit, job=kind,
                               start=t, end=t + duration, fee_usd=FEES[kind]))

        for m in range(DAY):
            t = base + m
            if t >= next_clean and (420 <= m <= 855 or 900 <= m <= 1335):
                due = min(((r["depart"], v) for v, r in records.items()
                           if r["start"] is None and r["depart"] <= t), default=None)
                if due:
                    next_clean = t + 45
                    records[due[1]].update(start=t, clean=next_clean)
                    kits += 1
            if burden and m == desk:
                assign("desk", burden, "")
            if m % 15 == 0 and fits(15):
                to_teach = next((v for v in postings if v not in taught), None)
                to_audit = next((v for v in postings if v not in audited), None)
                ready = min(((r["clean"], v) for v, r in records.items()
                             if r["post"] is None and r["clean"] is not None
                             and r["clean"] <= t), default=None)
                if lesson and to_teach and 780 <= m <= 840 and fits(60):
                    assign("teach", 60, to_teach)
                    taught.add(to_teach)
                    lesson = False
                elif ready:
                    v = ready[1]
                    assign("post", 15, v)
                    records[v].update(release=t + 15, post=t + 15)
                    postings.append(v)
                elif to_audit and fits(30):
                    assign("audit", 30, to_audit)
                    audited.add(to_audit)
            while queue and int(queue[0]["arrival"]) <= t:
                busy = {r["room"] for r in records.values()
                        if r["release"] is None or r["release"] > t}
                if len(busy) >= 8:
                    break
                place(queue.pop(0), min(set(range(1, 9)) - busy), t)
            if t == DAY:
                board = len(queue)
        jobs = office[first_job:]
        shared = SHARED + (90 if day == 0 else 0)
        direct = kits * 5 + sum(j["fee_usd"] for j in jobs)
        daily.append(dict(setting=key, day=day, clean_paid_min=960, cleaning_min=kits * 45,
                          office_paid_min=600, break_min=status.count("break"),
                          outage_min=status.count("outage"), idle_min=status.count("available"),
                          desk_min=status.count("desk"), post_min=status.count("post"),
                          audit_min=status.count("audit"), teach_min=status.count("teach"),
                          clean_pay_usd=480, regular_pay_usd=256, relief_pay_usd=96,
                          carts_usd=40, terminal_usd=25, launch_usd=shared - SHARED,
                          shared_usd=shared, direct_usd=direct, spend_usd=shared + direct,
                          receipt_day=day + 30, receipt_usd=status.count("post") // 15 * 100))
        if day == 1:
            unfinished, gap, classes48 = count - len(postings), count - len(audited), len(taught)
        if day >= 1 and len(postings) == count:
            break
    else:
        raise ValueError("Incomplete after six paid days")

    groups = []
    for prefix, name in GROUPS.items():
        subset = [r for v, r in records.items() if v.startswith(prefix)]
        waits = [r["placed"] - r["arrival"] for r in subset]
        teach = sum(v.startswith(prefix) for v in taught)
        audit = sum(v.startswith(prefix) for v in audited)
        groups.append(dict(setting=key, group=name, visits=len(subset), wait_min=sum(waits),
                           max_wait_min=max(waits), hold_min=sum(r["post"] - r["clean"] for r in subset),
                           kits_usd=5 * len(subset), teaching_usd=40 * teach, audit_usd=8 * audit,
                           direct_usd=5 * len(subset) + 40 * teach + 8 * audit,
                           receipts_usd=100 * len(subset)))
    days = len(daily)
    spend = sum(r["spend_usd"] for r in daily)
    receipts = sum(r["receipt_usd"] for r in daily)
    early_wait, late_wait = groups[1]["wait_min"], groups[2]["wait_min"]
    summary = dict(setting=key, wait_min=early_wait + late_wait, early_min=early_wait, late_min=late_wait,
                   authorization_hold_min=sum(r["hold_min"] for r in groups),
                   boarders=board, unposted_at48=unfinished, academic_gap_at48=gap,
                   classes48=classes48, spend48_usd=sum(r["spend_usd"] for r in daily[:2]),
                   days=days, desk_min=days * burden, clean_paid_h=16 * days, office_paid_h=10 * days,
                   cart_shifts=2 * days, terminal_min=sum(j["end"] - j["start"] for j in office),
                   posts=len(postings), classes=len(taught), audits=len(audited),
                   shared_usd=sum(r["shared_usd"] for r in daily),
                   direct_usd=sum(g["direct_usd"] for g in groups),
                   spend_usd=spend, bridge_usd=max(0, spend - 1800),
                   receipts_usd=receipts, settled_usd=1800 + receipts - spend)
    return summary, list(records.values()), office, daily, groups


def contrasts(index):
    for (n, hour, order, burden, outage), b in index.items():
        matches = []
        if hour == 19:
            matches.append(("later", (n, 16, order, burden, outage)))
        if burden:
            matches.append(("burden", (n, hour, order, 0, outage)))
            if order == "last":
                matches.append(("last", (n, hour, "first", burden, outage)))
        for kind, match in matches:
            a = index[match]
            yield dict(contrast=kind, setting=b["setting"], comparator=a["setting"],
                       **{k: b[k] - a[k] for k in DIFF})


def main(folder):
    verify()
    if folder.exists() and any(folder.iterdir()):
        raise FileExistsError("Choose a new or empty output folder")
    folder.mkdir(exist_ok=True, parents=True)
    index = {}
    tables = {name: [] for name in ("episodes", "office", "daily", "groups")}
    for combo in itertools.product(*GRID):
        summary, *logs = replay(*combo)
        index[combo] = summary
        for table, log in zip(tables.values(), logs):
            table.extend(log)
    tables.update(scenarios=list(index.values()), differences=list(contrasts(index)))
    for name, data in tables.items():
        with (folder / (name + ".csv")).open("x", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results")
