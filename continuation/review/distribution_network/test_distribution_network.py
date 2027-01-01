"""Back-check each result against independent calculations from the source tables."""
import csv
import math
import tempfile
import unittest
from collections import defaultdict,Counter
from itertools import product
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

import run
import practice

OUT=run.ROOT/"results"


def rows(name,src=OUT):
    with (src/name).open(newline="") as f:
        return list(csv.reader(f))[1:]


def indexed(name,width):
    data=rows(name)
    result={tuple(r[:width]):r[width:] for r in data}
    if len(result)!=len(data):
        raise ValueError("Duplicate keys")
    return result


class NetworkTests(unittest.TestCase):
    def test_earlier_pilots(self):
        run.verify()
        areas,travel,calls,jobs=run.inputs()
        for name,tables,n in (("CP-05",run.prior_cp(areas),90),("OR-04",run.prior_or4(calls,travel),120),
                              ("OR-05",run.prior_or5(jobs),264)):
            self.assertEqual(sum(r[1] for r in run.compare(name,tables)),n)
        with self.assertRaises(ValueError):
            run.compare("CP-05",([],[]))

    def test_allocations_by_explicit_five_state_enumeration(self):
        raw=rows("CP-05/inputs/areas.csv",run.SRC)
        names=[r[0] for r in raw]
        demands=[int(r[3]) for r in raw]
        # Exact common integer denominator for ordinary and enlarged needs.
        den=math.lcm(*demands,*(n+4 for n in demands))
        decisions=indexed("CP-05.csv",4)
        ledger=indexed("areas.csv",6)
        self.assertEqual((len(decisions),len(ledger)),(36,720))
        for fee,held in product((1,2),(0,2,4)):
            feasible=[]
            for qty in product(*(range(n+1) for n in demands)):
                spent=held*5
                for r,k in zip(raw,qty):
                    if k>0:
                        spent+=int(r[4])*k+int(r[5])*(fee if r[0]=="East" else 1)
                if spent>150:
                    continue
                worst=share=0
                for shock in range(-1,4):
                    for i,(k,n) in enumerate(zip(qty,demands)):
                        required=n+4*(shock==i)
                        missing=required-k-(held if i==shock and k else 0)
                        worst=max(worst,missing)
                        share=max(share,missing*(den//required))
                feasible.append((qty,spent,worst,share))
            for cap,obj in product((45,95,150),("gap","ratio")):
                key=(str(cap),str(fee),str(held),obj)
                allowed=[v for v in feasible if v[1]<=cap]
                subset=allowed
                for f in (lambda v:v[2 if obj=="gap" else 3],lambda v:-sum(v[0]),
                          lambda v:v[2],lambda v:v[1],lambda v:v[0]):
                    keep=min(map(f,subset))
                    subset=[v for v in subset if f(v)==keep]
                vector,spend,gap,share=subset[0]
                ordinary=max(n-k for n,k in zip(demands,vector))
                self.assertEqual(list(map(float,decisions[key])),
                    [*vector,spend,sum(vector),ordinary,gap,round(share/den,6),vector.count(0),len(allowed)])
                for surge in ["none",*names]:
                    release=held if surge!="none" and vector[names.index(surge)] else 0
                    for i,name in enumerate(names):
                        k=vector[i]
                        need=demands[i]+4*(surge==name)
                        extra=release if surge==name else 0
                        unmet=need-k-extra
                        self.assertEqual(list(map(float,ledger[(*key,surge,name)])),[
                            *map(int,raw[i][1:3]),need,k,extra,k+extra,unmet,round(unmet/need,6),held-release])

    def test_each_order_using_token_timelines(self):
        matrix={base:dict(zip("NCS",map(int,t))) for base,*t in rows("OR-04/inputs/travel.csv",run.SRC)}
        calls={int(i):(int(m),z,int(d)) for i,m,z,d in rows("OR-04/inputs/calls.csv",run.SRC)}
        scenarios=indexed("OR-04.csv",3)
        orders=indexed("orders.csv",4)
        events=indexed("responses.csv",5)
        self.assertEqual((len(scenarios),len(orders),len(events)),(18,672,6048))
        for key,value in scenarios.items():
            bases=key[0].split("+")
            factor,w=map(int,key[1:])
            releases={i:m if not w else m+(-m)%w for i,(m,z,d) in calls.items()}
            count=math.prod(math.factorial(n) for n in Counter(releases.values()).values())
            recorded={k[3]:vals for k,vals in orders.items() if k[:3]==key}
            self.assertEqual(len(recorded),count)
            details=[]
            for order,stats in recorded.items():
                sequence=list(map(int,order.split("-")))
                self.assertEqual(sorted(sequence),sorted(calls))
                self.assertEqual([releases[i] for i in sequence],sorted(releases.values()))
                busy=[[],[]]
                holds=waiting=0
                times=defaultdict(list)
                for i in sequence:
                    t,z,stop=calls[i]
                    release=releases[i]
                    # Advance the queue one minute at a time until a token is available.
                    depart=release
                    while all(q and q[-1]>depart for q in busy):
                        depart+=1
                    eligible=[j for j,q in enumerate(busy) if not q or q[-1]<=depart]
                    token=min(eligible,key=lambda j:matrix[bases[j]][z])
                    base=bases[token]
                    drive=factor*matrix[base][z]
                    come=depart+drive
                    back=come+stop+drive
                    busy[token].append(back)
                    times[z].append(come-t)
                    holds+=release-t
                    waiting+=depart-release
                    self.assertEqual(events[(*key,order,str(i))],list(map(str,[
                        t,z,stop,token+1,base,depart,come,back,come-t,release,release-t,depart-release,drive])))
                means=[sum(times[z])/len(times[z]) for z in "NCS"]
                peak=max(max(v) for v in times.values())
                # Nine calls imply pooled nearest-rank p90 always equals peak.
                self.assertEqual(list(map(float,stats)),[round(max(means),6),*[round(x,6) for x in means],
                                                        peak,peak,waiting,holds])
                details.append((max(means),order,means,peak,waiting,holds))
            winner=max(r[0] for r in details)
            witness=min(r for r in details if r[0]==winner)
            p=max(r[3] for r in details)
            expected=[count,round(min(r[0] for r in details),6),round(winner,6),p,p,witness[5],
                      min(r[4] for r in details),max(r[4] for r in details)]
            self.assertEqual(list(map(float,value[:8])),expected)
            self.assertEqual(value[8],witness[1])
            self.assertEqual(list(map(float,value[9:])),[round(x,6) for x in witness[2]])

    def test_all_reservations_from_committed_history(self):
        jobs=rows("OR-05/inputs/requests.csv",run.SRC)
        scenarios=indexed("OR-05.csv",4)
        trace=indexed("slots.csv",5)
        self.assertEqual((len(scenarios),len(trace)),(72,720))
        for key,score in scenarios.items():
            block,trip,lag=map(int,key[:3])
            rule=key[3]
            original={"A":0,"B":block}
            waits={"A":0,"B":0}
            baseline={"A":0,"B":0}
            history=[]
            longest=checks=vetoes=non_gain=0
            for i,s,minute,d in jobs:
                t,duration=int(minute),int(d)
                base_start=max(t,original[s])
                original[s]=base_start+duration
                baseline[s]+=base_start-t
                local=max([t,block if s=="B" else 0]+[f for o,r,k,l,f in history if k==s])
                chosen=s
                shown=predicted=actual=left=""
                checked=veto=bad=travel=0
                start=local
                if s=="A":
                    visible=[f for o,r,k,l,f in history if k=="B" and (o=="A" or r<=t-lag)]
                    shown=max([block,*visible])
                    vehicle=max([t]+[l+2*trip for o,r,k,l,f in history if o!=k])
                    predicted=max(vehicle+trip,shown)
                    actual=max([vehicle+trip,block]+[f for o,r,k,l,f in history if k=="B"])
                    if rule=="check" and predicted<local:
                        checked=1
                        veto=int(actual>=local)
                    routed=(rule=="check" and actual<local) or (rule=="report" and predicted<local)
                    if routed:
                        chosen="B"
                        left=vehicle
                        start=actual
                        travel=trip
                        bad=int(actual>=local)
                finish=start+duration
                history.append((s,t,chosen,left,finish))
                elapsed=start-t
                waits[s]+=elapsed
                longest=max(longest,elapsed)
                checks+=checked
                vetoes+=veto
                non_gain+=bad
                self.assertEqual(trace[(*key,i)],list(map(str,[s,t,duration,chosen,left,start,finish,elapsed,
                                                              local,shown,predicted,actual,checked,veto,bad,travel])))
            total=sum(waits.values())
            moves=sum(o!=k for o,r,k,l,f in history)
            self.assertEqual(list(map(int,score)),[sum(baseline.values())-total,total,waits["B"]-baseline["B"],
                moves,longest,*waits.values(),waits["A"]-baseline["A"],moves*trip,checks,vetoes,non_gain])

    def test_equal_finish_and_exact_message_deadline(self):
        jobs=[(1,"B",0,4),(2,"A",0,4),(3,"A",2,1)]
        due=run.network(jobs,0,1,2,"report")[-1]
        late=run.network(jobs,0,1,3,"report")[-1]
        veto=run.network(jobs,0,1,3,"check")[-1]
        self.assertEqual((due[4],due[10],due[11]),("A",4,4))
        self.assertEqual((late[4],late[10],late[15]),("B",0,1))
        self.assertEqual((veto[4],veto[14]),("A",1))

    def test_maps(self):
        for name in ("coverage","network","distribution"):
            root=ElementTree.parse(OUT/(name+".svg")).getroot()
            self.assertGreater(len(root.findall("{http://www.w3.org/2000/svg}text")),15)

    def test_byte_regeneration(self):
        with tempfile.TemporaryDirectory(dir=run.ROOT) as tmp:
            path=Path(tmp)
            run.run(path/"copy")
            compare=lambda p:{f.name:f.read_bytes() for f in p.iterdir()}
            self.assertEqual(compare(OUT),compare(path/"copy"))
            practice.build(path/"Practice.zip")
            self.assertEqual((path/"Practice.zip").read_bytes(),(run.ROOT/"Practice.zip").read_bytes())
            with ZipFile(path/"Practice.zip") as archive:
                self.assertEqual(archive.namelist(),sorted(["START_HERE.md",*run.INPUTS]))
                self.assertEqual(archive.read("START_HERE.md"),(run.ROOT/"learn.md").read_bytes())
                for s in run.INPUTS:
                    self.assertEqual(archive.read(s),(run.SRC/s).read_bytes())


if __name__=="__main__":
    unittest.main()
