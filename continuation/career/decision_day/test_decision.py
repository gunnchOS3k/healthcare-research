"""Independent schedules, ledger reconciliation, disclosure and rebuild tests."""
import csv
import io
from itertools import product
from pathlib import Path
import re
import tempfile
import unittest
from zipfile import ZipFile

import run

OUT=run.ROOT/"results"


def csvrows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def masks(deadline):
    # Every way to label each five-minute slot, then enforce contiguity.
    valid=[]
    for slots in product("-DRP",repeat=6):
        starts=[]
        for task in "DRP":
            locations=[5*i for i,x in enumerate(slots) if x==task]
            if not locations:
                continue
            if len(locations)!=2 or locations[1]!=locations[0]+5:
                break
            if task=="P" and locations[0]<5:
                break
            if locations[1]+5>{"P":deadline,"D":15,"R":20}[task]:
                break
            starts.append((locations[0],task))
        else:
            valid.append(tuple(sorted(starts)))
    return sorted(valid)


def resolve(options,policies,line,width,price):
    # Independent evaluation on published policy means. The exact inputs are
    # discrete and no comparison sits within rounding error of the cutoffs.
    feasible=[]
    for work in options:
        done={v for _,v in work}
        effective=line+(103 if "R" in done else 0)
        funding=(18800 if "P" in done else 13200)-price
        for plan in ("base","cart","relief","hold"):
            if plan=="relief" and "D" not in done:
                continue
            wait=cost=0
            if plan!="hold":
                r=policies[(0,plan,width if plan=="cart" else 45)]
                wait=float(r["mean_min"])
                cost=float(r["mean_usd"])
                if int(r["miss"]) or wait>45 or int(r["max_advance"])>effective:
                    continue
            priority=2*(int(plan!="hold")+int(funding>=0))+int(plan!="hold")
            feasible.append((priority,wait,cost,plan,len(work),max(funding,0),work,funding,effective))
    best=[x for x in feasible if x[0]==max(r[0] for r in feasible)]
    near=[x for x in best if x[1]<=min(r[1] for r in best)+15]
    for criterion in (lambda x:x[2],lambda x:x[1],lambda x:x[3],lambda x:x[4],lambda x:-x[5],lambda x:x[6]):
        target=min(criterion(r) for r in near)
        near=[r for r in near if criterion(r)==target]
    return near[0]


