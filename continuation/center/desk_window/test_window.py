"""Replay checks against historical rows, a minute-clock comparator and direct identities."""
from collections import defaultdict
import csv
import importlib.util
import itertools
from pathlib import Path
import tempfile
import unittest

import run

ORIGINAL = run.HERE.parent/"capacity"


def rows(name,root=run.HERE):
    with (root/"results"/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def grouped(name,root=run.HERE):
    groups = defaultdict(list)
    for row in rows(name,root):
        groups[row.get("case") or row["setting"]].append(row)
    return groups


def project(rows,fields):
    return [tuple(str(row[k]) for k in fields) for row in rows]


def episode_view(episodes):
    clipped = []
    for r in episodes:
        row = dict(r)
        if int(row["placed"])>2880:
            for k in ("room","placed","clear","depart"):
                row[k] = ""
        for k in ("start","clean","release","post"):
            if row[k] not in (None,"") and int(row[k])>2880:
                row[k] = ""
        clipped.append(row)
    return clipped


def vector(v):
    return tuple(int(v[k]) for k in ("wait_min","late_min","unposted_at48","academic_gap_at48"))


def efficient(r,candidates):
    own = vector(r)
    for candidate in candidates:
        v = vector(candidate)
        if all(x<=y for x,y in zip(v,own)) and v!=own:
            return 0
    return 1


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run.verify()
        cls.pairs = rows("pairs")
        cls.fixed = rows("decisions")
        cls.days = grouped("daily")
        cls.jobs = grouped("office")
        cls.people = grouped("episodes")
        cls.groups = grouped("groups")

    def match(self,key,episodes,jobs,days):
        self.assertEqual(project(self.people[key],list(self.people[key][0])[1:]),
                         project(episode_view(episodes),list(self.people[key][0])[1:]))
        fields = ("day","visit","job","start","end","fee_usd")
        self.assertEqual(project(self.jobs[key],fields),project(jobs,fields))
        fields = set(self.days[key][0])-{"case","desk_start","desk_end"}
        self.assertEqual(project(self.days[key],sorted(fields)),project(days,sorted(fields)))

    def test_all_historical_anchors(self):
        archive = grouped("scenarios",ORIGINAL)
        people,jobs,days = [grouped(k,ORIGINAL) for k in ("episodes","office","daily")]
        current = {r["case"]:r for r in self.fixed}
        seen = set()
        for old,(m,) in archive.items():
            n,h,order,length,outage = old.split("-")
            if length=="0":
                continue
            offset = "0" if order=="first" else str(120-int(length))
            key = "-".join([n,h,length,outage,offset,offset])
            seen.add(key)
            row = current[key]
            for k,prefix in (("wait_min",""),("early_min","E"),("late_min","L")):
                residual = sum(max(0,int(p["placed"])-2880) for p in people[old] if p["visit"].startswith(prefix))
                self.assertEqual(int(row[k]),int(m[k])-residual)
            for k in ("unposted_at48","academic_gap_at48","classes48","spend48_usd"):
                self.assertEqual(row[k],m[k])
            self.assertEqual(row["unplaced24"],m["boarders"])
            self.match(key,people[old],[j for j in jobs[old] if int(j["end"])<=2880],days[old][:2])
        self.assertEqual(len(seen),32)

    def test_minute_dispatch_for_all_pairs(self):
        # Use a separate in-memory instance of the inherited minute implementation.
        spec = importlib.util.spec_from_file_location("capacity_control",ORIGINAL/"run.py")
        legacy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(legacy)
        def roster(day,hour,order,burden,outage):
            desk = hour*60+starts[min(day,1)]
            status = []
            for m in range(1440):
                if desk<=m<desk+burden:
                    status.append("desk")
                elif day==1 and 540<=m<540+outage:
                    status.append("outage")
                elif 720<=m<750:
                    status.append("break")
                elif 480<=m<960 or hour*60<=m<hour*60+120:
                    status.append("available")
                else:
                    status.append("closed")
            return status,desk
        legacy.roster = roster
        for r in self.pairs:
            n,h,length,outage,*starts = map(int,r["case"].split("-"))
            _,e,j,d,_ = legacy.replay(n,h,"first",length,outage)
            self.match(r["case"],e,[v for v in j if v["end"]<=2880],d[:2])

    def test_groups_cash_and_censoring(self):
        for outcome in self.pairs:
            key = outcome["case"]
            n,h,length,outage,x,y = map(int,key.split("-"))
            shared = 0
            for d in self.days[key]:
                day = int(d["day"])
                self.assertEqual(int(d["desk_start"]),h*60+(x,y)[day])
                self.assertEqual(int(d["desk_end"]),int(d["desk_start"])+length)
                self.assertLessEqual(int(d["desk_end"]),min(1260,h*60+120))
                self.assertEqual(sum(int(d[t+"_min"]) for t in
                                     ("idle","desk","post","teach","audit","outage","break")),600)
                self.assertEqual(int(d["outage_min"]),outage*day)
                self.assertEqual(int(d["clean_paid_min"]),960)
                self.assertEqual(int(d["shared_usd"]),16*30+2*20+8*32+2*48+25+90*(day==0))
                shared += int(d["shared_usd"])
            for hour in (24,48):
                at = hour*60
                groups = [g for g in self.groups[key] if int(g["hour"])==hour]
                self.assertEqual(len(groups),3)
                for g in groups:
                    persons = [p for p in self.people[key] if p["visit"].startswith(g["group"][0].upper())]
                    def count(field):
                        return sum(bool(p[field]) and int(p[field])<=at for p in persons)
                    totals = (len(persons)-count("placed"),count("placed")-count("depart"),
                              count("depart")-count("clean"),count("clean")-count("post"),count("post"))
                    self.assertEqual(totals,tuple(int(g[k]) for k in
                                     ("unplaced","active","awaiting_clean","awaiting_post","posted")))
                    delays = [min(at,int(p["placed"] or at))-int(p["arrival"]) for p in persons]
                    self.assertEqual((int(g["wait_min"]),int(g["max_wait_min"])),(sum(delays),max(delays)))
                    actions = [a for a in self.jobs[key] if int(a["end"])<=at and
                               a["visit"].startswith(g["group"][0].upper())]
                    audits = sum(a["job"]=="audit" for a in actions)
                    self.assertEqual(int(g["audit_gap"]),len(persons)-audits)
                    self.assertEqual(int(g["posted_unaudited"]),count("post")-audits)
                    self.assertEqual(int(g["direct_usd"]),5*count("start")+sum(int(a["fee_usd"]) for a in actions))
                def total(k):
                    return sum(int(g[k]) for g in groups)
                self.assertEqual(total("unplaced"),int(outcome["unplaced"+str(hour)]))
                if hour==48:
                    self.assertEqual(total("direct_usd")+shared,int(outcome["spend48_usd"]))
                    self.assertEqual(int(outcome["spend48_usd"]),sum(int(d["spend_usd"]) for d in self.days[key]))
                    for field,source in (("wait_min","wait_min"),("audits48","audits"),
                                         ("unposted_at48","unposted"),("academic_gap_at48","audit_gap")):
                        self.assertEqual(int(outcome[field]),total(source))
                    self.assertEqual(int(outcome["wait_min"]),int(outcome["early_min"])+int(outcome["late_min"]))

    def test_complete_grid_eligibility_and_frontiers(self):
        self.assertEqual(len(self.pairs),592)
        self.assertEqual(len(self.fixed),96)
        groups = defaultdict(list)
        for r in self.pairs:
            axes = tuple(map(int,r["case"].split("-")))
            groups[axes[:4]].append(r)
        self.assertEqual(len(groups),16)
        bounds = rows("bounds")
        self.assertEqual(len(bounds),48)
        for axes,group in groups.items():
            steps = range(0,121-axes[2],15)
            self.assertEqual({(int(r["day1_offset"]),int(r["day2_offset"])) for r in group},
                             set(itertools.product(steps,repeat=2)))
            fixed = [r for r in group if r["day1_offset"]==r["day2_offset"]]
            for r in group:
                timely = int(r["wait_min"])<=600*(axes[0]+4) and r["unplaced48"]=="0"
                audited = int(r["audits48"])>=13
                strict = timely and audited and int(r["late_min"])<=4000 and r["unposted_at48"]=="0"
                self.assertEqual((int(r["both_ok"]),int(r["strict_ok"])),(int(timely and audited),int(strict)))
                self.assertEqual(int(r["frontier_all"]),efficient(r,group))
            for r in fixed:
                exact, = [f for f in self.fixed if f["case"]==r["case"]]
                self.assertEqual(int(exact["frontier_fixed"]),efficient(r,fixed))
                self.assertEqual(exact["offset_min"],r["day1_offset"])
                self.assertTrue(all(exact[k]==r[k] for k in set(exact)&set(r)))
            for scope,selection in (("endpoints",[fixed[0],fixed[-1]]),("fixed",fixed),("pairs",group)):
                row, = [r for r in bounds if tuple(map(int,list(r.values())[:4]))==axes and r["scope"]==scope]
                feasible = [v for v in selection if v["both_ok"]=="1"]
                self.assertEqual((int(row["eligible"]),int(row["strict"])),
                                 (len(feasible),sum(int(v["strict_ok"]) for v in selection)))
                self.assertEqual(row["best_wait"],str(min((int(v["wait_min"]) for v in feasible),default="")))
                self.assertEqual(row["min_wait_if_audited"],str(min((int(v["wait_min"]) for v in selection
                                                                      if v["audit_ok"]=="1"),default="")))
                self.assertEqual(row["max_audits_if_timely"],str(max((int(v["audits48"]) for v in selection
                                                                        if v["wait_ok"]=="1"),default="")))

    def test_ties_and_bad_inputs(self):
        self.assertEqual(run.flags(16,12000,4000,13,0,0)["strict_ok"],1)
        for args in ((16,12001,4000,13,0,0),(16,12000,4001,13,0,0),(16,12000,4000,12,0,0),
                     (16,12000,4000,13,1,1),(16,12000,4000,13,0,1)):
            self.assertEqual(run.flags(*args)["strict_ok"],0)
        self.assertEqual(run.next_clean(855),855)
        self.assertEqual(run.next_clean(856),900)
        self.assertEqual(run.next_clean(1336),1860)
        for x,y in ((-15,0),(0,75),(20,30)):
            with self.assertRaises(ValueError):
                run.replay((9,16,60,120),x,y)

    def test_full_regeneration(self):
        with tempfile.TemporaryDirectory(dir=run.HERE) as tmp:
            fresh = Path(tmp)/"new"
            run.main(fresh)
            self.assertEqual({p.name:p.read_bytes() for p in fresh.glob("*.csv")},
                             {p.name:p.read_bytes() for p in (run.HERE/"results").glob("*.csv")})


if __name__=="__main__":
    unittest.main()
