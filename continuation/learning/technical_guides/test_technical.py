"""Instructor-side checks. Derive every guided pair from learner inputs only."""
from collections import Counter, defaultdict
from io import StringIO
from itertools import combinations, product
from pathlib import Path
from zipfile import ZipFile
from unittest import TestCase, main
import csv
import hashlib
import importlib.util
import json
import math
import re

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("technical_builder", ROOT/"build.py")
kits = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kits)


def read(name, path):
    with ZipFile(ROOT/(name+".zip")) as z:
        text = z.read("inputs/"+path).decode("utf-8-sig")
    return json.loads(text) if path.endswith(".json") else list(csv.DictReader(StringIO(text)))


class Archives(TestCase):
    def test_original_members_and_rebuild(self):
        counts = dict(service_lifecycle=5, oversight_limits=5, workplace_tasks=2,
                      choice_review=4, backup_operations=4, receiver_trial=7, signal_reference=3)
        self.assertEqual(set(counts),set(kits.FILES))
        for k, size in counts.items():
            path = ROOT/(k+".zip")
            self.assertEqual(path.read_bytes(), kits.packet(k))
            with ZipFile(path) as z, ZipFile(kits.original(k)) as original:
                self.assertIsNone(z.testzip())
                self.assertEqual(len(z.namelist()), size+4)
                expected = {"inputs/"+source.replace("/inputs/", "/"):source for source in kits.FILES[k].split()}
                self.assertEqual(set(z.namelist()), set(expected) | {"START.md","lesson.md","design.md","files.sha256"})
                for target, source in expected.items():
                    self.assertEqual(z.read(target), original.read(source))
                manifest = {f:h for h,f in (line.split("  ") for line in z.read("files.sha256").decode().splitlines())}
                self.assertEqual(manifest, {p:hashlib.sha256(z.read(p)).hexdigest()
                                            for p in z.namelist() if p!="files.sha256"})

    def test_stages_and_no_outcome_links(self):
        found = set()
        for k in kits.FILES:
            with ZipFile(ROOT/(k+".zip")) as z:
                text = "\n".join(z.read(p).decode() for p in ("START.md", "design.md", "lesson.md"))
                self.assertNotRegex(text, r"(?i)(?:https?://|www\.|\.\./|\]\(|results/|solutions?[./]|answers?[./]|\.py\b|\.zip\b|outputs/)")
                self.assertNotRegex(text, r"640\.53|441\.13|353\.42|171\.54|−199\.4|\b22308\b|WR-05|BoundaryCount")
                parts = re.split(r"(?m)^## ",z.read("lesson.md").decode())[1:]
                for part in parts:
                    topic = part.split()[0]
                    found.add(topic)
                    self.assertEqual(re.findall(r"(?m)^(\d)\. ",part),list("1234567"))
                    self.assertRegex(part,r"4\. \*\*Compare\.\*\*.*\bA\b.*\bB\b")
                    self.assertIn("## "+topic+" ·",z.read("design.md").decode())
        self.assertEqual(found, set("Feed Owners Horizon Exchange Agreement Proof RotationTime ResumeTask Borrowed Appeal Withdraw LinkCost Buffer Recheck Sender Mount".split()))

    def test_isolation_and_attribution(self):
        with ZipFile(ROOT/"workplace_tasks.zip") as z:
            data = {p for p in z.namelist() if p.startswith("inputs/")}
            self.assertEqual(data, {"inputs/HW-05/work.csv","inputs/EX-03/entries.csv"})
            raw = b"".join(z.read(f) for f in z.namelist()).lower()
            for token in (b"wr-05",b"boundarycount",b"signals",b"labels.csv",b"template",b"traces.csv",b"detector",b"scoring/"):
                self.assertNotIn(token,raw)
        with ZipFile(ROOT/"signal_reference.zip") as z:
            self.assertIn(b"Creative Commons Attribution 4.0",z.read("inputs/credit.txt"))
            self.assertEqual({p for p in z.namelist() if p.startswith("inputs/")},
                             {"inputs/traces.csv","inputs/coefficients.csv","inputs/credit.txt"})
        with ZipFile(ROOT/"receiver_trial.zip") as z:
            self.assertIn("Keep inputs/reference closed", z.read("START.md").decode())
            self.assertFalse(any("label" in p or "target" in p for p in z.namelist()))


LIFE, OVERSIGHT, WORK = "service_lifecycle", "oversight_limits", "workplace_tasks"
CHOICE, BACKUP = "choice_review", "backup_operations"


def brief_data():
    reference = {(r["period"],r["area"]):r for r in read(OVERSIGHT,"AI-04/register.csv")}
    return {b["brief"]:(b, reference[b["period"],b["area"]]) for b in read(OVERSIGHT,"AI-04/briefs.csv")}


