"""Independent cross-product, allocation and event-accounting calculations."""
import csv
import tempfile
import unittest
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from zipfile import ZipFile

import practice
import run

OUT=run.ROOT/"results"


def data(path):
    with path.open(newline="") as f:
        return list(csv.reader(f))[1:]


def index(name,width):
    rows=data(OUT/(name+".csv"))
    table={tuple(r[:width]):r[width:] for r in rows}
    if len(rows)!=len(table):
        raise ValueError("Duplicate keys")
    return table


def num(f):
    return f"{float(f):.8f}"


class Checks(unittest.TestCase):
    def test_anchors(self):
        run.verify()
        groups,posts=run.sources()
        rows=run.historical_people(groups)+run.historical_money(posts)
        self.assertEqual(sum(r[1] for r in rows),4804)
        self.assertEqual(sum(r[2] for r in rows),0)
        with self.assertRaises(ValueError):
            run.compare(run.COHORT,[])

    def test_cross_product_and_signs(self):
        source=data(run.COHORT)
        counts=[int(g[2]) for g in source]
        departures=[int(g[3]) for g in source]
        schedules=index("A04",3)
        ledger=index("allocations",7)
        self.assertEqual((len(schedules),len(ledger)),(768,4488))
        groups=defaultdict(list)
        for m in range(16):
            for nlow,slow in product(range(m+1),repeat=2):
                allocations=(nlow,m-nlow,slow,m-slow)
                h=2*m-nlow-slow
                totals=[a+b for a,b in zip(departures,allocations)]
                self.assertTrue(all(x<=y for x,y in zip(totals,counts)))
                n,s=[100*F(totals[i+1]*counts[i]-totals[i]*counts[i+1],counts[i]*counts[i+1]) for i in (0,2)]
                pooled=F(100*(totals[1]+totals[3]-totals[0]-totals[2]),500)
                for q in (1,2,3):
                    key=tuple(map(str,[m,h,q*25]))
                    standard=F(q*n+(4-q)*s,4)
                    groups[key].append((standard,allocations[1],pooled))
                    self.assertEqual(ledger[key+tuple(map(str,allocations))],list(map(num,(n,s,pooled,standard))))
        self.assertEqual(groups.keys(),schedules.keys())
        for key,values in groups.items():
            merits=[c for c,x,p in values]
            lo,hi=min(merits),max(merits)
            first=lambda f:min((x for c,x,p in values if c==f),default=-1)
            self.assertEqual(len({p for c,x,p in values}),1)
            self.assertEqual(schedules[key],list(map(str,[len(values),num(F(13,5)),num(-1),num(values[0][2]),
                         num(lo),num(hi),first(lo),first(hi),first(0),int(lo<0),int(0 in merits),int(hi>0)])))

    def test_item_bounds_and_failure(self):
        rows=data(run.COHORT)
        fields=[tuple(map(int,r[2:])) for r in rows]
        totals=[sum(c) for c in zip(*fields)]
        N,E,R,Y=totals
        for n,e,r,y in fields:
            for k in range(y,n-r+y+1):
                self.assertGreaterEqual(min(k,n-k),e+15)
        table=index("item",2)
        self.assertEqual(len(table),32)
        for key,row in table.items():
            m,j=map(int,key)
            computed=[E,E+2*m]
            for change in (0,2*m):
                rates=[F(100*((j+x)*N-(E+change)*k),k*(N-k))
                       for k in range(Y,N-R+Y+1) for x in range(change+1)]
                lo,hi=min(rates),max(rates)
                computed.extend([num(lo),num(hi),"unresolved" if lo<=0<=hi else "positive" if lo>0 else "negative"])
            self.assertEqual(row,list(map(str,computed)))
        with self.assertRaises(ValueError):
            run.support([("thin",100,3,20,4)],2)
        with self.assertRaises(ValueError):
            run.gap(10,2,9,0)

    def test_all_cash_rows_from_baseline_changes(self):
        # Generate the unaltered calendar first, then perform local event edits.
        posts={k:(int(t),reason,int(c)) for k,t,reason,c in data(run.VACANCIES)}
        ledger=index("calendar",8)
        summary=index("G14",9)
        pairs=index("matched",8)
        self.assertEqual((len(ledger),len(summary),len(pairs)),(20784,1008,336))
        checked=set()
        for d,cap,train in product((6,12),(40,120),(0,40)):
            end=51+d
            for s,t,u in product(posts,repeat=3):
                sw,sr,sfee=posts[s]
                tw,tr,tfee=posts[t]
                uw,ur,ufee=posts[u]
                if len({s,t,u})<3 or sr!='voluntary' or ur!='voluntary' or sw-tw not in range(1,d):
                    continue
                key=tuple(map(str,[s,t,u,d,cap,train]))
                totals={}
                for rule in ("baseline","stay","reuse","restart"):
                    costs=[0]*7
                    for w in range(1,end+1):
                        active={k for k,(e,why,v) in posts.items() if w in range(e,e+d)}
                        fees=sum(v for e,why,v in posts.values() if e==w)
                        hires=sum(e+d==w for e,why,v in posts.values())
                        moves=0
                        if rule!="baseline":
                            for retained in (s,u):
                                active.discard(retained)
                                e,why,v=posts[retained]
                                fees-=v*(e==w)
                                hires-=int(e+d==w)
                        if rule in ("reuse","restart") and w>=sw:
                            active.discard(t)
                            moves=int(w==sw)
                            if rule=="reuse":
                                if w<tw+d:
                                    active.add(s)
                            else:
                                if w<sw+d:
                                    active.add(s)
                                hires+=int(w==sw+d)-int(w==tw+d)
                                fees+=sfee*(sw==w)
                        ordered=sorted(active,key=lambda k:posts[k][0])
                        cheap="".join(ordered[:cap//40])
                        costly="".join(ordered[cap//40:])
                        tuition=1800*hires+45*train*moves
                        amount=fees+tuition+500*len(ordered)+700*len(costly)
                        change=[hires,moves,fees,tuition,len(cheap)*40,len(costly)*40,amount]
                        line=key+(rule,str(w))
                        self.assertEqual(ledger[line],[cheap,costly,*map(str,change)])
                        checked.add(line)
                        costs=[x+y for x,y in zip(costs,change)]
                        if w in (52,end):
                            totals[rule,w]=costs
                    self.assertEqual(costs[0],8 if rule=="baseline" else 6)
                for price,horizon in product((16000,24000),(52,end)):
                    base=totals["baseline",horizon][-1]
                    k=key+(str(price),str(horizon))
                    nets=[]
                    for rule in ("stay","reuse","restart"):
                        components=totals[rule,horizon]
                        gross=base-components[-1]
                        net=gross-price
                        nets.append(net)
                        expected=[2,1+int(rule=="stay"),*components,base,gross,net,int(net>=0)]
                        self.assertEqual(list(map(int,summary[k+(rule,)])),expected)
                    stay,reuse,restart=nets
                    self.assertEqual(stay-reuse,train*45)
                    self.assertEqual(list(map(int,pairs[k])),[*nets,train*45,reuse-restart,int(reuse<0<=stay),int(restart<0<=stay)])
        self.assertEqual(len(checked),len(ledger))

    def test_boundaries(self):
        groups,posts=run.sources()
        # E exits exactly when D's scheduled recruitment closes.
        for pair in [("E","D"),("A","A"),("A","B")]:
            with self.assertRaises(ValueError):
                run.shifts(posts,6,(),(*pair,"restart"))
        with self.assertRaises(ValueError):
            run.contrasts(groups,[0,-1,2,0])
        key=("B","A","D","6","40","40","16000","52")
        self.assertEqual(index("matched",8)[key],["4600","2800","-2800","1800","5600","0","1"])

    def test_regeneration_and_packet(self):
        with tempfile.TemporaryDirectory(dir=run.ROOT) as scratch:
            tmp=Path(scratch)
            run.run(tmp/"fresh")
            dump=lambda p:{f.name:f.read_bytes() for f in p.iterdir()}
            self.assertEqual(dump(OUT),dump(tmp/"fresh"))
            practice.build(tmp/"kit.zip")
            self.assertEqual((tmp/"kit.zip").read_bytes(),(run.ROOT/"Practice.zip").read_bytes())
            with ZipFile(tmp/"kit.zip") as z:
                self.assertEqual(z.namelist(),["START_HERE.md","cohorts.csv","openings.csv"])
                for name,source in zip(z.namelist(),[run.ROOT/"learn.md",run.COHORT,run.VACANCIES]):
                    self.assertEqual(z.read(name),source.read_bytes())
                self.assertTrue(all(not m.comment and not m.extra for m in z.infolist()))


if __name__=="__main__":
    unittest.main()
