"""Derive every feasible roster from the archived student inputs only, then check the key."""
import csv
import io
from pathlib import Path
import tempfile
import unittest
import zipfile
import build

ARCHIVE = build.HERE / "Committee-practice.zip"


def read(z, name):
    return list(csv.DictReader(io.StringIO(z.read(name).decode())))


def at(raw):
    h, m = raw.split(":")
    return int(h)*60 + int(m)


def account(days, groups):
    def jobs(d, task, length):
        n, remainder = divmod(int(d[task+"_min"]), length)
        if remainder or n < 0:
            raise ValueError("fractional job")
        return n
    days = sorted(days,key=lambda d:int(d["day"]))
    if [int(d["day"]) for d in days] != list(range(1,len(days)+1)):
        raise ValueError("incomplete day path")
    pay = 16*30 + 2*20 + 8*32 + 2*48 + 25
    costs = [pay + (90 if d["day"]=="1" else 0) + jobs(d,"cleaning",45)*5 +
             jobs(d,"teach",60)*40 + jobs(d,"audit",30)*8 for d in days]
    posts = sum(jobs(d,"post",15) for d in days)
    if posts != 28 or sum(jobs(d, "cleaning", 45) for d in days) != 28:
        raise ValueError("incomplete cohort")
    valid = all(960 <= at(d["desk_start"]) and at(d["desk_end"]) <= 1260 and
                at(d["desk_end"])-at(d["desk_start"]) == 30 for d in days)
    wait = {r["group"]:int(r["wait_min"]) for r in groups}
    sizes = {r["group"]:int(r["requests"]) for r in groups}
    if sizes != {"early":16,"late":4}:
        raise ValueError("wrong queue denominator")
    return dict(days=len(days), posts48=sum(jobs(d,"post",15) for d in days[:2]),
                audits48=sum(jobs(d,"audit",30) for d in days[:2]),
                gap=28-sum(jobs(d,"audit",30) for d in days), spend48=sum(costs[:2]),
                cost=sum(costs), draw=max(0,sum(costs)-1800), settled=1800+100*posts-sum(costs),
                wait=sum(wait.values()), early=wait["early"], late=wait["late"], slot=valid)


def round_data(label):
    with zipfile.ZipFile(ARCHIVE) as z:
        work = read(z, label+"_days.csv")
        groups = read(z, label+"_queues.csv")
    return {p:account([d for d in work if d["roster"] == p],
                      [g for g in groups if g["roster"] == p]) for p in "ABCD"}


def eligible(rows, authority=1450, reserve=0, floor=13):
    return sorted([p for p,r in rows.items() if r["slot"] and r["draw"] <= authority-reserve
                   and r["audits48"] >= floor], key=lambda p:(rows[p]["wait"], rows[p]["draw"]))


