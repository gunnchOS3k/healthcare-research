"""Alternate event schedules, relief search and full offline replay."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from itertools import product
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

from zipfile import ZipFile

import run
import practice

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1]/"researchoffice"


def read(path):
    with path.open(newline="") as f:
        return [[int(x) if x.isdigit() else x for x in row] for row in list(csv.reader(f))[1:]]


def rows(name):
    return read(ROOT/"results"/(name+".csv"))


def group(name,n=5):
    result = defaultdict(list)
    for r in rows(name):
        result[tuple(r[:n])].append(tuple(r[n:]))
    return result


JOBS = {p:(w,d,t) for p,_,_,_,w,d,t in read(SOURCE/"RA-01/inputs/startups.csv")}
FILES = {(p,v):(a,i,j,k) for p,v,a,i,j,k in read(SOURCE/"RA-04/inputs/documents.csv")}
WEEKS = read(SOURCE/"RA-03/inputs/quarter.csv")


def lives(lag,active=True):
    for (p,v),(day,copy,scope,note) in FILES.items():
        if v>1 and not active:
            continue
        retire = FILES.get((p,v+1),(31,))[0] if active else 31
        release = max(day,copy,scope+lag,note) if min(copy,scope,note)>0 else 0
        yield p,v,day,retire,release


def blocks(week,teach,added,stress):
    w,h,c,n = week
    balance = h+added-c-(8 if stress and w in (4,8,12) else 0)
    return max(-balance,0),max(teach-max(balance,0),0),max(0,balance-teach)//4


def score(path,weeks,teach,stress):
    a,b,back,wait = 0,0,0,0
    for w,h in zip(weeks,path):
        service,teaching,free = blocks(w,teach,h,stress)
        a += service
        b += teaching
        back = max(0,back+w[3]-free)
        wait += back
    return a,b,back,wait,sum(x*x for x in path),path


def backward(teach,stress):
    choices = [[blocks(w,teach,h,stress) for h in range(0,29,4)] for w in WEEKS]
    @lru_cache(None)
    def best(i,remaining,back):
        if i==13:
            return 0,0,back,0,0,()
        scores = []
        for unit in range(max(0,remaining-7*(12-i)),min(7,remaining)+1):
            service,teaching,blocks_free = choices[i][unit]
            queue = max(0,back+WEEKS[i][3]-blocks_free)
            sg,tg,left,delay,sq,path = best(i+1,remaining-unit,queue)
            scores.append((sg+service,tg+teaching,left,delay+queue,sq+16*unit*unit,(unit*4,)+path))
        return min(scores)
    return best


class Office(unittest.TestCase):
    def test_input_only(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            archive = Path(tmp)/"new.zip"
            practice.build(archive)
            self.assertEqual(archive.read_bytes(),(ROOT/"Practice.zip").read_bytes())
            with ZipFile(archive) as z:
                names = {"design.md","lesson.md"}
                for path in SOURCE.glob("RA-*/inputs/*.csv"):
                    name = str(path.relative_to(SOURCE))
                    self.assertIn("("+name+")",z.read("lesson.md").decode())
                    self.assertEqual(path.read_bytes(),z.read(name))
                    names.add(name)
                self.assertEqual(set(z.namelist()),names)

    def test_pilots_and_bytes(self):
        self.assertEqual(rows("controls"),[["RA-01",24,0],["launch",288,0],["RA-03",12,0],
                                           ["calendar",156,0],["RA-04",10,0],["documents",120,0]])
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            replay = Path(tmp)/"new"
            run.main(replay)
            saved = ROOT/"results"
            self.assertEqual(sorted(p.name for p in saved.iterdir()),sorted(p.name for p in replay.iterdir()))
            for f in saved.iterdir():
                self.assertEqual(f.read_bytes(),(replay/f.name).read_bytes(),f.name)

    def test_all_setup_reservations(self):
        # Reserve all future work at assignment. Trim actual shifts at supersession only.
        setups,shifts,keyed = group("setups"),group("shifts"),group("RA-01")
        self.assertEqual(len(keyed),80)
        for key,(summary,) in keyed.items():
            version,lag,order,closed,plan = key
            open_days = [d for d in range(1,31) if d!=9 or not closed]
            first = {"one":31,"two":1,"day3":3,"day7":7,"day12":12}[plan]
            extra = [d for d in open_days if d>=first][:(30 if plan=="two" else 8)]
            spans = list(lives(lag,version=="active"))
            expected = {(d,s):("",0,0) for s,dates in enumerate([open_days,extra],1) for d in dates}
            assigned = {}
            for (day,seat) in sorted(expected):
                if expected[day,seat][0]:
                    continue
                available = [d for d in (open_days if seat==1 else extra) if d>=day]
                jobs = []
                for p,v,a,b,doc in spans:
                    funds,duration,target = JOBS[p]
                    if doc and max(doc,funds)<=day<b and (p,v) not in assigned:
                        if seat==2 and plan!="two" and duration>len(available):
                            continue
                        jobs.append((target if order=="target" else max(doc,funds),p,v,b,duration))
                if jobs:
                    _,p,v,b,duration = min(jobs)
                    actual = [d for d in available[:duration] if d<b]
                    for d in actual:
                        expected[d,seat] = p,v,6
                    assigned[p,v] = seat,actual
            self.assertEqual(sorted(shifts[key]),sorted((d,s,*v) for (d,s),v in expected.items()))
            tally = Counter()
            details = []
            for p,v,a,b,docs in spans:
                funds,n,due = JOBS[p]
                ready = max(funds,docs) if docs else 0
                seat,dates = assigned.get((p,v),(0,[]))
                start = dates[0] if dates else 0
                finish = dates[-1] if len(dates)==n else 0
                waiting = max(0,(start or b)-ready) if ready else 0
                pause = int(closed and 0<start<9<min(b,finish or 31))
                label = ""
                if a<=due<b:
                    def possible(day):
                        return day and sum(day<=d<=due for d in open_days)>=n
                    if 0<finish<=due:
                        label = "timely"
                    elif not possible(a):
                        label = "activation"
                    elif not possible(docs):
                        label = "documents"
                    elif not possible(funds):
                        label = "worksheet"
                    else:
                        label = "competition"
                    tally[label]+=1
                if b==31:
                    tally["done" if finish else "hold" if not ready or ready>30 else "open"]+=1
                else:
                    tally["retired"]+=6*len(dates)
                tally["hours"]+=6*len(dates)
                tally["wait"]+=waiting
                tally["pause"]+=pause
                details.append((p,v,a,docs,funds,ready,due,n,seat,start,finish,len(dates),waiting,pause,b%31,label))
            self.assertEqual(sorted(setups[key]),sorted(details))
            self.assertEqual(summary,tuple(tally[k] for k in ("timely","activation","documents","worksheet",
                          "competition","done","hold","open","wait","pause"))+
                          (6*len(expected),tally["hours"],tally["retired"],6*len(expected)-tally["hours"]))

    def test_document_tracker(self):
        tracker = rows("tracker")
        self.assertEqual(len(tracker),720)
        for lag,d,p,v,*flags in tracker:
            applicable = [(u,a,b+lag if b else 0,c) for (packet,u),(start,a,b,c) in FILES.items()
                          if p==packet and start<=d]
            latest = max(applicable)
            absent = [int(x==0 or x>d) for x in latest[1:]]
            first = next((k for k,z in enumerate(absent,1) if z),0)
            mixed = all(any(0<row[k]<=d for row in applicable) for k in (1,2,3))
            self.assertEqual(v,latest[0])
            self.assertEqual(flags,[*absent,first,int(bool(first) and mixed)])

    def test_all_document_transfers(self):
        # Compute first eligible scan directly. Fill the earliest available slot for each due item.
        events,keyed = group("handoffs"),group("RA-04")
        self.assertEqual(len(keyed),108)
        for key,(summary,) in keyed.items():
            lag,scan,travel,slots,cleanup = key
            tickets = []
            for p,v,start,stop,complete in lives(lag):
                if complete>=stop:
                    complete = 0
                queued = ((complete+scan-1)//scan)*scan
                if queued>=stop:
                    queued = 0
                tickets.append((queued+travel if queued else 0,p,v,start,stop,complete,queued))
            daily = Counter()
            expected = []
            states,actions = Counter(),Counter()
            waiting = old_sent = old_pending = 0
            for due,p,v,start,stop,complete,queued in sorted(tickets):
                day,action = 0,"none"
                if queued:
                    possible = next((d for d in range(due,31) if daily[d]<slots),31)
                    if cleanup=="daily" and stop<=possible and stop<31:
                        action,day = "removed",stop
                    elif possible<=30:
                        action,day = ("blocked" if stop<=possible else "sent"),possible
                        daily[day]+=1
                    else:
                        action = "pending"
                state = "retired" if stop!=31 else "held" if not complete else "unscanned" if not queued else (
                    "sent" if action=="sent" else "transit" if due>30 else "queued")
                delay = (min(day or 31,stop)-complete) if complete else 0
                expected.append((p,v,start,complete,queued,due,day,action,stop%31,delay,state))
                states[state]+=1
                actions[action]+=1
                waiting+=delay
                old_sent+=int(stop<31 and action=="sent")
                old_pending+=int(stop<31 and action=="pending")
            self.assertEqual(sorted(events[key]),sorted(expected))
            self.assertEqual(summary,tuple(states[k] for k in ("sent","held","unscanned","transit","queued"))+
                             (waiting,sum(daily.values()),actions["blocked"],actions["removed"],old_sent,old_pending))

    def test_small_complete_search(self):
        short = run.read("RA-03","quarter")[:4]
        for teaching,absent in product((8,16,24),(False,True)):
            reference = {}
            for path in product(range(0,13,4),repeat=4):
                value = score(path,WEEKS[:4],teaching,absent)
                paid = sum(path)
                reference[paid] = min(reference.get(paid,value),value)
            self.assertEqual(run.optimize(short,teaching,absent,48,12),reference)

    def test_backwards_all_rosters(self):
        weeks,keyed = group("weeks",4),group("RA-03",4)
        self.assertEqual(len(keyed),108)
        optimal = {}
        for teaching,plan in product((8,16,24),("normal","stress")):
            solve = backward(teaching,plan=="stress")
            for budget in range(0,261,52):
                optimal[teaching,plan,budget] = solve(0,budget//4,0)[-1]
            solve.cache_clear()
        for key,(summary,) in keyed.items():
            teaching,budget,plan,actual = key
            path = (budget//13,)*13 if plan=="even" else optimal[teaching,plan,budget]
            self.assertEqual(tuple(w[-1] for w in weeks[key]),path)
            self.assertEqual(sum(path),budget)
            arrived,served = [],0
            expected = []
            for w,h in zip(WEEKS,path):
                week,base,service,requested = w
                arrived.extend([week]*requested)
                stress = actual=="stress"
                gap,miss,capacity = blocks(w,teaching,h,stress)
                paid = base+h-8*(stress and week in (4,8,12))
                free = paid-service+gap-teaching+miss
                use = min(len(arrived)-served,capacity)
                served+=use
                age = week-arrived[served]+1 if served<len(arrived) else 0
                expected.append((week,paid,service-gap,gap,teaching-miss,miss,free,4*use,free%4,
                                 capacity-use,len(arrived)-served,age,h))
            self.assertEqual(weeks[key],expected)
            sums = [sum(column) for column in zip(*expected)]
            self.assertEqual(summary,(*sums[1:9],len(arrived)-served,45*budget,int(sums[3]+sums[5]==0),
                                      sums[10],sums[9]*4,max(path)))

    def test_edges(self):
        with self.assertRaises(ValueError):
            run.optimize([],16,True,17)
        with self.assertRaises(ValueError):
            run.handoff({},1,0,0,"daily")
        with self.assertRaises(ValueError):
            run.launch([],{},"active",0,"ready",1,"day9")
        plot = ElementTree.parse(ROOT/"results"/"tradeoff.svg")
        self.assertEqual(len(plot.findall(".//{*}circle")),18)
        self.assertEqual(len(plot.findall(".//{*}polyline")),6)
        strained = sum(not r[14] for r in rows("RA-03") if r[1]==156)
        self.assertEqual(len([c for c in plot.findall(".//{*}circle") if c.get("fill")=="white"]),strained)


if __name__=="__main__":
    unittest.main()
