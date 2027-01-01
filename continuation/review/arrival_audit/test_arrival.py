"""Independent controls from raw fictional fixtures."""
import csv
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from zipfile import ZipFile

import run
import practice

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT/"results"


def read(path):
    with path.open(newline="") as f:
        return list(csv.reader(f))[1:]


def groups(name,fields):
    data = defaultdict(list)
    for r in read(RESULTS/(name+".csv")):
        data[tuple(r[:fields])].append(r[fields:])
    return data


def percentile(weeks,width,scale):
    # Raise a Laurent polynomial to the block count by repeated squaring.
    def multiply(a,b):
        out = Counter()
        for i,u in a.items():
            for j,v in b.items():
                out[i+j]+=u*v
        return out
    base = Counter(sum(weeks[i:i+width]) for i in range(0,12,width))
    terms = {0:1}
    power = 12//width
    while power>0:
        if power%2:
            terms = multiply(terms,base)
        power//=2
        if power:
            base = multiply(base,base)
    n = sum(terms.values())
    def quant(rank):
        for k in sorted(terms):
            rank-=terms[k]
            if rank<=0:
                return k*100/scale
    return quant((n+39)//40),quant((39*n+39)//40)


class Audit(unittest.TestCase):
    def near(self,record,expected):
        self.assertEqual(len(record),len(expected))
        for value,truth in zip(record,expected):
            self.assertAlmostEqual(float(value),float(truth),delta=5.01e-9)

    def test_package(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            path = Path(tmp)/"kit.zip"
            practice.build(path)
            self.assertEqual(path.read_bytes(),(ROOT/"Practice.zip").read_bytes())
            with ZipFile(path) as kit:
                files = {"lesson.md","design.md"}
                for project in ("HI-01","AI-02","AI-03"):
                    root = ROOT.parents[1]/("informatics" if project=="HI-01" else "forecast")
                    for source in (root/project/"inputs").glob("*.csv"):
                        name = source.relative_to(root).as_posix()
                        self.assertIn("("+name+")",kit.read("lesson.md").decode())
                        self.assertEqual(source.read_bytes(),kit.read(name))
                        files.add(name)
                self.assertEqual(files,set(kit.namelist()))

    def test_reconstruction(self):
        self.assertEqual(read(RESULTS/"controls.csv"),[[key,str(n),"0"] for key,n in
                        (("HI-01",5),("AI-02",8),("calibration",20),("AI-03",16),("origins",720))])
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            fresh = Path(tmp)/"fresh"
            run.main(fresh)
            self.assertEqual(sorted(f.name for f in fresh.iterdir()),sorted(f.name for f in RESULTS.iterdir()))
            for path in RESULTS.iterdir():
                self.assertEqual(path.read_bytes(),(fresh/path.name).read_bytes(),path.name)

    def test_slot_clock(self):
        slots = read(ROOT.parents[1]/"informatics/HI-01/inputs/slots.csv")
        ledger = groups("lineage",3)
        rows = groups("HI-01",3)
        self.assertEqual(len(rows),72)
        # Hand-normalized UTC end times in minutes after midnight.
        ends = {"v1":310,"v2":645,"v3":841}
        lengths = {"v1":20,"v2":30,"v3":1}
        for key,(summary,) in rows.items():
            cutoff,delay,case = key
            hour,minute = map(int,cutoff.split(":"))
            ready = 60*hour+minute-int(delay)
            pending = set()
            good = minutes = unresolved = conflicts = changes = wrong = 0
            self.assertEqual(len(ledger[key]),6)
            for (s,booking,raw,flag),trace in zip(slots,ledger[key]):
                ref = raw
                if case=="swap":
                    ref = {"s1":"v2","s2":"v1"}.get(s,raw)
                if s=="s4":
                    ref = {"share_v1":"v1","orphan":"v0"}.get(case,ref)
                count = int(ends.get(ref,1500)<=ready)
                if case=="omit_v2" and ref=="v2":
                    count=0
                if case=="repeat_v1" and ref=="v1":
                    count*=2
                state = ("excluded" if s in ("s5","s6") else "blank" if not ref else
                         "shared" if ref=="v1" and case=="share_v1" else
                         {0:"unmatched",1:"supported",2:"repeated"}[count])
                waiting = int(state in ("shared","unmatched","repeated"))
                if waiting:
                    pending.add(ref)
                booked = state=="supported"
                m = lengths[ref] if booked else 0
                contradiction = int((booked and flag=="0") or (state=="blank" and flag=="1"))
                mismatch = int(booked and ref!=raw)
                self.assertEqual(trace,list(map(str,(s,booking,flag,ref,count,state,m,waiting,contradiction,
                                                     raw,int(ref!=raw),mismatch))))
                good+=booked
                minutes+=m
                unresolved+=waiting
                conflicts+=contradiction
                changes+=int(ref!=raw)
                wrong+=mismatch
            self.assertEqual(summary,list(map(str,(4,3,good,minutes,unresolved,good+len(pending),conflicts,
                                             "hold" if pending else f"{good}/4",changes,wrong))))

    def test_slot_boundaries(self):
        row = dict(slot="r",booking="booked",encounter="v",imported_visit_flag="1")
        visit = dict(visit="v",start="2026-05-01T23:50:00-05:00",end="2026-05-02T05:10Z",minutes="21")
        cut = run.utc("2026-05-02T05:10Z")
        self.assertEqual(run.reconcile([row],[visit],cut,0)[1][0]["state"],"duration")
        self.assertEqual(run.reconcile([],[],cut,0)[0]["linked_point"],"hold")
        with self.assertRaises(ValueError):
            run.utc("2026-05-02T05:10")
        with self.assertRaises(ValueError):
            run.reconcile([row,row],[],cut,0)

    def test_leakage_and_calibration(self):
        raw = [tuple(map(int,r)) for r in read(ROOT.parents[1]/"forecast/AI-02/inputs/events.csv")]
        scores,bins,ledger,weights = groups("AI-02",4),groups("calibration",4),groups("fits",4),groups("weights",4)
        self.assertEqual((len(scores),len(ledger)),(40,280))
        fitted = {}
        for key,(record,) in ledger.items():
            stride,lag,mode,at = key
            d = int(at)
            end = d-int(lag) if mode in ("mature","future") else d-1
            selected = [row for row in raw if end-90<row[0]<=end]
            pending = sum(day+int(lag)>d for day,*rest in selected)
            counts = defaultdict(list)
            for day,i,b,t,f,y in selected:
                if mode=="drop" and day+int(lag)>d:
                    continue
                if mode=="zero" and day+int(lag)>d:
                    y=0
                counts[b,f if mode=="future" else -1].append(y)
            n = sum(map(len,counts.values()))
            self.near(record,[end-89,end,d-int(lag),900-pending,pending,n,
                              pending*(mode=="zero"),pending*(mode=="oracle")])
            self.assertEqual(len(weights[key]),len(counts))
            for b,f,n,y,p in weights[key]:
                group = counts[int(b),int(f)]
                expected = (sum(group)+1)/(len(group)+2)
                self.near([n,y,p],[len(group),sum(group),expected])
                fitted[key,int(b),int(f)]=expected
        for key,(record,) in scores.items():
            epoch,stride,lag,mode = key
            applied = set()
            values = []
            cells = defaultdict(list)
            for day,i,b,t,f,y in raw:
                if day<151 or (epoch=="early")!=(day<=230):
                    continue
                anchor = max(range(151,day+1,int(stride)))
                fit_key = stride,lag,mode,str(anchor)
                applied.add(fit_key)
                p = fitted[fit_key,b,f if mode=="future" else -1]
                values.append((p,y))
                cells[int(p*10)].append((p,y))
            n = len(values)
            bin_gap = sum(abs(sum(p-y for p,y in cell)) for cell in cells.values())/n
            totals = [sum(int(ledger[k][0][j]) for k in applied) for j in range(4,8)]
            self.near(record,[int(mode in ("mature","drop")),n,sum((p-y)**2 for p,y in values)/n,
                              sum(p-y for p,y in values)/n,bin_gap,len(applied),*totals,n*(mode=="future")])
            self.assertEqual(len(cells),len(bins[key]))
            for label,*metrics in bins[key]:
                pairs = cells[int(label)]
                self.near(metrics,[len(pairs),sum(p for p,y in pairs)/len(pairs),sum(y for p,y in pairs)/len(pairs)])

    def test_embargo(self):
        base = run.events()
        shuffled = {d:[(b,1-f,1-y if d>120 else y) for b,f,y in rows] for d,rows in base.items()}
        for mode in ("mature","drop","zero"):
            self.assertEqual(run.fit(base,151,31,mode),run.fit(shuffled,151,31,mode))
        self.assertNotEqual(run.fit(base,151,31,"oracle")[1],run.fit(shuffled,151,31,"oracle")[1])
        self.assertEqual(run.evaluate({(F(1,10),0):1},10)[1][0]["bin"],1)

    def test_weekly_origins_and_bounds(self):
        raw = read(ROOT.parents[1]/"forecast/AI-03/inputs/areas.csv")
        past = defaultdict(list)
        totals = defaultdict(lambda:[0,0,0])
        for day,site,quantity in sorted(raw,key=lambda r:int(r[0])):
            week,weekday = divmod(int(day)-1,7)
            previous = past[site,weekday]
            if week>=4:
                for history in (1,4):
                    err = int(quantity)-sum(previous[-history:])/history
                    for cal in (("all","common") if weekday==0 else ("all",)):
                        items = totals[str(history),"5" if week<16 else "17",cal,site,str(week+1)]
                        items[0]+=1
                        items[1]+=err>0
                        items[2]+=max(0,err)
            previous.append(int(quantity))
        weekly = groups("weeks",5)
        self.assertEqual(set(weekly),set(totals))
        for key,(values,) in weekly.items():
            self.near(values,totals[key])
        counts = {}
        marginal = groups("area_intervals",5)
        self.assertEqual(len(marginal),128)
        for k,(record,) in marginal.items():
            h,start,cal,span,s = k
            series = [totals[h,start,cal,s,str(w)] for w in range(int(start),int(start)+12)]
            days,hits,short = zip(*series)
            n = sum(days)
            counts[h,start,cal,s] = hits,n,sum(short)
            self.near(record,[n,sum(hits),sum(short),100*sum(hits)/n,*percentile(hits,int(span),n)])
        pairs = groups("AI-03",6)
        self.assertEqual(len(pairs),192)
        for k,(record,) in pairs.items():
            h,start,cal,span,left,right = k
            a,n,x = counts[h,start,cal,left]
            b,m,y = counts[h,start,cal,right]
            # Use differences of weekly fractions, omitting observations only at scoring.
            weekly = [F(12*l,n)-F(12*r,m) for l,r in zip(a,b)]
            gap = sum(weekly)/12
            omit = [sum(weekly[:i]+weekly[i+1:])/11 for i in range(12)]
            sign = lambda x: (x>0)-(x<0)
            B = 12//int(span)
            self.near(record,[n,m,sum(a),sum(b),100*gap,*percentile(weekly,int(span),12),100*min(omit),
                              100*max(omit),sum(sign(gap)!=sign(z) for z in omit),x,y,B**B])

    def test_direct_two_week_enumeration(self):
        # Direct joint draws preserve the same sequence across both areas.
        log = groups("weeks",4)
        a,b = [[int(r[2]) for r in log["4","5","all",s]] for s in ("Atlas","Cove")]
        gaps = [sum(a[i:i+2])*2-sum(b[i:i+2])*7 for i in range(0,12,2)]
        samples = sorted(sum(draw)*100/168 for draw in product(gaps,repeat=6))
        row, = groups("AI-03",6)["4","5","all","2","Atlas","Cove"]
        self.near(row[5:7],[samples[1166],samples[45489]])
        self.assertEqual(len(samples),46656)
        self.assertEqual(run.interval([0]*12,1,12),(0.,0.))

    def test_visuals(self):
        calibration = ET.parse(RESULTS/"calibration.svg")
        chart = ET.parse(RESULTS/"areas.svg")
        self.assertEqual(len(chart.findall(".//{*}circle")),16)
        self.assertEqual(len(calibration.findall(".//{*}circle")),
                         sum(r[1:3]==["7","31"] for r in read(RESULTS/"calibration.csv")))


if __name__=="__main__":
    unittest.main()
