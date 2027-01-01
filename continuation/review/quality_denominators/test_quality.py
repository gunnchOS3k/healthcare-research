"""Independent order-statistic, desk-capacity and cohort arithmetic checks."""
from collections import Counter,defaultdict
import csv
from fractions import Fraction as F
import itertools
from pathlib import Path
import statistics
import tempfile
import unittest
from xml.etree import ElementTree as ET

import run


def load(name):
    with (run.ROOT/"results"/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def index(name,n):
    groups = defaultdict(list)
    for row in load(name):
        groups[tuple(list(row.values())[:n])].append(row)
    return groups


class Checks(unittest.TestCase):
    def test_all_coverage_bounds(self):
        panel = run.read(run.PUBLIC/"input.csv")
        logged = index("exclusions",2)
        self.assertEqual(len(logged),16)
        self.assertEqual(len(load("HQ-01")),64)
        for row in load("HQ-01"):
            floor,partial,k = [int(row[key]) for key in ("floor","allow_partial","omit")]
            rows = logged[str(floor),str(partial)]
            self.assertEqual(len(rows),228)
            disposition = Counter(r["disposition"] for r in rows)
            self.assertEqual(disposition["other_scope"],114)
            selected = [r for r in panel if r["Measure ID"]=="READM_30_HF" and
                        r["Footnote"] in (("", "29") if partial else ("",)) and int(r["Denominator"])>=floor]
            self.assertEqual({(r["Facility ID"],r["Measure ID"]) for r in selected},
                             {(r["facility"],r["measure"]) for r in rows if r["disposition"]=="included"})
            self.assertEqual(len(selected),int(row["included"]))
            self.assertEqual(sum(int(row[field]) for field in
                             ("included","small","unavailable","partial","below_floor","wrong_window")),114)
            scores = sorted(F(r["Score"]) for r in selected)
            keep = len(scores)-k
            self.assertEqual(keep,int(row["retained"]))
            for shift,field in ((0,"low_median_pct"),(k,"high_median_pct")):
                value = (scores[shift+(keep-1)//2]+scores[shift+keep//2])/2
                self.assertEqual(F(row[field]),value)
            self.assertEqual(F(row["width_pp"]),F(row["high_median_pct"])-F(row["low_median_pct"]))

    def test_omission_by_exhaustion_and_invalid_records(self):
        values = [3,1,9,3,5,2,4]
        for omit in range(len(values)):
            medians = [statistics.median(v) for v in itertools.combinations(values,len(values)-omit)]
            self.assertEqual(run.extremes(values,omit),(min(medians),max(medians)))
        self.assertEqual(run.extremes([1],1),(None,None))
        record = next(r for r in run.read(run.PUBLIC/"input.csv") if r["Measure ID"]=="READM_30_HF")
        for field,value in (("Denominator","0"),("Score","101"),("Footnote","bad")):
            with self.assertRaises(ValueError):
                run.screen({**record,"Footnote":"",field:value},1,0)
        self.assertEqual(run.screen({**record,"Start Date":"other"},1,1),"other_window")

    def test_handoffs_conserve_ownership_and_paid_minutes(self):
        assigned,attempts = index("ownership",5),index("attempts",5)
        self.assertEqual(len(assigned),72)
        prior = run.read(run.OFFICE/"results/HQ-02-trace.csv")
        for row in load("HQ-02"):
            key = tuple(list(row.values())[:5])
            lead,cover,start,extra,fail = map(int,key)
            name = f"A returns {lead}, "+("cover starts 0, lag 0" if cover else "lead only")
            before = {p["ticket"]:p for p in prior if p["setting"]==name}
            self.assertEqual(len(before),10)
            self.assertEqual(len({r["ticket"] for r in assigned[key]}),10)
            unowned = [p for p in before.values() if p["state"]=="unassigned"]
            self.assertEqual(len(unowned),int(row["primary_unassigned"]))
            # Build the queue of all attempts in advance, inserting a retry at the front.
            requests = ([unowned[0]] if fail else [])+unowned
            clock = start
            full = []
            duration = 10+extra
            for j,request in enumerate(requests):
                clock = max(clock,int(request["opened"]))
                if clock+duration>start+40:
                    break
                full.append((request["ticket"],clock,clock+duration,int(j!=0 or not fail)))
                clock += duration
            actual = [(t["ticket"],int(t["start"]),int(t["end"]),int(t["confirmed"])) for t in attempts[key]]
            self.assertEqual(actual,full)
            accepted = {name:end for name,begin,end,ok in full if ok}
            self.assertEqual(len(accepted),int(row["new_owners"]))
            self.assertEqual(len(full)*duration,int(row["desk_busy_min"]))
            self.assertLessEqual(len(full)*duration,40)
            count = Counter()
            busy = duration*len(full)
            for r in assigned[key]:
                orig = before[r["ticket"]]
                if orig["owner"]=="unassigned":
                    self.assertEqual(r["accepted"],str(accepted.get(r["ticket"],"")))
                    self.assertEqual(r["owner"],"next" if r["ticket"] in accepted else "unassigned")
                else:
                    self.assertEqual((r["owner"],r["start"],r["accepted"]),
                                     (orig["owner"],orig["start"],orig["accepted"]))
                    busy += int(orig["accepted"])-int(orig["start"])
                state = ("unassigned" if not r["accepted"] else "late" if int(r["accepted"])>
                         int(r["opened"])+int(r["budget"]) else "on time")
                self.assertEqual(state,r["state"])
                count[state] += 1
            self.assertEqual(busy,int(row["occupied_min"]))
            self.assertEqual([int(row[k]) for k in ("on_time","late","unassigned","missed")],
                             [count["on time"],count["late"],count["unassigned"],10-count["on time"]])
            self.assertEqual(int(row["A_missed"])+int(row["B_missed"]),int(row["missed"]))

    def test_handoff_boundaries(self):
        fake = [dict(ticket="example",opened=240,due=250,owner="unassigned",accepted="",state="unassigned")]
        end,calls = run.transfer(fake,210,0,0)
        self.assertEqual((end[0]["accepted"],end[0]["state"]),(250,"on time"))
        lost,calls = run.transfer(fake,210,0,1)
        self.assertEqual((lost[0]["accepted"],len(calls)),("",1))
        waiting,calls = run.transfer(fake,210,5,0)
        self.assertEqual((waiting[0]["state"],len(calls)),("unassigned",0))
        with self.assertRaises(ValueError):
            run.transfer(fake,210,4,1)

    def test_packet_accounting_and_every_feasible_gap(self):
        source = run.read(run.FOLLOW/"HQ-03/inputs/cohort.csv")
        details = index("attrition",1)
        self.assertEqual(len(details),16)
        self.assertEqual(len(load("packets")),16)
        for packet in load("packets"):
            selection = int(packet["mask"])
            cells = {(d["program"],d["channel"]):d for d in details[packet["mask"],]}
            self.assertEqual(len(cells),6)
            for i,row in enumerate(source):
                actual = cells[row["program"],row["channel"]]
                eligible = int(row["screened"])-int(row["repeat_rows"])-int(row["short_window"])
                selected = bool((1<<i)&selection)
                events = int(row["documented_event"])+selected*int(row["found_event"])
                clear = int(row["confirmed_clear"])+selected*int(row["found_clear"])
                self.assertEqual((int(actual["eligible"]),int(actual["events"]),int(actual["clear"]),
                                 int(actual["unresolved"])),(eligible,events,clear,eligible-events-clear))
            for arm in "AB":
                for field in ("screened","eligible","known","events","clear","unresolved"):
                    self.assertEqual(int(cells[arm,"Both"][field]),sum(int(cells[arm,c][field]) for c in ("phone","web")))
            a,b = cells["A","Both"],cells["B","Both"]
            self.assertEqual((a["eligible"],b["eligible"]),("100","100"))
            scenarios = {int(a["events"])+x-int(b["events"])-y
                         for x in range(int(a["unresolved"])+1) for y in range(int(b["unresolved"])+1)}
            self.assertEqual((min(scenarios),max(scenarios),0 in scenarios),
                             (F(packet["min_gap_pp"]),F(packet["max_gap_pp"]),bool(int(packet["tie"]))))
            self.assertEqual(max(scenarios)-min(scenarios),F(packet["width_pp"]))
            self.assertEqual(int(packet["points"]),sum(points for i,points in enumerate((8,24,6,8)) if selection&(1<<i)))
        with self.assertRaises(ValueError):
            run.cell(dict(run.cohort()["A","phone"],found_event=20),True)

    def test_choices_and_chart(self):
        packets = load("packets")
        rows = load("HQ-03")
        self.assertEqual(len(rows),94)
        for r in rows:
            pool = [p for p in packets if int(p["points"])<=int(r["budget"])]
            self.assertEqual(len(pool),int(r["feasible"]))
            order = ["width_pp","max_missing_pct"]
            if r["priority"]=="channel":
                order.reverse()
            expected = min(pool,key=lambda p:tuple(F(p[k]) for k in order+["points","mask"]))
            self.assertEqual(r["mask"],expected["mask"])
        svg = ET.parse(run.ROOT/"results/sensitivity.svg")
        curves = [p.attrib["points"].split() for p in svg.findall("{http://www.w3.org/2000/svg}polyline")
                  if p.attrib.get("stroke-width")=="3"]
        self.assertEqual(len(curves),2)
        for line,key in zip(curves,("max_gap_pp","min_gap_pp")):
            expected = [(85+18*int(r["budget"]),270-10*float(r[key])) for r in rows if r["priority"]=="gap"]
            self.assertEqual([tuple(map(float,x.split(","))) for x in line[::2]],expected)

    def test_pilot_controls_and_regeneration(self):
        self.assertEqual([int(row["records"]) for row in load("controls")],[4,912,15,150,150,12,401])
        self.assertTrue(all(r["differences"]=="0" for r in load("controls")))
        with tempfile.TemporaryDirectory(dir=run.ROOT) as tmp:
            out = Path(tmp)/"new"
            run.main(out)
            self.assertEqual({p.name:p.read_bytes() for p in out.iterdir()},
                             {p.name:p.read_bytes() for p in (run.ROOT/"results").iterdir()})


if __name__=="__main__":
    unittest.main()
