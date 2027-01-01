"""Check the two unrelated exercises using direct queue filters and cash-flow recursion."""
from collections import defaultdict
import csv
from decimal import Decimal as D, ROUND_HALF_UP
import itertools
from pathlib import Path
import tempfile
import unittest

import run


def table(name):
    with (run.HERE/"results"/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def groups(name,n):
    out = defaultdict(list)
    for r in table(name):
        out[tuple(list(r.values())[:n])].append(r)
    return out


def discounted(bid,term,maintenance,failures,unit):
    # End-of-year amounts folded backward. At a term boundary both an exit
    # and the next setup fall on the same clock instant.
    price = D(0)
    for year in reversed(range(1,11)):
        price += bid["annual_usd"]+maintenance*bid["maintenance_usd"]+unit*failures
        if year%term==0:
            price += bid["exit_usd"]
        price /= D("1.05")
        if (year-1)%term==0:
            price += bid["start_usd"]
    return price


def rounded(value,unit="0.01"):
    return str(value.quantize(D(unit),rounding=ROUND_HALF_UP))


class Check(unittest.TestCase):
    def test_both_archived_controls_and_byte_replay(self):
        self.assertEqual([(int(r["records"]),int(r["differences"])) for r in table("controls")],
                         [(16,0),(192,0),(60,0),(240,0)])
        with tempfile.TemporaryDirectory(dir=run.HERE) as directory:
            temp = Path(directory)/"new"
            run.main(temp)
            self.assertEqual({p.name:p.read_bytes() for p in temp.glob("*.csv")},
                             {p.name:p.read_bytes() for p in (run.HERE/"results").glob("*.csv")})

    def test_independent_clinic_and_closures(self):
        source = run.read(run.HS/"HS-02/inputs/appointments.csv")
        by_week = defaultdict(list)
        for row in source:
            by_week[int(row["week"])].append(row)
        cases,ledger,stress = table("HS-02"),groups("clinic_months",4),groups("clinic_closures",4)
        self.assertEqual((len(cases),len(ledger),len(stress)),(100,100,100))
        for r in cases:
            key = tuple(list(r.values())[:4])
            rate,fee,refill,limit = map(int,key)
            counts = []
            for w in range(1,53):
                week = by_week[w]
                qualified = [k["request"] for k in week if int(k["switch"])][:limit]
                chosen = [k for k in week if not int(k["switch"]) or k["request"] in qualified][:30]
                moved = sum(int(k["switch"]) for k in chosen)
                restored = min(refill,sum(int(k["can_refill"]) for k in chosen))
                attended = sum(int(k["attend"]) for k in chosen)
                counts.append((int(week[0]["month"]),len(chosen),attended,moved,restored))
            annual = []
            for m in range(1,13):
                _,n,a,s,b = map(sum,zip(*(c for c in counts if c[0]==m)))
                total = (n,a,s,b,s-b,n-a,a-s+b,a*(rate-30)-(s-b)*40-fee)
                monthly = ledger[key][m-1]
                self.assertEqual(total,tuple(int(monthly[k]) for k in run.VISITS))
                annual.append(total)
            self.assertEqual(tuple(map(sum,zip(*annual))),tuple(int(r[k]) for k in run.VISITS))
            self.assertEqual(len(stress[key]),52)
            net,need = [],[]
            for d in stress[key]:
                month,n,a,s,b = counts[int(d["week"])-1]
                cash = [t[-1] for t in annual]
                cash[month-1] -= a*(rate-30)
                net.append(sum(cash))
                need.append(-min(sum(cash[:m]) for m in range(13)))
                self.assertEqual((n,a,net[-1],need[-1]),tuple(int(d[k]) for k in
                                  ("cancelled_bookings","removed_attendances","margin_usd","cash_need_usd")))
                self.assertEqual(int(d["net_visits"]),int(r["added_visits"])-a)
            self.assertEqual((min(net),max(need)),(int(r["worst_margin_usd"]),int(r["max_cash_need_usd"])))
            self.assertEqual(int(r["eligible"]),int(min(net)>=0 and int(r["day_lost"])<=52))
            served = int(r["attended"])-max(t[2] for t in counts)
            available = (int(r["min_receipt_usd"])-30)*served-12*fee-40*int(r["day_lost"])
            self.assertTrue(0<=available<served)

    def test_ranking_and_bad_inputs(self):
        choices = groups("HS-02",3)
        for row in table("clinic_choices"):
            pool = choices[tuple(list(row.values())[:3])]
            eligible = [r for r in pool if r["eligible"]=="1"]
            self.assertEqual(len(eligible),int(row["feasible"]))
            if eligible:
                best = max(eligible,key=lambda r:(int(r["worst_added_visits"]),-int(r["day_lost"]),
                                                  int(r["worst_margin_usd"]),-int(r["switch_cap"])))
                self.assertEqual(best["switch_cap"],row["choice"])
                self.assertEqual([r for r in pool if r["selected"]=="1"],[best])
            else:
                self.assertEqual(row["choice"],"hold")
        trial = [(1,0,0),(1,1,1)]+[(0,1,0)]*40
        self.assertEqual(run.book(trial,1),[(1,0,0)]+[(0,1,0)]*29)
        records = run.read(run.HS/"HS-02/inputs/appointments.csv")
        bad = [dict(records[0],switch="0",can_refill="1")]+records[1:]
        for invalid in (bad,records+[records[0]],records[1:]):
            with self.assertRaises(ValueError):
                run.queues(invalid)

    def test_vendor_gates_and_independent_costs(self):
        _,bids,_ = run.source()
        ledger = groups("vendor_ledger",6)
        self.assertEqual(len(ledger),216)
        for row in table("DH-02"):
            keys = tuple(list(row.values())[:6])
            age,term,mult,volume,cap,unit = keys
            age,term,volume,cap,unit = map(int,(age,term,volume,cap,unit))
            allowed = {"A":age>=90,"B":age>=45,"C":False,"D":False}
            self.assertEqual(int(row["documented"]),sum(allowed.values()))
            eligible = {}
            prices = {}
            for item in ledger[keys]:
                k = item["bid"]
                failures = {"A":6,"B":2,"C":0,"D":3}[k]*volume//20
                self.assertEqual((int(item["failures_year"]),int(item["annual_shortfall"])),
                                 (failures,max(0,failures-cap)))
                prices[k] = discounted(bids[k],term,D(mult),failures,unit)
                self.assertEqual(rounded(prices[k]),item["total_pv_usd"])
                if allowed[k] and failures<=cap:
                    eligible[k] = prices[k]
                self.assertEqual(int(item["eligible"]),int(k in eligible))
            winner = min(eligible,key=eligible.get,default="hold")
            self.assertEqual(winner,row["choice"])
            self.assertEqual(row["selected_pv_usd"],rounded(eligible[winner]) if eligible else "")
            self.assertEqual(row["ungated"],min(prices,key=prices.get))
            if len(eligible)==2:
                gap = lambda v: discounted(bids["B"],term,D(mult),volume//10,v)-discounted(
                    bids["A"],term,D(mult),3*volume//10,v)
                cross = gap(0)/(gap(0)-gap(1))
                self.assertEqual(rounded(cross,".0001"),row["ab_tie_usd"])
            else:
                self.assertEqual(row["ab_tie_usd"],"")

    def test_vendor_rejections_and_ties(self):
        bids = run.read(run.DH/"DH-02/inputs/bids.csv")
        proof = run.read(run.DH/"DH-02/inputs/evidence.csv")
        for invalid in (proof[:-1],proof+[proof[0]],[dict(proof[0],artifact="AS")]+proof[1:],
                        [dict(proof[0],age_days="-1")]+proof[1:]):
            with self.assertRaises(ValueError):
                run.bids_from(bids,invalid)
        with self.assertRaises(ValueError):
            run.bids_from([dict(bids[0],scripted_successes="21")]+bids[1:],proof)
        offers,checks = run.bids_from(bids,proof)
        self.assertEqual(run.gates(checks,"A",89),"privacy")
        self.assertEqual(run.gates(checks,"A",90),"")
        self.assertEqual(run.gates(checks,"B",44),"support")
        self.assertEqual(run.gates(checks,"B",45),"")
        self.assertEqual(run.gates(checks,"C",90),"privacy")
        self.assertEqual(run.gates(checks,"D",90),"support exit")
        for term,volume in ((3,100),(5,101)):
            with self.assertRaises(ValueError):
                run.cost(offers["A"],term,1,10,volume)
        self.assertEqual(run.display(run.F(201,200)),"1.01")
        self.assertEqual(run.display(run.F(-201,200)),"-1.01")


if __name__=="__main__":
    unittest.main()