class Decision(unittest.TestCase):
    def test_slots_and_deadline(self):
        for due,n in ((15,8),(20,11)):
            self.assertEqual(sorted(run.schedules(due)),masks(due))
            self.assertEqual(len(masks(due)),n)
        together=((0,"D"),(10,"P"))
        self.assertNotIn(together,masks(19))
        self.assertIn(together,masks(20))
        with self.assertRaises(ValueError):
            list(run.schedules(22))

    def test_aggregate_and_sources(self):
        run.verify()
        a,b=run.intake()
        for row in csvrows(run.CENTER/"policies.csv"):
            z=b if int(row["start"]) else a
            minute,cost,advance,late=z[row["gate"],row["plan"],int(row["width"])]
            self.assertAlmostEqual(minute/(30*256),float(row["mean_min"]),places=7)
            self.assertEqual(cost/256,float(row["mean_usd"]))
            self.assertEqual((advance,late),(int(row["max_advance"]),int(row["miss"])))
        cash=run.workforce()
        self.assertEqual({k:run.cost(v) for k,v in cash.items()},
                         {"baseline":66100,"stay":45500,"reuse":47300,"restart":52900})
        observed=[r for r in csvrows(run.WORK/"G14.csv") if tuple(r.values())[:8]==("B","A","D","6","40","40","16000","52")]
        self.assertEqual(len(observed),3)
        for row in observed:
            self.assertEqual(int(row["spend_usd"]),run.cost(cash[row["policy"]]))
            self.assertEqual(int(row["net_usd"]),66100-int(row["spend_usd"])-16000)
        # The original center rank rule lacks the case's additional hard cap.
        paid=[r for r in csvrows(run.CENTER/"choices.csv") if r["gate"]=="linked" and r["width"]=="30" and r["reserve"]=="4403"]
        self.assertEqual([r["choice"] for r in paid],["base"])

    def test_margins(self):
        data=csvrows(run.COHORT)
        values=[]
        n=[int(r["staff"]) for r in data]
        exits=[int(r["voluntary_exits_90d"]) for r in data]
        for x in range(11):
            moved=[10-x,x,x,10-x]
            rates=[(a+b)/k for a,b,k in zip(exits,moved,n)]
            values.append(75*(rates[1]-rates[0])+25*(rates[3]-rates[2]))
        row=next(r for r in csvrows(run.WORK/"A04.csv") if tuple(r.values())[:3]==("10","10","75"))
        self.assertAlmostEqual(min(values),float(row["job_min_pp"]))
        self.assertAlmostEqual(max(values),float(row["job_max_pp"]))

    def test_all_decisions(self):
        policies={(int(r["start"]),r["plan"],int(r["width"])):r for r in csvrows(run.CENTER/"policies.csv") if r["gate"]=="linked"}
        calendars={due:masks(due) for due in (15,20)}
        decisions=csvrows(OUT/"grid.csv")
        self.assertEqual(len({tuple(r.values())[:4] for r in decisions}),480)
        for r in decisions:
            line,width,due,price=map(int,tuple(r.values())[:4])
            priority,wait,expense,plan,n,_,work,net,effective=resolve(calendars[due],policies,line,width,price)
            self.assertEqual(r["schedule"]," ".join(f"{k}@{t}" for t,k in work) or "none")
            self.assertEqual([int(r[k]) for k in ("analyst_min","effective_line","proposal_net_usd","workforce_funded","approved")],
                             [n*10,effective,net,int(net>=0),priority//2])
            self.assertEqual(r["intake"],plan)
            self.assertEqual(r["workforce_branch"],"reuse" if any(k=="P" for t,k in work) else "restart")
            if plan=="hold":
                self.assertEqual(list(r.values())[15:],[""]*5)
                self.assertEqual(list(r.values())[8:11],[""]*3)
                continue
            for start,prefix in ((0,"train"),(256,"check")):
                source=policies[start,plan,width if plan=="cart" else 45]
                self.assertEqual(r[prefix+"_wait_min"],source["mean_min"])
                self.assertEqual(r[prefix+"_expense_usd"],source["mean_usd"])
                self.assertEqual(r[prefix+"_advance"],source["max_advance"])
            self.assertEqual(r["check_late"],source["miss"])
            self.assertEqual(int(r["check_passed"]),int(int(source["max_advance"])<=effective
                                  and float(source["mean_min"])<=45 and int(source["miss"])==0))

    def test_cannot_reselect_on_evaluation(self):
        a,b=run.intake()
        cash=run.workforce()
        planned=run.study(a,b,cash)
        broken={k:(999999,1,999999,256) for k in b}
        after=run.study(a,broken,cash)
        self.assertTrue(any(planned[k]!=after[k] for k in planned))
        self.assertEqual({k:r[:15] for k,r in planned.items()},{k:r[:15] for k,r in after.items()})
        # Force a miss on relief, then test exact and over-limit cart means.
        a["linked","relief",45]=(0,0,0,1)
        a["linked","cart",30]=(45*30*256,0,4787,0)
        self.assertEqual(run.choose(a,cash,4787,30,15,16000)[3],"cart")
        a["linked","cart",30]=(45*30*256+1,0,4787,0)
        self.assertEqual(run.choose(a,cash,4787,30,15,16000)[3],"hold")

    def test_learner_archive_and_bytes(self):
        with tempfile.TemporaryDirectory(dir=run.ROOT) as tmp:
            path=Path(tmp)/"fresh"
            run.run(path)
            dump=lambda p:{f.name:f.read_bytes() for f in p.iterdir()}
            self.assertEqual(dump(path),dump(OUT))
        with ZipFile(OUT/"Decision-day.zip") as z:
            official={"START.md","02.md","03.md","04.md","Log.md","Board.md",
                      "Intake.csv","Workforce.csv","Margins.csv","04-check.csv"}
            self.assertEqual(set(z.namelist()),official)
            self.assertIsNone(z.testzip())
            for entry in z.infolist():
                self.assertFalse(entry.comment or entry.extra)
                content=z.read(entry.filename).decode()
                if entry.filename.endswith(".md"):
                    for link in re.findall(r"\]\((.*?)\)",content):
                        self.assertIn(link,official)
                    self.assertNotRegex(content,r"\$2,800|6,165|−6 to|D@0|P@5|answers.md|https?://")
                else:
                    fields=set(csv.DictReader(io.StringIO(content)).fieldnames)
                    self.assertFalse(fields & {"schedule","net_usd","approved","choice","pass","workforce_funded"})
            self.assertEqual(z.read("Margins.csv"),run.COHORT.read_bytes())


if __name__=="__main__":
    unittest.main()
