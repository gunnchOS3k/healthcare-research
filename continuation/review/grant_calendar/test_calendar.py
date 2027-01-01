"""Cross-check via unselected/month tuples and within-month seat permutations."""
import csv
import itertools
from functools import lru_cache
from pathlib import Path
import tempfile
import unittest

import run

LETTERS = "ABCDEFGH"
MATCH = dict(zip(LETTERS,("XY","XY","Y","XY","XY","Y","X","Y")))


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def saved(name):
    return read(run.HERE/"results"/(name+".csv"))


DATA = {r["id"]:r for r in read(run.SOURCE/"proposals.csv")}


def allowed(k,m,rule):
    seats = MATCH[k]
    if rule in ("conflict","joint","alternate") and k=="B":
        seats = "X"
    if m==1 and rule in ("absence","joint"):
        seats = seats.replace("X","")
    if m==1 and rule=="alternate":
        seats = seats.replace("Y","")
    return seats


@lru_cache(None)
def assignments(plan,dates,rule):
    if rule=="control":
        return ("-"*len(plan),)
    possibilities = []
    for m in (1,2,3):
        projects = [k for k,month in zip(plan,dates) if m==month]
        matches = [dict(zip(projects,slots)) for slots in itertools.permutations("XY",len(projects))
                   if all(slot in allowed(k,m,rule) for slot,k in zip(slots,projects))]
        possibilities.append(matches)
    outputs = []
    for a,b,c in itertools.product(*possibilities):
        seat = {**a,**b,**c}
        outputs.append("".join(seat[k] for k in plan))
    return tuple(outputs)


@lru_cache(None)
def cost(plan):
    return sum(int(DATA[k]["internal_usd"]) for k in plan)


@lru_cache(None)
def rank(plan):
    topics = {t for k in plan for t in ("access","operations","workforce","informatics","methods")
              if DATA[k][t]=="1"}
    return -len(topics),-sum(int(DATA[k]["award_usd"]) for k in plan),cost(plan),plan


@lru_cache(None)
def candidate_times(late):
    # Zero in an assignment means no commitment to this grant.
    choices = [(0,*range(int(DATA[k]["ready"])+(k in late),int(DATA[k]["latest"])+1)) for k in LETTERS]
    for_plan = []
    for months in itertools.product(*choices):
        plan = "".join(k for k,m in zip(LETTERS,months) if m)
        if cost(plan)>160000:
            continue
        loads = [sum(int(DATA[k]["hours"]) for k,m in zip(LETTERS,months) if m==n) for n in (1,2,3)]
        for_plan.append((plan,tuple(m for m in months if m),max(loads)))
    return for_plan


def choices(row):
    candidates = {}
    cap = int(row["monthly_hours"])
    budget = int(row["budget_usd"])
    for plan,dates,peak in candidate_times(row["late"]):
        if peak<=cap and cost(plan)<=budget:
            options = assignments(plan,dates,row["review"])
            if options:
                candidates.setdefault(plan,{})[dates] = options
    return candidates


def encode(plan,payload):
    return " ".join(k+str(m) for k,m in zip(plan,payload)) or "none"


