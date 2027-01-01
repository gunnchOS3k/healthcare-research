"""Offline trace validation and independent minute search for first legal transfers."""
from collections import Counter
import itertools
from pathlib import Path
import tempfile
import unittest

import run


def table(name):
    return run.read(run.HERE/"results"/(name+".csv"))


def exhaustive(finish,recovery,slots,rule,active):
    for minute in range(finish,max(*slots,finish,360)+1):
        eligible = []
        for i,release in enumerate(slots):
            if release>minute:
                continue
            if i==1 and active and rule.startswith("once"):
                continue
            if i==1 and rule.endswith("reserved") and max(240,minute)<min(360,minute+recovery):
                continue
            eligible.append(i)
        if eligible:
            return minute, min(eligible,key=lambda i:i if rule.startswith("once") else (slots[i],i))
    raise AssertionError("No reachable bed")


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run.verify()
        cls.days = run.lists()

    def test_reference_control_inventory(self):
        self.assertEqual(len(self.days),400)
        self.assertEqual(sum(len(v) for v in self.days.values()),1995)
        self.assertEqual([int(r["compared"]) for r in table("controls")],[7200,216,24])
        self.assertTrue(all(int(r["mismatches"])==0 for r in table("controls")))
        base = next(r for r in table("totals") if
                    (r["access"],r["clean_min"],r["buffer"])==("two","10","15"))
        self.assertEqual((base["deferrals"],base["unresolved"],base["overtime"]),("194","118","1199"))

    def test_transfer_search_with_endpoints(self):
        for t,q,first,second,rule,used in itertools.product(
                (160,180,239,240,359,360,415),(1,60,61,130),
                (100,220,280,380,420),(0,179,240,360,401),run.ACCESS,(0,1)):
            released = [first] if rule=="one" else [first,second]
            self.assertEqual(run.choose(t,q,released,rule,used),
                             exhaustive(t,q,released,rule,used))
        self.assertEqual(run.choose(180,60,[300,0],"once_reserved",0),(180,1))
        self.assertEqual(run.choose(180,61,[300,0],"once_reserved",0),(300,0))
        self.assertEqual(run.choose(360,61,[400,0],"once_reserved",0),(360,1))
        self.assertEqual(run.choose(360,61,[400,0],"once_reserved",1),(400,0))
        self.assertEqual(run.choose(180,60,[170,0],"once",0),(180,0))

    def test_every_pair_and_resource_clock(self):
        ledger = table("pairs")
        self.assertEqual(len(ledger),12000)
        seen = set()
        for row in ledger:
            d = 2*int(row["pair"])-1
            clean,buffer,rule = int(row["clean_min"]),int(row["buffer"]),row["access"]
            seen.add((d,clean,buffer,rule))
            visits = self.days[d]+self.days[d+1]
            summary,x,y = run.pair(self.days[d],self.days[d+1],rule,buffer,clean)
            self.assertEqual(summary,{k:int(row[k]) for k in summary})
            earlier = [r["visit"] for r in x if r["status"]!="done"]
            self.assertEqual([r["visit"] for r in y],earlier+[v[0] for v in self.days[d+1]])
            complete = [e["visit"] for e in x+y if e["status"]=="done"]
            deferred = Counter(e["visit"] for e in x+y if e["status"]!="done")
            self.assertEqual(len(complete),len(set(complete)))
            self.assertEqual(len(visits)-len(complete),summary["unresolved"])
            self.assertEqual(len(deferred),summary["distinct_deferred"])
            self.assertEqual(sum(n==2 for n in deferred.values()),summary["repeat_deferrals"])
            self.assertEqual(summary["deferrals"],summary["late"]+summary["cutoff"])
            self.assertEqual(summary["unresolved"],summary["repeat_deferrals"]+summary["second_new_deferrals"])
            self.assertEqual(summary["attempts"],len(visits)+summary["retried"])
            self.assertEqual(summary["cleaning_min"],clean*len(complete))
            overtime = tail = 0
            for current in (x,y):
                ready = used = 0
                release = [0] if rule=="one" else [0,0]
                for pos,e in enumerate(current):
                    t = max(pos*(80+buffer),ready)
                    self.assertEqual(e["candidate"],t)
                    if t>410 or t-pos*(80+buffer)>45:
                        self.assertEqual(e["status"],"cutoff" if t>410 else "late")
                        self.assertEqual((e["clean_min"],e["ready_after"],e["bed"]),(0,ready,""))
                        continue
                    self.assertEqual(e["status"],"done")
                    end = t+e["procedure"]
                    start,i = exhaustive(end,e["recovery"],release,rule,used)
                    self.assertEqual((e["transfer"],e["bed"],e["blocked"]),(start,i+1,start-end))
                    release[i] = start+e["recovery"]
                    self.assertEqual(e["release"],release[i])
                    used += i==1
                    tail += max(0,release[i]-480)-max(0,start-480)
                    ready = start+clean
                    self.assertEqual(e["ready_after"],ready)
                if rule.startswith("once"):
                    self.assertLessEqual(used,1)
                overtime += max(0,ready-480)
            self.assertEqual((overtime,tail),(summary["overtime"],summary["recovery_tail_min"]))
        self.assertEqual(len(seen),12000)

    def test_cleaning_and_cutoff_hand_checks(self):
        six = [(str(i),62,1) for i in range(6)]
        stats,e = run.simulate(six,"one",2,10)
        self.assertEqual((e[-1]["candidate"],stats["overtime"],stats["cleaning_min"]),(410,2,60))
        self.assertEqual(run.simulate(six,"one",3,10)[0]["cutoff"],1)
        for duration,delay in ((115,"done"),(116,"late")):
            _,path = run.simulate([("a",duration,1),("b",60,1)],"two",0,10)
            self.assertEqual(path[1]["status"], delay)
        with self.assertRaises(ValueError):
            run.simulate([("a",1,2),("a",1,2)],"one",15,10)
        with self.assertRaises(ValueError):
            run.simulate(six,"one",15,0)
        with self.assertRaises(ValueError):
            run.pair(six,six,"two",15,10)

    def test_paired_contrasts_and_rankings(self):
        totals = table("totals")
        self.assertEqual(len(totals),60)
        paired = {}
        for r in table("pairs"):
            key = (r["clean_min"],r["buffer"],r["access"])
            paired.setdefault(key,[]).append(r)
        for r in totals:
            key = (r["clean_min"],r["buffer"],r["access"])
            subset = paired[key]
            for field in set(subset[0])-{"clean_min","buffer","access","pair"}:
                self.assertEqual(int(r[field]),sum(int(s[field]) for s in subset))
            self.assertEqual(int(r["loss"]),int(r["overtime"])+60*int(r["deferrals"]))
        for r in table("differences"):
            key = (r["clean_min"],r["buffer"])
            a,b = paired[key+(r["comparator"],)],paired[key+(r["access"],)]
            deltas = [int(y["unresolved"])-int(x["unresolved"]) for x,y in zip(a,b)]
            self.assertEqual(sum(deltas),int(r["unresolved"]))
            self.assertEqual([sum(d<0 for d in deltas),deltas.count(0),sum(d>0 for d in deltas)],
                             [int(r[k]) for k in ("fewer","same","more")])
        for row in table("choices"):
            group = [other for other in totals if (other["access"],other["clean_min"])==
                     (row["access"],row["clean_min"])]
            columns = (("unresolved","overtime","buffer") if row["objective"]=="unresolved" else
                       ("loss","unresolved","buffer"))
            self.assertEqual(row["buffer"],sorted(group,key=lambda v:tuple(int(v[k]) for k in columns))[0]["buffer"])

    def test_replay(self):
        with tempfile.TemporaryDirectory(dir=run.HERE) as tmp:
            destination = Path(tmp)/"new"
            run.main(destination)
            self.assertEqual({p.name:p.read_bytes() for p in destination.glob("*.csv")},
                             {p.name:p.read_bytes() for p in (run.HERE/"results").glob("*.csv")})


if __name__=="__main__":
    unittest.main()