def rule(row, change=0):
    return "review" if 5*(int(row["late"])+change) >= int(row["scheduled"]) else "monitor"


def incorrect(b, s):
    return any(b[k]!=s[k] for k in ("scheduled","late","scope")) or b["recommendation"]!=rule(s)


class Pairs(TestCase):
    def test_feed(self):
        week = read(LIFE,"DH-03/week.csv")
        missing = sum(int(row["generated"])//4 for row in week[:2])
        pair = []
        for restore in (False, True):
            # Actual pending equals generated less reviewed, with a separate
            # lock on unrecovered items and separate reconciliation effort.
            pending = clerks = 0
            for day, r in enumerate(week*3,1):
                pending += int(r["generated"])
                if day <= 2:
                    continue
                if day == 5 and restore:
                    clerks = missing
                slots = (2+(day<=9))*((240-int(r["other_minutes_per_person"]))//6)
                paid = min(clerks,slots)
                clerks -= paid
                floor = missing if day<5 or not restore else 0
                pending = max(floor,pending-slots+paid)
            pair.append(pending)
        self.assertEqual(pair,[41,0])

    def test_owners(self):
        jobs = {r["id"]:r for r in read(LIFE,"DH-05/features.csv")}
        for patch in read(LIFE,"DH-05/changes.csv"):
            for k,v in patch.items():
                if k not in ("id","batch") and v:
                    jobs[patch["id"]][k]=v
        self.assertEqual(len(set(r["script"] for r in jobs.values())),len(jobs))
        eligible = [v for v in jobs.values() if v["owner"] and v["script"] and v["acceptance"]
                    and v["passed"]==v["required"] and int(v["required"])>0 and 1<=int(v["check_day"])<=30]
        def fits(group, pool):
            # Serve in deadline order. Use cumulative working units.
            used = Counter()
            for job in sorted(group, key=lambda r:int(r["check_day"])):
                role = "*" if pool else job["owner"]
                used[role] += int(job["required"])
                if used[role] > int(job["check_day"])//7 * (18 if pool else 6):
                    return False
            return True
        self.assertEqual([max(n for n in range(len(eligible)+1)
                              if any(fits(group,pool) for group in combinations(eligible,n)))
                          for pool in (False,True)],[5,6])

    def test_horizon(self):
        updates = read(LIFE,"RA-05/dossier.csv")+read(LIFE,"RA-05/additions.csv")
        meetings = []
        for horizon in (0,7):
            valid = []
            for day in range(15,91,7):
                latest = {r["gate"]:r for r in sorted(updates,key=lambda r:int(r["review_day"]))
                          if int(r["review_day"])<=day}
                if len(latest)==6 and all(r["record"] and r["steward"] and r["result"]=="verified"
                    and day+horizon-int(r["review_day"])<=30 for r in latest.values()):
                    valid.append(day)
            meetings.append(valid)
        self.assertEqual(meetings,[[29,50],[]])

    def test_exchange(self):
        pairs = brief_data()
        def mismatches(period, east):
            wrong = 0
            for b,s in pairs.values():
                delta = east*(1 if s["area"]=="East" else -1) if s["period"]==period else 0
                self.assertTrue(0 <= int(s["late"])+delta <= int(s["scheduled"]))
                wrong += b["recommendation"]!=rule(s,delta)
            return wrong
        base = mismatches("",0)
        variants = [base]+[mismatches(p,x) for p in {s["period"] for b,s in pairs.values()} for x in (-1,1)]
        self.assertEqual((base,min(variants),max(variants)),(4,3,5))

    def test_agreement(self):
        facts = brief_data()
        cards = {r["brief"]:r for r in read(OVERSIGHT,"AI-05/cards.csv")}
        def order(k):
            b,s = facts[k]
            return s["priority"]!="high", bool(b["scope"] and b["recommendation"]==rule(b)), k
        queue = sorted((k for k in cards if cards[k]["first"]=="pass"),key=order)
        values = []
        for cost in (0,4):
            missed = {k for k in queue if incorrect(*facts[k])}
            remaining = 28
            for k in queue:
                if remaining < 4+cost:
                    break
                remaining -= 4
                if cards[k]["specialist"]=="hold":
                    missed.discard(k)
                elif cost:
                    remaining -= cost
                    missed.discard(k)
            values.append((len(missed),sum(facts[k][1]["priority"]=="high" for k in missed)))
        self.assertEqual(values, [(2,1),(3,0)])

    def test_proof(self):
        history = {r["period"]:r for r in read(OVERSIGHT,"HG-05/history.csv")}
        facts = brief_data()
        matched = []
        for plus in (False,True):
            num = 0
            for log in read(OVERSIGHT,"HG-05/decisions.csv"):
                ref = history[log["period"]]
                if not (log["snapshot"]==ref["snapshot"] and log["build"]==ref["build"]==ref["authorized"]
                        and log["reviewer"] in ("Lead","Desk")):
                    continue
                initial,s = facts[log["brief"]]
                b = dict(initial)
                if log["disposition"]=="correct" and log["reason"]:
                    reason = log["reason"]
                    if reason=="scope":
                        b["scope"]=s["scope"]
                    if reason=="figure":
                        b.update(late=s["late"],scheduled=s["scheduled"])
                    if reason=="rule" or (reason=="figure" and plus):
                        b["recommendation"]=rule(s)
                elif log["disposition"]!="accept":
                    continue
                num += not incorrect(b,s)
            matched.append(num)
        self.assertEqual(matched,[3,5])

    def test_rotation_time(self):
        rows = [tuple(map(int,x.values())) for x in read(WORK,"HW-05/work.csv")]
        active = [b for b,pause,_,_ in rows if not pause]
        candidates = []
        for cut in combinations(range(1,len(active)),6):
            if sum(cut[1::2])-sum(cut[::2])!=14:
                continue
            swaps = tuple(active[i] for i in cut)
            person = q = s = ran = peak = 0
            jobs = [0,0]
            for b,pause,scheduling,review in rows:
                switched = b in swaps
                person ^= switched
                cap = 0 if pause else 15-2*switched
                ran = cap if (pause or switched) else ran+cap
                peak = max(peak,ran)
                done = min(cap,q+scheduling)
                jobs[person] += done
                q += scheduling-done
                s = max(0,s+review-cap)
            candidates.append((q+s,peak,abs(jobs[0]-jobs[1]),swaps))
        self.assertEqual((len(candidates),min(candidates)[:2],min((b,a,w,c) for a,b,w,c in candidates)[:2]),
                         (22308,(6,90),(58,8)))

    def test_resume_task(self):
        auto = [r for r in read(WORK,"EX-03/entries.csv") if r["outage"]=="0"]
        errors = [r for r in auto if r["mismatch"]=="1"]
        margin = sum(int(r["manual_s"])-int(r["hands_free_s"])-int(r["verify_s"]) for r in auto)
        base = margin-4*3600-60*len(errors)
        checkpoint = base-sum(8+int(r["verify_s"]) for r in errors[1::2])
        restart = base-sum(int(r["hands_free_s"])+int(r["verify_s"])+30 for r in errors[1::2])
        self.assertEqual((checkpoint,restart), (38432,26468))
        self.assertAlmostEqual((restart-checkpoint)/60,-199.4)

    def test_borrowed(self):
        rows = read(CHOICE,"HP-02/copy.csv")
        pair = []
        for field in ("id","wording"):
            supply = defaultdict(set)
            for r in rows:
                supply[r[field]].update(r["proof"].split())
            gaps = 0
            for r in rows:
                words = set(r["wording"].lower().split())
                need = {"count"}
                if "exactly" in words or "disorder" in words:
                    need.add("accuracy")
                if "disorder" in words:
                    need.add("purpose")
                if r["audience"]=="team":
                    need.add("audience")
                gaps += len(need-supply[r[field]])
            pair.append(gaps)
        self.assertEqual(pair,[8,4])

    def test_appeal(self):
        rows = sorted(read(CHOICE,"HP-03/notices.csv"), key=lambda r:r["id"])
        paths = [(set(r["channels"].split()) | {"phone"}) & set(r["usable"].split()) for r in rows]
        first = []
        for options in paths:
            first.append(next((c for c in ("phone","web") if c in options and first.count(c)<3),""))
        def rank(seq):
            covered = tuple(int(bool(item)) for item in seq)
            only = sum(a for a,r in zip(covered,rows) if r["usable"]=="phone")
            return sum(covered), only, covered, tuple(c=="web" for c in seq)
        protect = max((seq for seq in product(*(p|{""} for p in paths))
                       if seq.count("phone")<=3 and seq.count("web")<=3),key=rank)
        assigned = [min(5,sum(bool(c) and r["recorded"] in ("time","full") for r,c in zip(rows,seq)))
                    for seq in (first,protect)]
        self.assertEqual(assigned,[5,4])

    def test_withdraw(self):
        history = read(CHOICE,"HP-05/history.csv")
        episodes = {}
        for who in {r["person"] for r in history}:
            history_map = {int(r["minute"]):r["choice"] for r in history if r["person"]==who}
            episode = None
            for t in range(31):
                if t in history_map:
                    episode = t if history_map[t]=="allow" else None
                episodes[who,t]=episode
        pair = []
        for strict in (False,True):
            used = []
            for r in read(CHOICE,"HP-05/jobs.csv"):
                states = [episodes.get((r["person"],int(r[key]))) for key in ("queued","sent","used")]
                if None not in states and (not strict or len(set(states))==1):
                    used.append(states[0]!=states[-1])
            pair.append((len(used),sum(used)))
        self.assertEqual(pair,[(2,1),(1,0)])

    def test_link_cost(self):
        counts = [int(r["surge"]) for r in read(BACKUP,"HC-04/demand.csv")]
        gains = []
        # With priority dispatch only messages from the current batch can gain
        # timeliness. The last batch is timely even with no secondary service.
        for failure in (0,counts.index(max(counts))):
            net = -(15+20*len(counts))
            for index,n in enumerate(counts[:-1]):
                if index==failure:
                    continue
                timely = min(n,8)
                priority = min(timely,len(range(1,n+1,3)))
                net += 3*timely+6*priority
            gains.append(net)
        self.assertEqual(gains,[42,-12])

    def test_buffer(self):
        sizes = [int(r["raw" if r["report"] in ("M2","M4") else "summary"])
                 for r in read(BACKUP,"HC-05/reports.csv")]
        self.assertLessEqual(sum(sizes),1800)
        pair = []
        # Contiguous available spans bound which complete records survive restart.
        for segments in ((4,12),(1,4,4,4,3)):
            left = sizes.copy()
            for length in segments:
                budget = 120*length
                while left and budget>=left[0]:
                    budget -= left.pop(0)
            pair.append(len(sizes)-len(left))
        self.assertEqual(pair,[3,1])

    def test_recheck(self):
        rev = {r["slot"]:int(r["West"]) for r in read(BACKUP,"HG-03/restored.csv")}
        tickets = defaultdict(set)
        for row in read(BACKUP,"HG-03/paper.csv"):
            tickets[row["slot"]].add((int(row["base"]),row["request"]))
        def eligible(k,t):
            if k not in rev or (k=="B" and t<8) or len(tickets[k])!=1:
                return False
            return next(iter(tickets[k]))[0] == rev[k]+(k=="C" and t>=6)
        pair = []
        for ordered in (sorted(tickets),sorted(tickets,key=lambda k:(not eligible(k,0),k))):
            pair.append(sum(eligible(k,4*(i//2+1)) and not eligible(k,12) for i,k in enumerate(ordered)))
        self.assertEqual(pair,[0,1])

    def test_sender(self):
        rows = {}
        for entry in read("receiver_trial","wire/A.json")["entry"]:
            resource = entry["resource"]
            if resource["resourceType"]!="Observation":
                continue
            key = int(resource["id"].split("-")[-1])
            packets = {c["code"]["coding"][0]["code"]:c["valueInteger"] for c in resource["component"]}
            rows[key] = (packets["expected-packets"],packets["received-packets"],
                         resource.get("valueQuantity",{}).get("value"))
        gold = {int(r["end_min"]):(int(r["expected_packets"]),int(r["received_packets"]),
                                    float(r["mean_abs_gyro_dps"]) if r["mean_abs_gyro_dps"] else None)
                for r in read("receiver_trial","reference/windows.csv")}
        self.assertEqual(rows,gold)
        verdicts = []
        for k in (11,3):
            changed = dict(rows)
            changed[k],changed[2] = rows[k][:2]+rows[2][2:],rows[2][:2]+rows[k][2:]
            self.assertEqual(sum(changed[i]!=gold[i] for i in changed),2)
            verdicts.append(int(Counter(changed.values())==Counter(gold.values())))
        self.assertEqual(verdicts,[1,0])

    def test_mount(self):
        values = [r for r in read("signal_reference","coefficients.csv")
                  if (r["system"],r["calibration"])==("3","2")]
        self.assertEqual(len(values),1)
        a,b,c,d,e,f = (float(values[0][k]) for k in ("xy","xz","yx","yz","zx","zy"))
        self.assertGreater(abs(1-d*f-a*(c-d*e)+b*(c*f-e)),0.99)
        # For both guided settings the current calibration cancels the forward
        # solve. Rotation about z preserves x-y length. Only the z rate differs.
        current, tracked = [],[]
        for r in read("signal_reference","traces.csv"):
            if r["motion"]!="cycle":
                continue
            x,y,z = (float(r[k]) for k in ("wx","wy","wz"))
            u = (int(r["ms"])-1800)/400
            spin = 45*math.pi*math.sin(math.pi*u)/0.4 if 0<u<1 else 0
            current.append(math.hypot(x,y,z+spin))
            tracked.append(math.hypot(x,y,z))
        self.assertEqual(len(current),200)
        self.assertAlmostEqual(max(current),353.4291735289,8)
        self.assertAlmostEqual(max(tracked),171.54815814,8)
        self.assertEqual([int((max(p)>200)!=(max(tracked)>200)) for p in (current,tracked)], [1,0])


if __name__=="__main__":
    main()
