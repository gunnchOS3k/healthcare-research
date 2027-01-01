"""Independent checks. Run with python3 -B -m unittest -v from this directory."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from zipfile import ZipFile

import run
import practice

BASE = Path(__file__).parent.resolve()
OUT = BASE/"results"
PILOT = BASE.parents[1]/"contracts"


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def table(name):
    return rows(OUT/(name+".csv"))


def grouped(name):
    groups = defaultdict(list)
    for row in table(name):
        groups[tuple(row.values())[:5]].append(row)
    return groups


class Cases(unittest.TestCase):

    def test_portable_inputs(self):
        with tempfile.TemporaryDirectory(dir=BASE) as tmp:
            kit = Path(tmp)/"kit.zip"
            practice.make(kit)
            self.assertEqual(kit.read_bytes(),(BASE/"Practice.zip").read_bytes())
            with ZipFile(kit) as z:
                names = {"design.md","lesson.md"}
                for key in ("VC-03","VC-04","VC-05"):
                    for source in (PILOT/key/"inputs").glob("*.csv"):
                        name = source.relative_to(PILOT).as_posix()
                        self.assertEqual(z.read(name),source.read_bytes())
                        self.assertIn("("+name+")",z.read("lesson.md").decode())
                        names.add(name)
                self.assertEqual(names,set(z.namelist()))

    def test_pilot_and_reconstruction(self):
        checks = table("controls")
        self.assertEqual([int(r["records"]) for r in checks],[24,240,468,24,480,36,212])
        self.assertTrue(all(r["differences"]=="0" for r in checks))
        with tempfile.TemporaryDirectory(dir=BASE) as tmp:
            replay = Path(tmp)/"new"
            run.main(replay)
            self.assertEqual(sorted(f.name for f in OUT.iterdir()),sorted(f.name for f in replay.iterdir()))
            for f in OUT.iterdir():
                self.assertEqual(f.read_bytes(),(replay/f.name).read_bytes(),f.name)

    def test_queue_calendar_and_order(self):
        files = rows(PILOT/"VC-03/inputs/requests.csv")
        fields = ["owner","attachment","contact"]
        times = [2,4,3]
        cases,checks,settings = grouped("delay_audit"),grouped("field_checks"),grouped("VC-03")
        self.assertEqual(len(settings),144)
        self.assertEqual(set(cases),set(settings))
        self.assertEqual(set(checks),set(settings))
        scores = defaultdict(list)
        for key,(summary,) in settings.items():
            mode,lag,slots,days,prevent = key
            # Independent daily scan of fields in open cases. No priority queue.
            missing = {r["case"]:[i for i,f in enumerate(fields) if r[f]=="0" and f!=prevent] for r in files}
            active = {(c,i):(2,2+int(lag)) for c,lst in missing.items()
                      for i in (lst[:1] if mode=="serial" else lst)}
            observed = []
            for day in range(3,366):
                if not active:
                    break
                if days=="5" and day%7 in (5,6):
                    continue
                due_now = sorted((due,c,i) for (c,i),(start,due) in active.items() if due<=day)
                for due,c,i in due_now[:int(slots)]:
                    start,_ = active.pop((c,i))
                    done = day-start>=times[i]
                    observed.append((c,fields[i],start,start+times[i],due,day,day-due,int(done)))
                    if not done:
                        active[c,i] = (start,day+int(lag))
                    elif mode=="serial":
                        missing[c].remove(i)
                        if missing[c]:
                            active[c,missing[c][0]] = (day,day+int(lag))
            self.assertFalse(active)
            self.assertEqual([tuple(map(str,e)) for e in observed],
                             [tuple(r.values())[5:] for r in checks[key]])
            totals = {"paper":0,"portal":0}
            rounds = 0
            self.assertEqual(len(cases[key]),10)
            for r,out in zip(files,cases[key]):
                events = [v for v in observed if v[0]==r["case"]]
                when = {v[5] for v in events}
                end = max(when,default=2)
                totals[r["channel"]]+=end
                rounds +=len(when)
                expected = (r["case"],r["channel"],end,len(events),len(when),sum(v[6] for v in events))
                self.assertEqual(tuple(out.values())[5:],tuple(map(str,expected)))
            no_change, = settings[key[:4]+("none",)]
            elapsed = sum(totals.values())
            self.assertEqual([int(v) for v in list(summary.values())[5:-1]],
                             [elapsed,int(no_change["elapsed_case_days"])-elapsed,len(observed),
                              rounds,totals["paper"],totals["portal"],observed[-1][5],sum(v[6] for v in observed)])
            if prevent!="none":
                scores[key[:4]].append((elapsed,observed[-1][5],len(observed),fields.index(prevent),summary["preferred"]))
        for choices in scores.values():
            self.assertEqual([r[-1] for r in sorted(choices)],["1","0","0"])

    def test_no_slot_and_completed_intake(self):
        clean = dict(case="A",owner="1",attachment="1",contact="1",channel="paper")
        steps = dict(owner=2,attachment=4,contact=3)
        cases,events = run.route([clean],steps,"serial",1,"none",1,5)
        self.assertEqual((cases[0]["end_day"],events),(2,[]))
        with self.assertRaises(ValueError):
            run.route([clean],steps,"serial",1,"none",0,5)
        with self.assertRaises(ValueError):
            run.route([clean,clean],steps,"serial",1,"none",1,5)

    def test_all_loss_shares(self):
        losses = rows(PILOT/"VC-04/inputs/losses.csv")
        ledger,settings = grouped("loss_ledger"),grouped("VC-04")
        self.assertEqual(len(settings),240)
        self.assertEqual(set(settings),set(ledger))
        for key,(summary,) in settings.items():
            lo,middle,tail,limit,credit = key
            lo,middle,tail,credit = map(int,(lo,middle,tail,credit))
            # Build the provider's uncapped liability directly, in cents.
            def uncapped(x):
                if x<lo:
                    return x*100
                if x<150000:
                    return lo*100+(x-lo)*middle
                return lo*100+(150000-lo)*middle+(x-150000)*tail

            def gross(x):
                return max(uncapped(x),100*(x-int(limit))) if limit!="none" else uncapped(x)

            self.assertEqual(len(ledger[key]),20)
            p,i,shift = [],[],[]
            hits = 0
            for loss,row in zip(losses,ledger[key]):
                self.assertEqual(row["scenario"],loss["scenario"])
                x = int(loss["excess_usd"])
                self.assertEqual(x,int(row["excess_usd"]))
                provider = F(gross(x),100)
                p.append(provider-credit)
                i.append(x-p[-1])
                shift.append(provider-F(uncapped(x),100))
                nxt = gross(x+1)-gross(x)
                ex = int(limit!="none" and provider+int(limit)==x)
                hits +=ex
                self.assertEqual([F(v) for v in list(row.values())[7:]],
                                 [provider,x-provider,p[-1],i[-1],shift[-1],nxt,100-nxt,ex])
            self.assertEqual([F(v) for v in list(summary.values())[5:]],
                             [sum(p)/20,sorted(p,reverse=True)[2],sum(i)/20,max(p),max(i),hits,
                              sum(v>credit for v in shift),sum(shift)/20,max(shift)])

    def test_exact_and_partial_exhaustion(self):
        s = lambda x,cap:run.split(x,90000,150000,20,0,cap,0)
        self.assertEqual([s(x,None)["provider_next_pct"] for x in (89999,90000,149999,150000)],
                         [100,20,20,0])
        self.assertEqual((s(150000,48000)["shifted_usd"],s(150000,48000)["provider_next_pct"]),(0,100))
        self.assertEqual(s(90001,1)["provider_next_pct"],80)
        self.assertEqual(run.split(0,1,2,20,0,1,5000)["provider_usd"],-5000)
        with self.assertRaises(ValueError):
            run.split(2,10,10,20,0,None,0)

    def test_backward_discount(self):
        patterns = {"short":(1,2,3),"delayed":(3,4,5),"full":(1,2,3,4,5),"none":()}
        books,adjacent,settings = grouped("discounted_ledger"),grouped("threshold_checks"),grouped("VC-05")
        self.assertEqual(len(settings),216)
        self.assertEqual(set(settings),set(books))
        self.assertEqual(set(settings),set(adjacent))
        for key,(summary,) in settings.items():
            years = patterns[key[0]]
            rate,pct,cost,lag = map(int,key[1:])
            expenses,receipts = [20000]+[0]*6,[0]*7
            for y in years:
                expenses[y-1]+=cost
                receipts[y+lag]+=pct
            self.assertEqual(len(books[key]),7)
            for t,event in enumerate(books[key]):
                self.assertEqual((int(event["time"]),int(event["expense_usd"]),F(event["receipt_unit"]),
                                  F(event["receipt_at_cap_usd"])),(t,expenses[t],receipts[t],80*receipts[t]))
                for field,raw in (("expense_pv",expenses[t]),("receipt_pv_unit",receipts[t])):
                    self.assertLessEqual(abs(F(event[field])-raw*F(100,100+rate)**t),F(1,10**8))

            def net(n,h):
                balance = F(0)
                for t in reversed(range(h+1)):
                    balance = n*receipts[t]-expenses[t]+balance*100/(100+rate)
                return balance

            for h,nfield,flag in ((5,"annual_needed","within_limit"),(6,"all_receipts_needed","all_receipts_feasible")):
                n = int(summary[nfield])
                if n<0:
                    self.assertEqual((n,sum(receipts[:h+1])),(-1,0))
                else:
                    self.assertLess(net(n-1,h),0)
                    self.assertGreaterEqual(net(n,h),0)
                self.assertEqual(int(summary[flag]),int(net(80,h)>=0))
            n = int(summary["annual_needed"])
            self.assertEqual(int(summary["total_needed"]),n*len(years) if n>=0 else -1)
            for field,value in (("net_at_40_usd",net(40,5)),("net_at_cap_usd",net(80,5)),
                                ("expense_pv_usd",-net(0,5)),("after_cutoff_pv_at_cap_usd",net(80,6)-net(80,5))):
                self.assertLessEqual(abs(value-F(summary[field])),F(1,200))
            for row in adjacent[key]:
                count = int(row["annual"])
                self.assertEqual(int(row["covered"]),int(net(count,5)>=0))
                self.assertEqual(int(row["within_capacity"]),int(count<=80))
                self.assertLessEqual(abs(net(count,5)-F(row["net_usd"])),F(1,200))

    def test_curve_dimensions(self):
        for file,count in (("risk.svg",20),("break_even.svg",81)):
            root = ET.parse(OUT/file).getroot()
            lines = root.findall(".//{http://www.w3.org/2000/svg}polyline")
            self.assertEqual(len(lines),3)
            for line in lines:
                points = [tuple(map(float,p.split(","))) for p in line.get("points").split()]
                self.assertEqual(len(points),count)
                self.assertEqual((points[0][0],points[-1][0]),(106,918))
                self.assertTrue(all(141<=y<=463 for x,y in points))
                self.assertTrue(all(x2>x1 and y2<=y1 for (x1,y1),(x2,y2) in zip(points,points[1:])))


if __name__=="__main__":
    unittest.main()
