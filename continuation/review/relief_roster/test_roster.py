"""Independent archived controls and a separate five-minute queue by task index."""
import bisect
import csv
from collections import deque
from fractions import Fraction
from functools import lru_cache
import itertools
from pathlib import Path
import tempfile
import unittest
import run


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def result(name):
    return read(run.HERE/"results"/(name+".csv"))


COUNTS = {(d["department"],int(d["day"]),int(d["hour"]),r):int(d[r])
          for d in read(run.HW/"arrivals.csv") for r in ("RN","PCT")}
RAW = {r["roster"]:{role:tuple(map(int,r[role.lower()+"_blocks"].split())) for role in ("RN","PCT")}
       for r in read(run.HW/"rosters.csv")}


def staff_shifts(starts):
    slots = [1]*12
    for start in starts:
        for hour in range(start-1,start+3):
            slots[hour] += 1
    return slots


@lru_cache(maxsize=None)
def path(period,wave,mode,department,role,starts,pause):
    staff = staff_shifts(starts)
    slots = [n for n in staff for _ in range(12)]
    for j in range((pause-1)*12,(pause-1)*12+6):
        slots[j] -= 1
    durations = [3] if mode=="fixed" else [2,3,4]
    # Each remaining duration is in units of 5. Update different list positions in parallel.
    outstanding, ledger = [], []
    for day in (range(1,8) if period=="first" else range(8,15)):
        opening,carry = len(outstanding),sum(outstanding)
        n = busy = delay = 0
        for j,positions in enumerate(slots):
            if j%12==0:
                count = COUNTS[department,day,1+j//12,role] + 2*(wave=="late" and j>=120)
                outstanding += [durations[i%len(durations)] for i in range(n,n+count)]
                n += count
            busy += min(positions,len(outstanding))
            for k in range(min(positions,len(outstanding))):
                outstanding[k] -= 1
            outstanding = list(filter(bool,outstanding[:positions])) + outstanding[positions:]
            if j%12==11:
                delay += len(outstanding)
        gross = sum(staff)*60
        ledger.append(dict(day=day,entering=opening,carry_min=carry*5,arrivals=n,
                           new_min=5*sum(durations[i%len(durations)] for i in range(n)),
                           completed=n+opening-len(outstanding),deferred=delay,
                           closing=len(outstanding),closing_min=sum(outstanding)*5,
                           paid_min=gross,break_min=30,worked_min=busy*5,
                           idle_min=(sum(slots)-busy)*5,pay_usd=gross*(40 if role=="RN" else 20)//60))
    return ledger


def separate(scoreable):
    r,x,y,a,b = scoreable
    ratios = []
    pooled = []
    remaining = 0
    for wave in ("usual","late"):
        overall = arrivals = 0
        for dept in ("West","East"):
            for role,starts,pause in (("RN",(r,),a),("PCT",(x,y),b)):
                d = path("first",wave,"cycle",dept,role,starts,pause)
                count = sum(w["arrivals"] for w in d)
                waits = sum(w["deferred"] for w in d)
                ratios.append(Fraction(waits,count))
                overall += waits
                arrivals += count
                remaining += d[-1]["closing_min"]
        pooled.append(Fraction(overall,arrivals))
    return max(pooled),max(ratios),remaining


class Audit(unittest.TestCase):
    def test_archive_original_all_daily_rows(self):
        old = read(run.HW/"results/daily.csv")
        self.assertEqual(len(old),672)
        for r in old:
            role = r["role"]
            roster = staff_shifts(RAW[r["roster"]][role])
            arrivals = q = deferred = gaps = 0
            for h,n in enumerate(roster,1):
                new = COUNTS[r["department"],int(r["day"]),h,role]
                if r["scenario"]=="late wave" and h>10:
                    new += 2
                q = max(0,q+new-4*n)
                deferred += q
                arrivals += new
                gaps += max(0,new-4*n)
            hours = (q+3)//4
            deferred += sum(q-4*k for k in range(1,hours))
            rate = 40 if role=="RN" else 20
            actual = (arrivals,arrivals-q,q,deferred,gaps/4,sum(roster)*rate,hours,hours*rate*1.5)
            fields = "arrivals completed closing wait_hours gap_hours scheduled_usd overtime_hours overtime_usd"
            self.assertEqual(actual,tuple(float(r[k]) for k in fields.split()))

    def test_archive_supplement_no_overtime(self):
        old = read(run.OPS/"results/HW-02.csv")
        selected = [r for r in old if r["setting"].endswith("-0")]
        self.assertEqual(len(selected),24)
        for ref in selected:
            roster,pause,mode,_ = ref["setting"].rsplit("-",3)
            durations = (15,) if mode=="fixed" else (10,15,20)
            left = remaining = deferred = pay = 0
            for dept,day,role in itertools.product(("West","East"),range(1,15),("RN","PCT")):
                # The previous extension pooled minutes. Invert cumulative service to recover task count.
                thresholds = []
                used = 0
                staff = staff_shifts(RAW[roster][role])
                pay += sum(staff)*(40 if role=="RN" else 20)
                for h,n in enumerate(staff,1):
                    for _ in range(COUNTS[dept,day,h,role]):
                        value = durations[len(thresholds)%len(durations)]
                        thresholds.append((thresholds[-1] if thresholds else 0)+value)
                    used = min(thresholds[-1] if thresholds else 0,used+60*n-int(pause)*(h==6))
                    q = len(thresholds)-bisect.bisect_right(thresholds,used)
                    deferred += q
                remaining += thresholds[-1]-used
                left += q
            self.assertEqual((deferred,pay,left,remaining), tuple(float(ref[k]) for k in
                             ("deferred_task_hours","payroll_usd","tasks_left","minutes_left")))

    def test_coverage_and_every_score(self):
        candidates = {(r,x,y,a,b)
                      for r,x,y in itertools.product(range(1,10),repeat=3) if x<=y
                      for a,b in itertools.product(range(5,9),repeat=2)
                      if a!=b and staff_shifts((r,))[a-1]>=2 and staff_shifts((x,y))[b-1]>=2}
        observed = {tuple(map(int,w["template"].split("-"))):
                    (Fraction(w["pooled_exact"]),Fraction(w["worst_exact"]),int(w["terminal_min_sum"]))
                    for w in result("selection")}
        self.assertEqual(len(candidates),1440)
        self.assertEqual(len(result("selection")),len(candidates))
        self.assertEqual(set(observed),candidates)
        for t in candidates:
            self.assertEqual(separate(t),observed[t])
        order = sorted(candidates,key=lambda t:(observed[t],t))
        other = sorted(candidates,key=lambda t:(observed[t][1],observed[t][0],observed[t][2],t))
        expected = dict(aggregate=order[0],group=other[0],middle=next(t for t in other if t[:3]==(5,3,7)))
        self.assertEqual(expected,{w["rule"]:tuple(map(int,w["template"].split("-"))) for w in result("choices")})
        self.assertEqual([x["roster"] for x in result("screen") if int(x["feasible"])],["middle"])

    def test_independent_paths_and_group_totals(self):
        rows = result("daily")
        self.assertEqual(len(rows),672)
        for w in rows:
            r,x,y,a,b = map(int,w["template"].split("-"))
            blocks,pause = ((r,),a) if w["role"]=="RN" else ((x,y),b)
            saved = path(w["period"],w["wave"],w["service"],w["department"],w["role"],blocks,pause)
            day = saved[(int(w["day"])-1)%7]
            self.assertEqual(day,{k:int(w[k]) for k in day})
            self.assertEqual(day["paid_min"],day["worked_min"]+day["idle_min"]+day["break_min"])
            self.assertEqual(day["carry_min"]+day["new_min"],day["worked_min"]+day["closing_min"])
        groups = result("groups")
        self.assertEqual(len(groups),96)
        match = ("period","wave","service","rule","template")
        for g in groups:
            subset = [d for d in rows if all(g[k]==d[k] for k in (*match,"department","role"))]
            self.assertEqual(len(subset),7)
            self.assertEqual(int(subset[0]["entering"]),0)
            for k in run.METRICS:
                self.assertEqual(int(g[k]),sum(int(d[k]) for d in subset))
            for k in ("closing","closing_min"):
                self.assertEqual(g[k],subset[-1][k])
        for summary in result("totals"):
            sub = [g for g in groups if all(g[k]==summary[k] for k in match)]
            self.assertEqual(len(sub),4)
            for k in (*run.METRICS,"closing","closing_min"):
                self.assertEqual(int(summary[k]),sum(int(g[k]) for g in sub))
            self.assertEqual((summary["paid_min"],summary["pay_usd"],summary["break_min"]),
                             ("30240","14560","840"))
            self.assertEqual(float(summary["worst_ratio"]),max(float(g["ratio"]) for g in sub))

    def test_paired_direction_and_capacity_floor(self):
        total = result("totals")
        differences = result("differences")
        self.assertEqual(len(differences),16)
        for d in differences:
            subset = {r["rule"]:r for r in total if all(d[k]==r[k] for k in ("period","wave","service"))}
            b,a = subset[d["rule"]],subset["aggregate"]
            for k in ("deferred","closing","closing_min","paid_min","pay_usd"):
                self.assertEqual(int(d[k]), int(b[k])-int(a[k]))
            for k in ("pooled","worst"):
                self.assertLessEqual(abs(float(d[k+"_delta"]) - (float(b[k+"_ratio"]) -
                                      float(a[k+"_ratio"]))), 0.0000011)
        for g in result("groups"):
            floor = max(0,int(g["new_min"])-int(g["paid_min"])+int(g["break_min"]))
            self.assertGreaterEqual(int(g["closing_min"]),floor)
            if (g["period"],g["wave"],g["service"],g["department"],g["role"]) == (
                    "second","late","cycle","West","RN"):
                self.assertEqual(floor,485)

    def test_hand_calculations_and_rejections(self):
        counts = [0]*7+[7]+[0]*4
        example = run.one_day(counts,(5,),8,"RN","fixed",deque())
        self.assertEqual((example["worked_min"],example["deferred"],example["closing"]),(105,1,0))
        final = run.one_day([0]*11+[5],(5,),8,"RN","fixed",deque())
        self.assertEqual((final["deferred"],final["closing"],final["closing_min"]),(1,1,15))
        with self.assertRaises(ValueError):
            run.one_day(counts,(5,),6,"PCT","fixed",deque())
        with self.assertRaises(ValueError):
            run.one_day(counts,(9,),8,"RN","fixed",deque())
        with self.assertRaises(ValueError):
            run.scores(run.demand(run.read(run.HW/"arrivals.csv")))
        sample = read(run.HW/"arrivals.csv")
        with self.assertRaises(ValueError):
            run.demand(sample[:-1])
        with self.assertRaises(ValueError):
            run.demand(sample+sample[:1])
        a,b = (5,3,7,5,6),(5,3,7,5,7)
        for keys in ((a,b),(b,a)):
            score = {t:(Fraction(1,2),Fraction(3,4),100) for t in keys}
            self.assertEqual(set(run.choose(score).values()),{a})

    def test_replay(self):
        with tempfile.TemporaryDirectory(dir=run.HERE) as tmp:
            fresh = Path(tmp)/"results"
            run.main(fresh)
            self.assertEqual({p.name:p.read_bytes() for p in (run.HERE/"results").glob("*.csv")},
                             {p.name:p.read_bytes() for p in fresh.glob("*.csv")})


if __name__=="__main__":
    unittest.main()
