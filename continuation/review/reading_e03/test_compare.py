"""Verification from literal delivery orders, independent of compare.py's weighting."""
import csv
from collections import Counter, defaultdict
from io import StringIO
from itertools import combinations, permutations, product
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
R = ROOT / "results"
SLOTS = ("A09","B09","A10")
IDS = ("v1","v2","v3")


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def status(rows):
    # Each distinct proposed pair is valid iff every other distinct edge
    # differs in both its slot and visit.
    edges = {r[:5] for r in rows}
    d = dict.fromkeys(SLOTS, "empty")
    for row in edges:
        overlap = any(other[:3] == row[:3] or other[3:] == row[3:] for other in edges-{row})
        d[row[:3]] = "review" if overlap else row[3:]
    return tuple(d.values())


class Compare(unittest.TestCase):
    def test_legacy_event_controls(self):
        raw = table(ROOT/"../../transport/HC-03/inputs/changes.csv")
        prior = table(ROOT/"../../transport/results/HC-03.csv")
        self.assertEqual(len(prior),40)
        for r in prior:
            _, omit, _, repeat, _, conflict, _, reverse = r["setting"].split()
            rows = raw + [raw[0]]*int(repeat) + [dict(raw[0],action="C")]*int(conflict)
            if int(reverse):
                rows.reverse()
            size = sum(len(v) for j in rows for k,v in j.items() if k!=omit)
            distinct = {tuple(v for k,v in j.items() if k not in (omit,"action")) for j in raw}
            by_event = defaultdict(set)
            for j in rows:
                by_event[j["site"],j["slot"],j["revision"]].add(j["action"])
            permitted = sum(len(v)==1 for v in by_event.values()) if omit=="none" else 0
            self.assertEqual([int(r[k]) for k in ("reconciled","held","duplicate_copies",
                             "unsafe_applied","bytes","collisions")],
                             [permitted,4-permitted,int(repeat),0,size,4-len(distinct)])
        old = table(ROOT/"../service_recovery/results/HC-03.csv")
        exact = set.intersection(*[{r["fields"] for r in old if r["catalog"]==c and r["duplicate"]==d
                                   and r["conflict"]==a and r["exact"]=="1"}
                                  for c,d,a in product(("all","optional"),"01","01")])
        self.assertEqual(exact,{"SLVA"})

    def test_legacy_visits_and_separate_recovery_controls(self):
        with ZipFile(ROOT/"../../labs/HI-01/practice.zip") as z:
            visits = list(csv.DictReader(StringIO(z.read("visits.csv").decode())))
            slots = list(csv.DictReader(StringIO(z.read("slots.csv").decode())))
        minutes = {r["visit"]: int(r["minutes"]) for r in visits}
        refs = [r["encounter"] for r in slots if r["booking"]=="booked"]
        for case in table(ROOT/"../shared_visits/results/slots.csv"):
            current = refs.copy()
            if case["variant"]=="swap":
                current[0],current[1] = current[1],current[0]
            expected = [len(refs),sum(bool(r) for r in current),sum(minutes.get(r,0) for r in current),
                        sum(i!=j for i,j in zip(refs,current))]
            self.assertEqual([int(case[k]) for k in ("booked","supported","minutes","wrong_supported")],expected)
        for r in table(ROOT/"../../transport/HC-02/inputs/shifts.csv"):
            prior, = [q for q in table(ROOT/"../../transport/results/HC-02.csv")
                      if q["setting"]==r["time"]+" outage 10 rate 15 penalty 1"]
            initial = int(r["corrections_per_min"])*10
            remaining = [max(0,initial + b*(int(r["new_per_block"])-15)+int(r["first_block_lost_capacity"]))
                         for b in range(1,7)]
            self.assertEqual([initial,remaining.index(0)+1,remaining[-1]],
                             [int(prior[k]) for k in ("pending_at_restart","blocks_to_zero","pending_at_60")])
            observed = [int(v["closing"]) for v in table(ROOT/"../service_recovery/results/blocks.csv")
                        if [v[k] for k in ("shift","downtime_min","relief","priority")] ==
                        [r["time"],"10","base","oldest"]][:6]
            self.assertEqual(observed,remaining)

    def test_all_source_ledgers_and_review_allowance(self):
        cases = table(R/"register.csv")
        self.assertEqual(len({(r["left"],r["right"]) for r in cases}),324)
        for r in cases:
            true = status((r["left"]+" "+r["right"]).split())
            self.assertEqual(tuple(r[k] for k in SLOTS),true)
            self.assertEqual(true.count("review"),int(r["review_slots"]))
        hist = Counter(int(r["review_slots"]) for r in cases)
        self.assertEqual(hist,{0:54,1:36,2:162,3:72})
        for r in table(R/"work.csv"):
            cap = int(r["allowance"])
            self.assertEqual(int(r["within_allowance"]),sum(hist[n] for n in range(cap+1)))
            self.assertEqual(int(r["excess_slots"]),sum(hist[n]*(n-cap) for n in range(cap+1,4)))

    def test_literal_arrivals_and_early_shortcut(self):
        proposals = [tuple(s+v for s,v in zip(pair,order))
                     for pair in combinations(SLOTS,2) for order in permutations(IDS,2)]
        groups = defaultdict(set)
        counts = Counter()
        errors = defaultdict(Counter)
        for left,right in product(proposals,repeat=2):
            source = tuple(r+"L" for r in left)+tuple(r+"R" for r in right)
            answer = status(source)
            for extra in [()] + [(r,) for r in source]:
                repeat = int(bool(extra))
                for seq in set(permutations(source+extra)):
                    early = seq[:4]
                    guess = status(early)
                    e = errors[repeat]
                    e["histories"] += 1
                    e["all_exact"] += guess==answer
                    for g,a in zip(guess,answer):
                        e["wrong_unique"] += g in IDS and g!=a
                        e["wrong_empty"] += g=="empty" and a!=g
                        e["missed_holds"] += g!="review" and a=="review"
                    for form in ("SLI","SLID"):
                        n = 5 if form=="SLI" else 6
                        for stage, rows in [("four",early),("closed",seq)]:
                            key = (stage,form,tuple(sorted(x[:n] for x in rows)))
                            groups[key].add(answer)
                            counts[key,repeat] += 1
        for row in table(R/"shortcut.csv"):
            e = errors[int(row["repeat"])]
            for name,value in e.items():
                self.assertEqual(int(row[name]),value)
        checks = defaultdict(Counter)
        for (key,repeat), n in counts.items():
            stage, form, obs = key
            c = checks[stage, form, str(repeat)]
            c["all_exact"] += n*(len(groups[key])==1)
            c["histories"] += n
            for slot in range(3):
                p = {r[slot] for r in groups[key]}
                label = p.pop() if len(p)==1 else "ambiguous"
                c[("unique" if label in IDS else label)+"_slots"] += n
        for row in table(R/"decisions.csv"):
            if row["fields"] in ("SLI","SLID"):
                c = checks[row["stage"],row["fields"],row["repeat"]]
                for name,value in c.items():
                    self.assertEqual(int(row[name]),value)

    def test_cost_and_projection_monotonicity(self):
        rows = table(R/"decisions.csv")
        self.assertEqual(len(rows),64)
        for stage,repeat in product(("four","closed"),"01"):
            chosen = [r for r in rows if r["stage"]==stage and r["repeat"]==repeat]
            self.assertEqual(len(chosen),16)
            exact = [r["fields"] for r in chosen if r["histories"]==r["all_exact"]]
            self.assertEqual(exact, (["SLI","SLID"] if stage=="closed" else ["SLID"] if repeat=="0" else []))
            for r in chosen:
                width = sum(len(x) for k,x in zip("SLID",("A","09","v1","L")) if k in r["fields"])
                copies = 4 + int(repeat)*(stage=="closed")
                self.assertEqual(width*copies+(stage=="closed"),int(r["bytes"]))
                self.assertEqual(int(r["bytes"])+2*copies,int(r["with_constants_bytes"]))
                self.assertEqual(sum(int(r[f]) for f in r if f.endswith("_slots")),3*int(r["histories"]))
                for other in chosen:
                    if set(r["fields"].replace("none","")) < set(other["fields"]):
                        self.assertLessEqual(int(r["all_exact"]),int(other["all_exact"]))
                        self.assertGreaterEqual(int(r["ambiguous_slots"]),int(other["ambiguous_slots"]))

    def test_concrete_witness_pairs(self):
        rows = table(R/"witness.csv")
        self.assertEqual(len(rows),4)
        for r in rows:
            full = r["complete"].split()
            n = 5 if r["fields"]=="SLI" else 6
            obs = Counter(r["four_rows"].split())
            self.assertFalse(obs - Counter(v[:n] for v in full))
            self.assertEqual(status(full),tuple(r["states"].split()))
        for i in (0,2):
            self.assertEqual(rows[i]["four_rows"],rows[i+1]["four_rows"])
            self.assertNotEqual(rows[i]["states"],rows[i+1]["states"])

    def test_byte_rebuild(self):
        with TemporaryDirectory(dir=ROOT) as d:
            target = Path(d)/"trial"
            subprocess.run([sys.executable,"-B",str(ROOT/"compare.py"),str(target)],check=True)
            self.assertEqual({p.name for p in target.iterdir()},{p.name for p in R.iterdir()})
            for path in target.iterdir():
                self.assertEqual(path.read_bytes(),(R/path.name).read_bytes())


if __name__ == "__main__":
    unittest.main()