class Check(unittest.TestCase):
    def test_alternatives_and_tight_bounds(self):
        opening, update = round_data("opening"), round_data("change")
        self.assertEqual(eligible(opening), ["D","C"])
        self.assertEqual(eligible(opening,1465), ["D","C","B","A"])
        self.assertEqual(eligible(opening,1465,floor=17), ["B"])
        self.assertEqual(eligible(update), ["B"])
        self.assertEqual(eligible(update,reserve=10), [])
        self.assertEqual(eligible(update,1451,10), ["B"])
        self.assertEqual(eligible(update,1450,10,12), ["A"])
        self.assertEqual(eligible(update,1450,10,9), ["D","C","A"])
        self.assertEqual(eligible(update,1450,10,10), ["A"])
        self.assertEqual(eligible(update,1441), ["B"])
        self.assertEqual(eligible(update,1440), [])

    def test_qc_for_slots_units_and_denominators(self):
        with zipfile.ZipFile(ARCHIVE) as z:
            days = [d for d in read(z, "opening_days.csv") if d["roster"]=="D"]
            queues = [d for d in read(z, "opening_queues.csv") if d["roster"]=="D"]
        self.assertTrue(account(days,queues)["slot"])
        for start, end in (("20:31","21:01"),("20:30","20:59"),("15:59","16:29")):
            data = [dict(days[0],desk_start=start,desk_end=end),days[1]]
            self.assertFalse(eligible({"D":account(data,queues)}))
        with self.assertRaisesRegex(ValueError, "fractional"):
            account([days[0],dict(days[1],audit_min="239")],queues)
        with self.assertRaisesRegex(ValueError, "denominator"):
            account(days,[queues[0],dict(queues[1],requests="5")])
        with self.assertRaisesRegex(ValueError, "incomplete day"):
            account([days[1]],queues)

    def test_manual_key_against_kit_and_simulation(self):
        guide = (build.HERE/"key.md").read_text()
        lines = [line for line in guide.splitlines() if line.startswith(("| A |","| B |","| C |","| D |"))]
        self.assertEqual(len(lines),8)
        source = {r["setting"]:r for r in build.records("scenarios")}
        for label, outage in (("opening",0),("change",120)):
            rows = round_data(label)
            for plan,r in rows.items():
                answer = lines.pop(0)
                self.assertEqual(answer.split("|")[1].strip(),plan)
                values = [int(v.strip().replace("$","").replace(",","")) for v in answer.split("|")[2:-2]]
                self.assertEqual(values, [r["days"],r["posts48"],r["audits48"],28-r["audits48"],r["gap"],
                                          r["spend48"],r["cost"],r["draw"],r["wait"]])
                self.assertEqual(answer.split("|")[-2].strip(), "Yes" if plan in eligible(rows) else "No")
                check = source[build.PLANS[plan]+"-"+str(outage)]
                pairs = {"days":"days", "spend48":"spend48_usd", "cost":"spend_usd", "draw":"bridge_usd",
                         "wait":"wait_min","settled":"settled_usd","early":"early_min","late":"late_min"}
                for a,b in pairs.items():
                    self.assertEqual(r[a], int(check[b]))
                self.assertEqual(r["posts48"], 28-int(check["unposted_at48"]))
                self.assertEqual(r["audits48"], 28-int(check["academic_gap_at48"]))
                self.assertEqual(r["gap"], 28-int(check["audits"]))
                self.assertTrue(r["slot"])

    def test_price_and_distribution(self):
        x, y = round_data("opening"), round_data("change")
        self.assertEqual(x["C"]["wait"]-x["D"]["wait"],180)
        self.assertEqual(x["D"]["settled"],2392)
        self.assertEqual(y["B"]["settled"],1359)
        delta = {k:y["B"][k]-y["D"][k] for k in ("early","late","wait","cost","spend48")}
        self.assertEqual((delta["early"]/16,delta["late"]/4), (215.625,240))
        self.assertEqual((delta["wait"],delta["cost"],delta["spend48"]), (4410,1065,27))

    def test_standalone_allowlist_and_repeatable_zip(self):
        expected = {"START.md","CHANGE.md","RESERVE.md","opening_days.csv","opening_queues.csv",
                    "change_days.csv","change_queues.csv"}
        with zipfile.ZipFile(ARCHIVE) as z:
            self.assertEqual(z.namelist(), sorted(expected))
            self.assertFalse(z.comment)
            self.assertIsNone(z.testzip())
            for member in z.infolist():
                self.assertEqual(member.date_time, (1980,1,1,0,0,0))
                self.assertFalse(member.extra or member.comment)
                content = z.read(member).decode()
                self.assertNotIn("](", content)
                self.assertNotIn("://", content)
                self.assertNotIn("\x00", content)
                if member.filename.endswith(".md"):
                    self.assertEqual(content,(build.HERE/"case"/member.filename).read_text())
                elif member.filename.endswith("_days.csv"):
                    self.assertEqual(content.splitlines()[0],
                                     "roster,day,desk_start,desk_end,cleaning_min,post_min,audit_min,teach_min")
                    self.assertEqual(len(content.splitlines()),11)
                else:
                    self.assertEqual(content.splitlines()[0],"roster,group,requests,wait_min")
                    self.assertEqual(len(content.splitlines()),9)
        with tempfile.TemporaryDirectory(dir=build.HERE) as tmp:
            rebuilt = Path(tmp)/"fresh.zip"
            rebuilt.write_bytes(build.make_zip())
            self.assertEqual(rebuilt.read_bytes(), ARCHIVE.read_bytes())
            self.assertEqual(rebuilt.read_bytes(), build.make_zip())


if __name__ == "__main__":
    unittest.main()
