"""Separate quarter-hour dispatch and exhaustive partial-identification checks."""
import csv
from collections import defaultdict
from fractions import Fraction as F
import itertools
import math
from pathlib import Path
import tempfile
import unittest

import run


def table(name):
    with (run.HERE/"results"/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def workload(day,burst,length,start,promotion):
    pool = []
    for c,name in enumerate(("priority","routine")):
        for hour,n in enumerate(map(int,day[name].split())):
            size = n + 2*(c==0 and str(hour)==burst)
            pool.extend((60*hour,c,i) for i in range(size))
    base = 0
    extra = 60*int(start) if length else 99999
    cutoff = extra+240
    schedule = []
    for t in range(0,5000,15):
        if not pool:
            return schedule
        def order(entry):
            arrival,c,i = entry
            aged = c==1 and promotion!="never" and t-arrival>=int(promotion)
            return (-1 if aged else c),arrival,i
        for desk in (0,1):
            if (desk==0 and t<base) or (desk==1 and (t<extra or t+length>cutoff)):
                continue
            chosen = min((row for row in pool if row[0]<=t),key=order,default=None)
            if chosen is None:
                continue
            pool.remove(chosen)
            arrival,c,i = chosen
            stop = t+(60 if not desk else length)
            if desk:
                extra = stop
            else:
                base = stop
            schedule.append((c,arrival,t,desk,stop,t-arrival))
    raise ValueError("Queue did not empty")


class Checks(unittest.TestCase):
    def test_every_queue_and_duty_limit(self):
        by_key = defaultdict(list)
        for e in table("events"):
            key = e["case"],int(e["day"])
            self.assertEqual(int(e["sequence"]),len(by_key[key])+1)
            by_key[key].append((int(e["group"]=="routine"),int(e["arrival"]),int(e["start"]),
                                int(e["desk"]),int(e["finish"]),int(e["wait"])))
        rows = table("HA-02")
        self.assertEqual(len(set(row["case"] for row in rows)),297)
        for row in rows:
            start,length = row["start_hour"],int(row["relief_task_min"])
            days = [workload(d,row["burst_hour"],length,start,row["promote_min"])
                    for d in run.read(run.SOURCE/"HA-02/inputs/days.csv")]
            for i,path in enumerate(days,1):
                self.assertEqual(path,by_key[row["case"],i])
            flat = [r for path in days for r in path]
            self.assertEqual(sum(r[-1] for r in flat),int(row["wait_min"]))
            self.assertEqual(sum(r[4]>480 for r in flat),int(row["unfinished_at_close"]))
            self.assertEqual(sum(r[2]>=480 for r in flat),int(row["starts_after_cut"]))
            self.assertEqual(sum(max(0,max(r[4] for r in path)-480) for path in days),int(row["overtime_min"]))
            self.assertEqual(sum(r[3]*length for r in flat),int(row["relief_busy_min"]))
            self.assertEqual(int(row["relief_busy_min"])+int(row["relief_idle_min"]),2880 if length else 0)
            self.assertEqual(int(row["cost_usd"]),1920 if length else 0)
            for c,prefix in enumerate(("p","r")):
                waits = sorted(r[-1] for r in flat if r[0]==c)
                self.assertEqual(int(row[prefix+"_p95_min"]),waits[math.ceil(.95*len(waits))-1])
                self.assertEqual(int(row[prefix+"_over2"]),sum(w>120 for w in waits))
                self.assertEqual(int(row[prefix+"_max_min"]),max(waits))

    def test_daily_and_robust_choice(self):
        data = table("HA-02")
        for winner in table("timings"):
            rows = [r for r in data if (r["promote_min"],r["relief_task_min"])==
                    (winner["promote_min"],winner["relief_task_min"])]
            self.assertEqual(len(rows),45)
            fields = ["p_p95_min","r_p95_min"]
            if winner["order"]=="routine":
                fields.reverse()
            fields.append("wait_min")
            candidates = []
            for start in range(5):
                relevant = [r for r in rows if int(r["start_hour"])==start]
                candidates.append((*[max(int(r[k]) for r in relevant) for k in fields],start))
            self.assertEqual(min(candidates),tuple(int(winner[k]) for k in
                      ("worst_first_min","worst_second_min","worst_wait_min","start_hour")))
            for burst in {r["burst_hour"] for r in rows}:
                local = [r for r in rows if r["burst_hour"]==burst]
                chosen = [r for r in local if r[winner["order"]+"_first"]=="1"]
                self.assertEqual(chosen,[min(local,key=lambda r:tuple(int(r[k]) for k in fields+["start_hour"]))])

    def test_all_count_allocations_and_ties(self):
        # Independent pooled input totals checked below. C can absorb any 0..30 records
        # since its unknown counts are 11 and 19. No assumed probabilities.
        values = [(350,312,18),(50,20,5),(80,74,4),(320,159,17),(200,162,11),(200,122,19)]
        reference = run.pool(run.strata(run.read(run.SOURCE/"HA-05/inputs/units.csv")),range(1,5))
        self.assertEqual(list(reference.values()),values)
        table_rows = table("HA-05")
        self.assertEqual(len(table_rows),360)
        for simple in (10,50,90):
            den = math.lcm(350,50,80,320)
            weights = [simple,100-simple,-simple,simple-100]
            scores = defaultdict(set)
            for amounts in itertools.product(range(19),range(6),range(5),range(18)):
                score = sum((v[1]+a)*w*(den//v[0]) for v,a,w in zip(values,amounts,weights))
                scores[sum(amounts)].add(score)
            for r in table_rows:
                if int(r["simple_pct"])!=simple:
                    continue
                k = int(r["recovered_timely"])
                cap = 30 if r["scope"]=="ABC" else 0
                self.assertEqual(int(r["unknown"]),44+cap)
                reachable = set().union(*(scores[k-j] for j in range(cap+1)))
                low,high = min(reachable),max(reachable)
                self.assertEqual((r["min_gap_pp"],r["max_gap_pp"]),(f"{low/den:.6f}",f"{high/den:.6f}"))
                self.assertEqual(r["strict_lead"],"A" if low>0 else "B" if high<0 else "open")
                self.assertEqual(int(r["tie_possible"]),int(0 in reachable))
                self.assertEqual((int(r["A_can_lead"]),int(r["B_can_lead"])),(int(high>0),int(low<0)))
        index = {(r["scope"],r["simple_pct"],r["recovered_timely"]):r for r in table_rows}
        self.assertEqual(len(index),360)
        proof = table("allocations")
        self.assertEqual(len(proof),720)
        for r in proof:
            amounts = [int(r[k] or 0) for k in reference]
            self.assertEqual(sum(amounts),int(r["recovered_timely"]))
            self.assertTrue(all(0<=n<=v[-1] for n,v in zip(amounts,values)))
            if r["scope"]=="AB":
                self.assertEqual(amounts[-2:],[0,0])
            w = int(r["simple_pct"])
            gap = sum(F((v[1]+a)*weight,v[0]) for v,a,weight in
                      zip(values,amounts,(w,100-w,-w,w-100)))
            self.assertEqual(gap,F(r["gap_fraction"]))
            row = index[r["scope"],r["simple_pct"],r["recovered_timely"]]
            self.assertEqual(row[r["bound"][:3]+"_gap_pp"],f"{float(gap):.6f}")

    def test_endpoints_and_failures(self):
        cycle = [[0]*8,[0]*8]
        cycle[0][0] = 16
        a = run.dispatch(cycle,0,60,"never")
        b = run.dispatch(cycle,0,75,"never")
        self.assertEqual([r["finish"] for r in a if r["desk"]],[60,120,180,240])
        self.assertEqual([r["finish"] for r in b if r["desk"]],[75,150,225])
        arrivals = [[1]*8,[1]+[0]*7]
        path = run.dispatch(arrivals,"none",0,120)
        self.assertEqual(path[2]["group"],"routine")
        self.assertEqual(path[2]["wait"],120)
        with self.assertRaises(ValueError):
            run.dispatch(arrivals,5,60,120)
        with self.assertRaises(ValueError):
            run.arrivals({"priority":"1","routine":"0"},0)
        rows = run.read(run.SOURCE/"HA-05/inputs/units.csv")
        for fake in (rows[:-1],rows+[rows[0]],[dict(rows[0],complex_unknown="7")]+rows[1:]):
            with self.assertRaises(ValueError):
                run.strata(fake)
        with self.assertRaises(ValueError):
            run.allocation({"A":(5,1,1)},{"A":F(1)},2,True)
        self.assertEqual(run.possible_ties({"A":(2,0,1),"B":(2,0,1)},{"A":F(1),"B":F(-1)}),{0,2})

    def test_control_replay(self):
        self.assertEqual([(int(r["records"]),int(r["differences"])) for r in table("controls")],
                         [(12,0),(144,0),(2208,0),(72,0)])
        with tempfile.TemporaryDirectory(dir=run.HERE) as destination:
            replay = Path(destination)/"new"
            run.main(replay)
            self.assertEqual({p.name:p.read_bytes() for p in (run.HERE/"results").glob("*.csv")},
                             {p.name:p.read_bytes() for p in replay.glob("*.csv")})


if __name__=="__main__":
    unittest.main()
