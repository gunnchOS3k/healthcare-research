"""Independent event reconstructions and exact tiny enumerations."""
from collections import Counter,defaultdict,deque
from itertools import product,combinations_with_replacement
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile
import csv
import unittest

import run
import practice

ROOT = Path(__file__).resolve().parent
TABLES = ROOT/"results"
PILOT = ROOT.parents[1]/"transport"


def read(path):
    with path.open(newline="") as f:
        return list(csv.reader(f))[1:]


def group(name,n):
    result = defaultdict(list)
    for row in read(TABLES/(name+".csv")):
        result[tuple(row[:n])].append(row[n:])
    return result


def words(items):
    return "|".join(map(str,items))


class Tests(unittest.TestCase):
    def test_original_and_replay(self):
        self.assertEqual(read(TABLES/"controls.csv"),[[k,str(n),"0"] for k,n in
                         (("HC-01",504),("curves",42),("HC-02",36),("timeline",36),("HC-03",40))])
        with TemporaryDirectory(dir=ROOT) as tmp:
            folder = Path(tmp)/"fresh"
            run.main(folder)
            self.assertEqual(sorted(p.name for p in folder.iterdir()),sorted(p.name for p in TABLES.iterdir()))
            for p in TABLES.iterdir():
                self.assertEqual(p.read_bytes(),(folder/p.name).read_bytes(),p.name)

    def test_exhaustive_frames(self):
        keyed,log = group("HC-01",5),group("frames",5)
        self.assertEqual(len(keyed),168)
        for key,(summary,) in keyed.items():
            lost,shape,hist,lag,rule = key
            stride = 1 if shape=="Burst" else 2
            finish,base,uses,ineffective,delay = [],[],0,0,0
            self.assertEqual(len(log[key]),12)
            for start,row in enumerate(log[key]):
                frames = [set(range(i,i+4)) for i in (0,4,8)]
                deadlines = [j+int(lag) for j in (3,7,11)]
                lost_set = set((start+stride*j)%12 for j in range(int(lost)))
                missing = [g & lost_set for g in frames]
                baseline = sum(len(m)==0 for m in missing)
                choices = [-1]+sorted(v for v in lost_set if v>=12-int(hist))
                # Enumerate all two-position schedules. Compare complete counts and target ordering.
                candidates = []
                for x,y in product(choices,repeat=2):
                    actions = [p for p in (x,y) if p>=0]
                    if len(set(actions))!=len(actions):
                        continue
                    if any(p!=-1 and deadlines[p//4]<t for t,p in enumerate((x,y),12)):
                        continue
                    restored = [i for i,g in enumerate(missing) if g and g<=set(actions)]
                    costs = sum(max(t for t,p in enumerate((x,y),12) if p in missing[i])-(i*4+3) for i in restored)
                    waste = sum(p//4 not in restored for p in actions)
                    lex = tuple(p if p!=-1 else 100 for p in (x,y))
                    # For the tested clocks each feasible retry can still meet the report deadline.
                    rank = lex if rule=="oldest" else (-len(restored),waste,len(actions),lex)
                    candidates.append((rank,x,y,restored,costs,waste,len(actions)))
                _,x,y,restored,cost,waste,used=min(candidates)
                expected=[start,words(sorted(lost_set)),baseline,x,y,baseline+len(restored),
                          words("R"+str(i+1) for i in restored),used,waste,cost]
                self.assertEqual(row,list(map(str,expected)),(key,start))
                base.append(baseline)
                finish.append(baseline+len(restored))
                uses+=used
                ineffective+=waste
                delay+=cost
            expected = [12,sum(base)/12,sum(finish)/12,min(finish),sum(finish)-sum(base),uses,ineffective,delay]
            for a,b in zip(summary,expected):
                self.assertAlmostEqual(float(a),b,delta=5.1e-9)

    def test_cohorts_and_age(self):
        keyed,blocks,jobs = group("HC-02",5),group("blocks",4),group("corrections",4)
        self.assertEqual(len(keyed),96)
        for key,(summary,) in keyed.items():
            shift,duration,profile,priority,target = key
            n = 1 if shift=="midday" else 2
            outage = [(m,i) for m in range(-int(duration),0) for i in range(1,n+1)]
            waiting = deque(outage)
            events,ledger = [],[]
            end = 0
            while waiting or end<60:
                open_count = len(waiting)
                batch = [(end,j) for j in range(1,11)]
                if priority=="current":
                    waiting.extendleft(reversed(batch))
                else:
                    waiting.extend(batch)
                end+=10
                extra = (5 if profile=="even" and end<=60 else 10 if
                         (profile=="front" and end<=30 or profile=="back" and 30<end<=60) else 0)
                supply = 15+extra-5*(shift=="change" and end==10)
                use = min(supply,len(waiting))
                for _ in range(use):
                    t,i = waiting.popleft()
                    events.append([t,i,"outage" if t<0 else "new" if t<60 else "later",end,end-t])
                ages = [end-t for t,i in waiting]
                ledger.append([end//10,end,open_count,10,extra,supply,use,supply-use,len(waiting),
                               sum(t<0 for t,i in waiting),max(ages,default=0),
                               sum(age>30 for age in ages),sum(age>60 for age in ages)])
                self.assertLess(end,1000)
            self.assertEqual([list(map(str,x)) for x in ledger],blocks[key[:4]])
            self.assertEqual([list(map(str,x)) for x in events],jobs[key[:4]])
            sample = [r for r in events if r[2]!="later"]
            late = [r for r in sample if r[-1]>int(target)]
            self.assertEqual(len(sample),len(outage)+60)
            stats = [len(outage),len(sample),0 if profile=="base" else 30,next(r[1] for r in ledger if r[8]==0),
                     ledger[5][8],sum(r[8]>0 for r in ledger[:6]),sum(r[7] for r in ledger[:6]),
                     sum(r[2]=="outage" for r in late),sum(r[2]=="new" for r in late),len(late),
                     max(r[-1] for r in sample),sum(r[-1] for r in sample)]
            self.assertEqual(summary,list(map(str,stats)))

    def test_possible_message_multisets(self):
        original = [tuple(row) for row in read(PILOT/"HC-03/inputs/changes.csv")]
        keys = [row[:3] for row in original]
        kinds = [(*k,a) for k,a in product(keys,"RC")]
        keyed,detail = group("HC-03",4),group("events",4)
        self.assertEqual(len(keyed),128)
        # Independent finite enumeration over multiplicities of eight key/action pairs.
        options = {}
        for length in (4,5,6):
            options[length] = [items for items in combinations_with_replacement(kinds,length)
                               if len(items)-len(set(items))<2 and len({row[:3] for row in items})>=3]
        exact = defaultdict(list)
        for key,(summary,) in keyed.items():
            coverage,repeat,conflict,mask = key
            cols = [i for i,c in enumerate("SLVA") if c in mask]
            batch = original+original[:int(repeat)]+[("A","09","1","C")]*int(conflict)
            def observed(rows):
                return Counter(tuple(row[i] for i in cols) for row in rows)
            view = observed(batch)
            possible = [rows for rows in options[len(batch)] if
                        (coverage=="optional" or len({r[:3] for r in rows})==4) and observed(rows)==view]
            def state(rows,k):
                return "".join(a for a in "RC" if (*k,a) in rows) or "-"
            expected = []
            counts = Counter()
            for k in keys:
                column = sorted({state(x,k) for x in possible})
                agreed = column[0] if len(column)==1 else "?"
                label = "resolved" if agreed in ("R","C") else "uncertain" if agreed=="?" else "conflict" if agreed=="RC" else "absent"
                counts[label]+=1
                expected.append([*k,words(column),label,agreed,state(batch,k)])
            self.assertEqual(expected,detail[key])
            size = len(batch)*sum((1,2,1,1)[i] for i in cols)
            full = int(not counts["uncertain"])
            stats = [len(batch),size,len(possible),counts["resolved"],counts["conflict"],counts["absent"],counts["uncertain"],0,full]
            self.assertEqual(summary[:-1],list(map(str,stats)))
            if full:
                exact[key[:3]].append(size)
        for key,(summary,) in keyed.items():
            self.assertEqual(int(summary[-1]),int(summary[-2]=="1" and int(summary[1])==min(exact[key[:3]])))

    def test_boundaries(self):
        three = run.frame()
        self.assertEqual(run.restore(three,{0},12,8,"oldest")["tick12"],-1)
        self.assertEqual(run.restore(three,{0},12,12,"finish")["tick12"],0)
        self.assertEqual(run.baseline(1,10,10,0)[0],-1)
        self.assertEqual(run.baseline(0,10,10,0)[0],0)
        with self.assertRaises(ValueError):
            run.loss(7,"Spread",0)
        with self.assertRaises(ValueError):
            run.baseline(4,10,10,11)
        for name in ("completeness","recovery"):
            graph = ElementTree.parse(TABLES/(name+".svg"))
            self.assertTrue(graph.find("{*}title").text)
            self.assertTrue(graph.findall(".//{*}circle"))

    def test_blind_archive(self):
        with TemporaryDirectory(dir=ROOT) as tmp:
            out = Path(tmp)/"practice.zip"
            practice.build(out)
            self.assertEqual(out.read_bytes(),(ROOT/"Practice.zip").read_bytes())
            with ZipFile(out) as z:
                names = {"START_HERE.md"}
                for path in PILOT.glob("HC-*/inputs/*.csv"):
                    name = path.relative_to(PILOT).as_posix()
                    self.assertEqual(path.read_bytes(),z.read(name))
                    self.assertIn(name,z.read("START_HERE.md").decode())
                    names.add(name)
                self.assertEqual(set(z.namelist()),names)


if __name__=="__main__":
    unittest.main()