class Check(unittest.TestCase):
    def test_full_grid_and_match_count(self):
        rows = saved("decisions")
        self.assertEqual(len(rows),576)
        expected = set(itertools.product(("75000","100000","130000","160000"),("68","84","100"),
                       ("none","B","C","E","BC","BE","CE","BCE"),run.RULES))
        self.assertEqual(expected,{tuple(r[k] for k in ("budget_usd","monthly_hours","late","review")) for r in rows})
        for r in rows:
            ok = choices(r)
            self.assertEqual(len(ok),int(r["feasible_plans"]))
            self.assertEqual(sum(len(v) for v in ok.values()),int(r["calendars"]))
            self.assertEqual(sum(len(x) for v in ok.values() for x in v.values()),int(r["assignments"]))
            winner = min(ok,key=rank)
            first = min(ok[winner])
            witnesses = ok[winner][first]
            self.assertEqual((winner,encode(winner,first),encode(winner,min(witnesses))),
                             (r["plan"],r["schedule"],r["reviewers"]))
            self.assertEqual(rank(winner),(-int(r["priorities"]),-int(r["award_usd"]),
                                           int(r["internal_usd"]),r["plan"]))
            self.assertEqual(sum(int(r[k]) for k in ("m1","m2","m3")),int(r["hours"]))

    def test_eligibility_conflicts_and_baseline(self):
        data,_ = run.load()
        for k,m,rule in itertools.product(LETTERS,(1,2,3),run.RULES[1:]):
            self.assertEqual("".join(run.eligible(data,k,m,rule)),allowed(k,m,rule))
        proof = saved("certificates")
        self.assertEqual(len(proof),20)
        for row in proof:
            months = tuple(int(term[1]) for term in row["schedule"].split())
            valid = assignments("BCEG",months,row["review"])
            self.assertEqual(len(valid),int(row["assignments"]))
            if valid:
                self.assertEqual(row["shortage"],"0")
                continue
            month = int(row["month"])
            slots = set()
            for k in row["projects"]:
                self.assertEqual(months["BCEG".index(k)],month)
                slots.update(allowed(k,month,row["review"]))
            self.assertEqual("".join(sorted(slots)) or "none",row["available"])
            self.assertEqual(len(row["projects"])-len(slots),int(row["shortage"]))
            self.assertGreater(int(row["shortage"]),0)
        primary = [r for r in saved("decisions") if r["budget_usd"]=="130000"
                   and r["monthly_hours"]=="84" and r["late"]=="none"]
        self.assertEqual({r["review"]:r["previous_calendar"] for r in primary},
                         dict(control="kept",full="kept",conflict="rescheduled",absence="rescheduled",
                              joint="lost",alternate="rescheduled"))

    def test_commitments_by_independent_filter(self):
        states = {(r["late"],r["review"]):choices(r) for r in saved("decisions")
                  if r["budget_usd"]=="130000" and r["monthly_hours"]=="84" and r["review"]!="control"}
        self.assertEqual(len(states),40)
        consistent = {k:[] for k in ("projects","months","reviewers")}
        for plan,options in states["BCE","joint"].items():
            if not all(plan in state for state in states.values()):
                continue
            consistent["projects"].append(plan)
            for dates,witnesses in options.items():
                if not all(dates in state[plan] for state in states.values()):
                    continue
                consistent["months"].append(plan)
                for seats in witnesses:
                    if all(seats in state[plan][dates] for state in states.values()):
                        consistent["reviewers"].append(plan)
        for summary in saved("commitments"):
            name = summary["fixed"]
            pool = consistent[name]
            self.assertEqual((len(set(pool)),len(pool),min(pool,key=rank)),
                             (int(summary["feasible_plans"]),int(summary["commitments"]),summary["plan"]))
            rows = [r for r in saved("witnesses") if r["fixed"]==name]
            self.assertEqual(len(rows),40)
            self.assertEqual(set(states),{(r["late"],r["review"]) for r in rows})
            for row in rows:
                self.assertEqual(row["plan"],summary["plan"])
                dates = tuple(int(item[1]) for item in row["schedule"].split())
                seat = "".join(item[1] for item in row["reviewers"].split())
                self.assertIn(seat,states[row["late"],row["review"]][row["plan"]][dates])
            if name!="projects":
                self.assertEqual(len({r["schedule"] for r in rows}),1)
            if name=="reviewers":
                self.assertEqual(len({r["reviewers"] for r in rows}),1)

    def test_boundary_cases(self):
        data,_ = run.load()
        self.assertEqual(list(run.timings(data,"A","",54)),[(1,)])
        self.assertEqual(list(run.timings(data,"A","",53)),[])
        self.assertEqual(list(run.timings(data,"BC","BC",107)),[])
        self.assertEqual(list(run.timings(data,"BC","BC",108)),[(2,2)])
        self.assertEqual(run.assign(data,"BG",(2,2),"joint"),[])
        self.assertEqual(run.assign(data,"BG",(2,2),"full"),["YX"])
        self.assertEqual(list(run.timings(data,"","",0)),[()])
        self.assertEqual(run.assign(data,"",(),"full"),[""])
        with self.assertRaises(ValueError):
            run.eligible(data,"A",1,"unknown")

    def test_historical_and_repeat(self):
        self.assertEqual([int(r["rows"]) for r in saved("controls")],[2246,24,2])
        self.assertTrue(all(r["differences"]=="0" for r in saved("controls")))
        with tempfile.TemporaryDirectory(dir=run.HERE) as d:
            replay = Path(d)/"new"
            run.main(replay)
            self.assertEqual({p.name:p.read_bytes() for p in (run.HERE/"results").glob("*.csv")},
                             {p.name:p.read_bytes() for p in replay.glob("*.csv")})


if __name__=="__main__":
    unittest.main()
