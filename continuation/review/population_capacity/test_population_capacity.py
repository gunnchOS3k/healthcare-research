"""Separate calculations from the fictional inputs and generated logs."""
from collections import Counter,defaultdict
import csv
from fractions import Fraction as F
import heapq
from itertools import product
import math
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from zipfile import ZipFile

import run
import practice

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1]/"populations"
OUT = ROOT/"results"


def read(path):
    with path.open(newline="") as f:
        return [[int(x) if x.isdigit() or x.startswith("-") and x[1:].isdigit() else x for x in row]
                for row in list(csv.reader(f))[1:]]


def grouped(name,n=5):
    result = defaultdict(list)
    for row in read(OUT/(name+".csv")):
        result[tuple(row[:n])].append(row[n:])
    return result


class Tests(unittest.TestCase):
    def test_blind_package(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            path = Path(tmp)/"practice.zip"
            practice.make(path)
            self.assertEqual(path.read_bytes(),(ROOT/"Practice.zip").read_bytes())
            with ZipFile(path) as z:
                contents = {"design.md","lesson.md"}
                for source in SOURCE.glob("SP-*/inputs/*.csv"):
                    name = str(source.relative_to(SOURCE))
                    contents.add(name)
                    self.assertEqual(z.read(name),source.read_bytes())
                    self.assertIn("("+name+")",z.read("lesson.md").decode())
                self.assertEqual(set(z.namelist()),contents)

    def test_original_and_reconstruction(self):
        self.assertEqual(read(OUT/"controls.csv"),[[name,n,0] for name,n in
                         (("SP-01",12),("zones",144),("SP-02",4),("census",496),("SP-04",12),("support",8028))])
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            fresh = Path(tmp)/"copy"
            run.main(fresh)
            self.assertEqual(sorted(r.name for r in fresh.iterdir()),sorted(r.name for r in OUT.iterdir()))
            for output in OUT.iterdir():
                self.assertTrue(output.read_bytes()==(fresh/output.name).read_bytes(),output.name)

    def test_progressive_filling(self):
        original = read(SOURCE/"SP-01/inputs/routes.csv")
        totals,cells = grouped("SP-01"),grouped("zones")
        self.assertEqual(len(totals),144)
        for key,(summary,) in totals.items():
            site,delay,limit,slots,policy = key
            j = ["Central","North","West"].index(site)
            demand = {z:n for z,_,_,n,*rest in original}
            all_priority = {z for z,_,_,_,alt,*rest in original if alt==0}
            alt = {z:(a+(delay if y==0 else 0)) if a else 0 for z,_,y,_,a,*rest in original}
            trips = {z:path[j]+(delay if y==0 else 0) for z,_,y,_,a,*path in original}
            external = {z for z in alt if 0<alt[z]<=limit}
            eligible = {z for z in demand if z not in external and trips[z]<=limit}
            target = all_priority & eligible
            filled = Counter()
            if target and policy=="floor":
                # Increase one least-covered zone at a time, find the attainable minimum,
                # then release allocations above that minimum to rebuild the travel tie-break.
                for _ in range(min(slots,sum(demand[z] for z in target))):
                    z = min(target,key=lambda z:(F(filled[z],demand[z]),z))
                    filled[z]+=1
                floor = min(F(filled[z],demand[z]) for z in target)
                self.assertGreater(sum(math.floor(floor*demand[z])+1 for z in target),slots if floor<1 else 0)
                filled = Counter({z:math.ceil(floor*demand[z]) for z in target})
            while sum(filled.values())<slots:
                open_zones = [z for z in eligible if filled[z]<demand[z]]
                if not open_zones:
                    break
                z = min(open_zones,key=lambda z:(z not in target,trips[z],z))
                filled[z]+=1
            self.assertEqual(len(cells[key]),12)
            ref = {r[0]:r[8] for r in cells[key[:4]+("nearest",)]}
            expected = []
            for z,x,y,n,*rest in original:
                reserve = n if z in external else 0
                unmatched = n-reserve-filled[z]
                expected.append([z,x,y,n,int(z in all_priority),trips[z],alt[z],reserve,filled[z],
                                 unmatched if z not in eligible else 0,unmatched if z in eligible else 0,
                                 reserve*alt[z]+filled[z]*trips[z],filled[z]-ref[z]])
            self.assertEqual(expected,cells[key])
            total = lambda j:sum(row[j] for row in expected)
            rate = lambda zones:str(round(min(100*filled[z]/demand[z] for z in zones),6)) if zones else ""
            self.assertEqual(summary,[108,sum(demand[z] for z in target),sum(filled[z] for z in target),
                             sum(filled[z]>0 for z in target),rate(target),rate(all_priority),
                             sum(filled[z]*trips[z] for z in target),274,total(7),total(8),slots-total(8),
                             total(9),total(10),total(11),sum((filled[z]-ref[z])*trips[z] for z in demand),
                             sum(max(0,row[12]) for row in expected)])
            self.assertEqual(274,total(7)+total(8)+total(9)+total(10))

    def test_small_route_enumeration(self):
        rows = [dict(zone=str(i),x=i,y=0,requests=n,trip=t,priority=1,alternate=0,via_alternate=0)
                for i,(n,t) in enumerate(((2,8),(4,10),(5,12)))]
        for cap in range(12):
            options = [a for a in product(range(3),range(5),range(6)) if sum(a)==cap]
            best = min((-min(F(k,r["requests"]) for k,r in zip(a,rows)),sum(k*r["trip"] for k,r in zip(a,rows))) for a in options)
            actual,_ = run.distribute(rows,30,cap,"floor")
            self.assertEqual((actual["all_floor_pct"],actual["travel_min"]),(round(float(-best[0])*100,6),best[1]))

    def test_inventory_cohorts(self):
        inputs = defaultdict(list)
        for day,i,nights in read(SOURCE/"SP-02/inputs/schedule.csv"):
            inputs[day].append(nights)
        keyed,log = grouped("SP-02",2),grouped("inventory",2)
        self.assertEqual(len(keyed),48)
        ranking = {}
        changed = grouped("changed_requests",2)
        for key,(summary,) in keyed.items():
            closed,plan = key
            admissions = []
            expected = []
            for day in range(1,125):
                extra = 0
                if 41<=day<=80 and plan.startswith("spread"):
                    extra = 1+(day+int(plan[-1]))%2
                if plan.startswith("start") and 0<=day-int(plan[5:])<20:
                    extra=3
                capacity = 16-closed if 51<=day<=60 else 16
                maximum = min(capacity,12+extra)
                # Enumerate each earlier admitted cohort rather than keeping a release queue.
                old = [end for end in [2,2,3,3,4,4,5,5] if end>=day]
                old.extend(start+stay for start,stay in admissions if start+stay>=day)
                leave = old.count(day)
                remaining = len(old)-leave
                free = max(0,maximum-remaining)
                n = len(inputs[day])
                new = sum(j<=free for j in range(1,n+1))
                admissions.extend((day,stay) for stay in inputs[day][:new])
                ref = log[(closed,"base")][day-1][8]
                expected.append([day,leave,remaining,maximum,16-maximum,max(0,remaining-maximum),free,n,new,
                                 n-new,remaining+new,12+extra,capacity,extra-(maximum-min(12,capacity)),
                                 ref,max(0,new-ref),max(0,ref-new)])
            compared = []
            for dayrow in expected:
                day = dayrow[0]
                prior = set(range(1,dayrow[14]+1))
                now = set(range(1,dayrow[8]+1))
                for i in sorted(prior ^ now):
                    compared.append([day,i,inputs[day][i-1],"displaced" if i in prior else "regained"])
            self.assertEqual(changed[key],compared)
            self.assertEqual(log[key],expected)
            self.assertEqual(expected[-1][10],0)
            self.assertEqual(sum(v[1] for v in expected),len(admissions)+8)
            tot = lambda i:sum(v[i] for v in expected[40:80])
            misses = sum(v[9] for v in expected)
            over = sum(v[5] for v in expected)
            ranking[key] = misses,tot(9),over
            self.assertEqual(summary[:-1],[60 if plan!="base" else 0,tot(13),tot(4),tot(5),tot(6),225,tot(8),tot(9),
                             sum(v[9]>0 for v in expected[40:80]),sum(v[9] for v in expected[80:]),misses,over,
                             sum(v[15] for v in expected),sum(v[16] for v in expected)])
            self.assertEqual(misses,keyed[closed,"base"][0][10]-summary[12]+summary[13])
        for (closed,plan),(summary,) in keyed.items():
            best = min(v for (c,p),v in ranking.items() if c==closed and p!="base")
            self.assertEqual(summary[-1],int(plan!="base" and ranking[closed,plan]==best))

    def test_desk_heap_replay(self):
        assignments = grouped("tasks")
        scenarios = grouped("SP-04")
        source = defaultdict(dict)
        losses = {}
        for day,shift,away,i,t in read(SOURCE/"SP-04/inputs/schedule.csv"):
            source[day][shift,i] = t
            losses[day,shift] = away
        self.assertEqual(len(scenarios),84)
        for key,(score,) in scenarios.items():
            count,absence,doc,rule,cost = key
            expected = []
            sums = Counter()
            for day,tasks in source.items():
                affected = any(losses[day,s] for s in ("early","late"))
                def remaining(size,s):
                    if absence=="none":
                        return size
                    return max(0,size-max(losses[day,s],int(affected and absence=="paired")))
                a,b = remaining(count,"early"),remaining(4-count,"late")
                def fill(order,size,desk):
                    queue = [(0,j+1) for j in range(size)]
                    result = {}
                    for idx in order:
                        extra = cost if desk!=idx[0] else 0
                        if queue and queue[0][0]+tasks[idx]+doc+extra<=90:
                            used,worker = heapq.heappop(queue)
                            heapq.heappush(queue,(used+tasks[idx]+doc+extra,worker))
                            result[idx] = (desk,worker,extra)
                    return result
                morning = sorted(k for k in tasks if k[0]=="early")
                evening = sorted(k for k in tasks if k[0]=="late")
                early = fill(morning,a,"early")
                regular = fill(evening,b,"late")
                carry = [k for k in morning if k not in early]
                order = {"none":evening,"early_first":carry+evening,"late_first":evening+carry}[rule]
                combined = dict(early)
                combined.update(fill(order,b,"late"))
                sums["days"]+=len(combined)<len(tasks)
                sums["capacity"]+=90*(a+b)
                for k,t in tasks.items():
                    desk,worker,charge = combined.get(k,("gap",0,0))
                    base = (regular if k[0]=="late" else early).get(k,("",0,0))[1]
                    tag = "same"
                    if not base and worker:
                        tag = "rescued" if k[0]=="early" else "added_late"
                    if base and not worker:
                        tag = "displaced"
                    expected.append([day,a,b,*k,t+doc,desk,worker,charge,base,tag])
                    sums[tag]+=1
                    if worker:
                        sums["assigned"]+=t+doc
                        sums["receiving"]+=charge
                    else:
                        sums[k[0]]+=1
                        sums["unassigned"]+=t+doc
            self.assertEqual(assignments[key],expected)
            self.assertEqual(score,[sums["days"],sums["early"],sums["late"],sums["early"]+sums["late"],
                             sums["unassigned"],sums["rescued"],sums["displaced"],sums["added_late"],
                             sums["capacity"],sums["assigned"],sums["receiving"],
                             sums["capacity"]-sums["assigned"]-sums["receiving"]])
            self.assertEqual(score[3],scenarios[(count,absence,doc,"none",0)][0][3]-score[5]+score[6]-score[7])
            self.assertEqual(score[4]+score[9],26235+669*doc)

    def test_boundaries(self):
        data = {"early":[60],"late":[]}
        for cost in (15,16):
            trace,unused = run.shifts(data,0,1,15,"early_first",cost)
            self.assertEqual((trace[0]["owner"],unused),(1,0) if cost==15 else (0,90))
        self.assertEqual(run.shifts(data,0,0,0,"early_first",0)[0][0]["owner"],0)
        with self.assertRaises(ValueError):
            run.inventory({1:[0]},[12]*120,0)
        with self.assertRaises(ValueError):
            run.routes([dict(zone="a"),dict(zone="a")],"North",20,30)

    def test_figures(self):
        a,b = [ET.parse(OUT/f) for f in ("coverage.svg","season.svg")]
        self.assertEqual(len(a.findall(".//{*}rect")),77)
        self.assertEqual(len(b.findall(".//{*}circle")),84)
        self.assertEqual(len(b.findall(".//{*}polyline")),4)


if __name__=="__main__":
    unittest.main()
