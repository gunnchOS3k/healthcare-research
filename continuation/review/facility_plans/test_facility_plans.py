"""Independent arithmetic, graph and calendar checks directly against exported rows."""
import csv
import itertools
import math
import tempfile
import unittest
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import practice
import run

RESULTS=run.ROOT/"results"


def entries(name,folder=RESULTS):
    with (folder/name).open(newline="") as f:
        return list(csv.DictReader(f))


def key(row,n):
    return tuple(row.values())[:n]


class FacilityTests(unittest.TestCase):
    def test_frozen_controls(self):
        run.verify()
        self.assertEqual(run.controls(run.draws()),[
            ["SC-05.csv",12,0],["FS-01.csv",12,0],["routes.csv",72,0],
            ["FS-05.csv",20,0],["annual.csv",4000,0],["first_calendar.csv",1040,0]])
        with self.assertRaises(ValueError):
            run.check(run.SUP/"results/SC-05.csv",[])

    def test_all_mix_choices_and_funding(self):
        goods=entries("SC-05/inputs/packages.csv",run.SUP)
        costs=[[int(v) for k,v in r.items() if k!="item"] for r in goods]
        cases=entries("SC-05.csv")
        states=entries("substitutions.csv")
        self.assertEqual(len(set(key(r,4) for r in cases)),24)
        self.assertEqual(len(set(key(r,5) for r in states)),144)
        for case in cases:
            cap,half,charge=map(int,key(case,3))
            candidates=[]
            for choices in itertools.product(*(range(1+t[-1]//(1+half)) for t in costs)):
                if any(k>t[0] for k,t in zip(choices,costs)):
                    continue
                # Direct billing from a fresh combination for each disruption.
                outcomes={}
                for loss in ["none",*"ABCDE"]:
                    usd=grams=affected=0
                    for sku,x,(n,p,q,g,h,limit) in zip("ABCDE",choices,costs):
                        delivered=0 if loss==sku else x
                        affected+=x-delivered
                        usd+=(n-delivered)*p+delivered*q
                        grams+=(n-delivered)*g+delivered*h
                    usd+=affected*charge
                    outcomes[loss]=[affected,usd,grams,max(0,usd-cap),int(usd<=cap)]
                _,nom_usd,nom_mass,*_=outcomes["none"]
                max_usd=max(s[1] for s in outcomes.values())
                max_mass=max(s[2] for s in outcomes.values())
                protected=case["rule"]=="protected"
                if (max_usd if protected else nom_usd)<=cap:
                    rank=(max_mass if protected else nom_mass,nom_mass,nom_usd,choices)
                    candidates.append((rank,outcomes))
            rank,expected=sorted(candidates)[0]
            self.assertEqual(int(case["feasible"]),len(candidates))
            self.assertEqual(tuple(int(case[k]) for k in "ABCDE"),rank[-1])
            self.assertEqual(int(case["normal_usd"]),rank[2])
            self.assertEqual(int(case["normal_g"]),rank[1])
            self.assertEqual({r["loss"]:list(map(int,list(r.values())[5:]))
                              for r in states if key(case,4)==key(r,4)},expected)
            self.assertEqual(int(case["max_required_usd"]),max(s[1] for s in expected.values()))
            self.assertEqual(int(case["max_required_g"]),max(s[2] for s in expected.values()))
            self.assertEqual(int(case["gap_usd"]),max(s[3] for s in expected.values()))
            self.assertEqual(int(case["breaches"]),sum(1-s[4] for s in expected.values()))
            self.assertEqual(int(case["exposed_lots"]),max(s[0]*(1-s[4]) for s in expected.values()))

    def test_all_routes_by_distance_matrix(self):
        edges=entries("FS-01/inputs/edges.csv",run.FAC)
        pairs=entries("FS-01/inputs/trips.csv",run.FAC)
        journeys={key(r,6):r for r in entries("journeys.csv")}
        days=entries("workdays.csv")
        cases=entries("FS-01.csv")
        self.assertEqual((len(journeys),len(days),len(cases)),(576,96,12))
        for row in days:
            layout,mult,planned,extra=key(row,4)
            nodes="ABCDEFGH"
            d={(i,j):(0 if i==j else math.inf) for i in nodes for j in nodes}
            graph=defaultdict(dict)
            for edge in edges:
                a,b=edge["from"],edge["to"]
                if edge["type"]!="stairs" and a+b not in {planned,extra}:
                    d[a,b]=d[b,a]=graph[a][b]=graph[b][a]=int(edge[layout])
            for k in nodes:
                for i in nodes:
                    for j in nodes:
                        d[i,j]=min(d[i,j],d[i,k]+d[k,j])
            disconnected=total=longest=count=0
            for pair in pairs:
                origin,end=pair["from"],pair["to"]
                n=int(pair["journeys"])*(int(mult) if origin+end=="AF" else 1)
                count+=n
                r=journeys[(*key(row,4),origin,end)]
                length=d[origin,end]
                if math.isinf(length):
                    disconnected+=n
                    expected=["unavailable","-1","-1"]
                else:
                    path=origin
                    while path[-1]!=end:
                        u=path[-1]
                        path+=min(v for v,w in graph[u].items() if w+d[v,end]==d[u,end])
                    expected=[path,str(length),str(n*length)]
                    total+=n*length
                    longest=max(longest,length)
                self.assertEqual(list(r.values())[6:],[str(n),*expected])
            expected=[-1,count,disconnected,-1,-1] if disconnected else [total,count,0,round(total/count,6),longest]
            self.assertEqual(list(map(float,list(row.values())[4:])),expected)
        for case in cases:
            subset=[r for r in days if key(r,3)==key(case,3)]
            self.assertEqual(len(subset),8)
            failed=[int(r["disconnected"]) for r in subset if int(r["disconnected"])]
            worst=-1 if failed else max(int(r["daily_metres"]) for r in subset)
            self.assertEqual(list(map(int,list(case.values())[3:])),
                             [int(subset[0]["trips"]),int(subset[0]["daily_metres"]),len(failed),
                              max(failed,default=0),worst,int(not failed)])
        ET.parse(RESULTS/"routing.svg")

    def test_tie_and_stair_exclusion(self):
        edges=[(a,b,"corridor",1,1) for a,b in ("AC","CD","AB","BD")]+[("A","D","stairs",1,1)]
        self.assertEqual(run.route(edges,"East",[],"A","D"),(2,"ABD"))
        self.assertEqual(run.route(edges,"North",["CD","BD"],"A","D"),(-1,"unavailable"))

    def test_all_calendars_by_backlog(self):
        panel=defaultdict(list)
        for row in entries("FS-05/inputs/weeks.csv",run.FAC):
            n,w,u,t=map(int,row.values())
            panel[n].append((w,u,t))
        records={key(r,5):list(map(int,list(r.values())[5:])) for r in entries("years.csv")}
        weeks={key(r,5):list(map(int,list(r.values())[5:])) for r in entries("calendar.csv")}
        scores=entries("FS-05.csv")
        self.assertEqual((len(records),len(weeks),len(scores)),(12000,3120,60))
        for score in scores:
            interval,slope,price=map(int,key(score,3))
            mode=score["calendar"]
            totals=[]
            for n,year in panel.items():
                pending=visits=repairs=hours=due_count=closed=recovered=merges=peak=0
                age=-1
                for w,draw,duration in year:
                    due=int((w-1)%interval==0)
                    block=int(mode!="clear" and (w-1)%16 in (8,9))
                    due_count+=due
                    closed+=due*block
                    pending+=due
                    if block and mode=="skip":
                        pending=0
                    visit=int(pending>0 and not block)
                    saved=visit*(1-due)
                    extra=(pending-1)*visit
                    if visit:
                        pending=0
                    age=0 if visit else age+1
                    peak=max(peak,age)
                    limit=1+age*slope
                    repair=int(draw<=limit)
                    loss=2*visit+repair*duration
                    bill=150*visit+400*repair
                    recovered+=saved
                    merges+=extra
                    visits+=visit
                    repairs+=repair
                    hours+=loss
                    if n==1:
                        self.assertEqual(weeks[(*key(score,4),str(w))],
                            [due,block,visit,saved,extra,age,draw,limit,repair,repair*duration,loss,bill,bill+price*loss])
                bills=visits*150+repairs*400
                usd=bills+hours*price
                delta=usd-records[(*key(score,3),"clear",str(n))][-2]
                values=[visits,repairs,hours,bills,usd,delta]
                self.assertEqual(records[(*key(score,4),str(n))],values)
                totals.append(values)
            nv,nr,nh,nb,nt,nd=[sum(c)/200 for c in zip(*totals)]
            se=math.sqrt(sum((r[-1]-nd)**2 for r in totals)/(199*200))
            best=min((float(r["mean_usd"]),int(r["interval"])) for r in scores if key(r,4)[1:]==key(score,4)[1:])
            expected=[nt,nb,nh*price,nh,nv*2,nh-nv*2,nr,due_count,closed,recovered,merges,
                      nv,peak,nd,nd-1.96*se,nd+1.96*se,int(best[1]==interval)]
            self.assertEqual(list(map(float,list(score.values())[4:])),[round(x,6) for x in expected])

    def test_threshold_equality_and_no_reset_on_repair(self):
        panel=[[(1,1,1,4),(1,2,3,6),(1,3,6,8)]]
        values,example=run.evaluate(panel,list(run.calendar(4,"clear"))[:3],2,75)
        self.assertEqual(values,[[1,2,12,950,1850]])
        self.assertEqual([r[6] for r in example],[0,1,2])

    def test_reconstruction(self):
        with tempfile.TemporaryDirectory(dir=run.ROOT) as scratch:
            path=Path(scratch)
            run.run(path/"replay")
            def all_bytes(folder):
                return {f.name:f.read_bytes() for f in folder.iterdir()}
            self.assertEqual(all_bytes(RESULTS),all_bytes(path/"replay"))
            practice.build(path/"Practice.zip")
            self.assertEqual((path/"Practice.zip").read_bytes(),(run.ROOT/"Practice.zip").read_bytes())
            with ZipFile(path/"Practice.zip") as archive:
                self.assertEqual(sorted(archive.namelist()),sorted(["START_HERE.md",*run.INPUTS]))
                for k,v in run.INPUTS.items():
                    self.assertEqual(archive.read(k),v.read_bytes())
                self.assertEqual(archive.read("START_HERE.md"),(run.ROOT/"learn.md").read_bytes())


if __name__=="__main__":
    unittest.main()
