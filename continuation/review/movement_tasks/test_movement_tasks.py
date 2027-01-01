"""Independent fixture, score, projection and prototype checks."""
from collections import Counter,defaultdict
import csv
from functools import lru_cache
from io import StringIO
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

import run
import practice

ROOT = Path(__file__).resolve().parent
OUT = ROOT/"results"


def read(path):
    with path.open(newline="") as stream:
        return list(csv.reader(stream))[1:]


def raw(project):
    folder = ROOT.parents[1]/"movement"/project/"inputs"
    data = defaultdict(list)
    for k,t,y in read(folder/"signals.csv"):
        data[k].append(float(y))
    labels = {k:int(v) for k,v,n in read(folder/"labels.csv")}
    return data,labels


def group(table):
    data = defaultdict(list)
    for row in read(OUT/(table+".csv")):
        data[tuple(row[:4])].append(row[4:])
    return data


@lru_cache(None)
def trig(ticks):
    return [([math.cos(math.tau*f*t/320) for t in ticks],
             [math.sin(math.tau*f*t/320) for t in ticks]) for f in range(1,80)]


def spectrum(values,ticks):
    avg = math.fsum(values)/len(values)
    centered = [v-avg for v in values]
    def dot(a):
        return sum(x*y for x,y in zip(centered,a))
    p = [dot(c)**2+dot(s)**2 for c,s in trig(ticks)]
    best = max(p)
    # Floating conjugate projections can straddle the final rounded digit.
    return [(i+1)/4 for i,x in enumerate(p) if best-x<1e-8]


class Movement(unittest.TestCase):
    def near(self,obs,expected):
        self.assertEqual(len(obs),len(expected))
        for x,y in zip(obs,expected):
            self.assertAlmostEqual(float(x),y,delta=.00000051)

    def test_blind_kit(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            out = Path(tmp)
            practice.build(out)
            for name in ("Practice.zip","scoring_key.csv"):
                self.assertEqual((out/name).read_bytes(),(ROOT/name).read_bytes())
        rows = read(ROOT/"scoring_key.csv")
        self.assertEqual(len(rows),520)
        with ZipFile(ROOT/"Practice.zip") as z:
            self.assertEqual(sorted(z.namelist()),["START_HERE.md","WR-02/signals.csv","WR-03/signals.csv","WR-04/signals.csv"])
            for project in ("WR-02","WR-03","WR-04"):
                inputs,labels = raw(project)
                lookup = {alias:(orig,int(truth),int(n)) for p,alias,orig,g,truth,n in rows if p==project}
                self.assertEqual(set(inputs),{r[0] for r in lookup.values()})
                self.assertNotEqual(list(inputs),[r[0] for r in lookup.values()])
                data = defaultdict(list)
                masked = list(csv.reader(StringIO(z.read(project+"/signals.csv").decode())))
                self.assertEqual(masked[0],["trace","sample","value"])
                for alias,sample,value in masked[1:]:
                    self.assertRegex(alias,r"^T[0-9]{3}$")
                    self.assertEqual(int(sample),len(data[alias]))
                    data[alias].append(float(value))
                self.assertEqual(set(data),set(lookup))
                for k,(original,label,n) in lookup.items():
                    self.assertEqual((labels[original],n),(label,len(data[k])))
                    self.assertEqual(data[k],inputs[original])

    def test_controls_and_bytes(self):
        self.assertEqual(read(OUT/"controls.csv"),[[k,str(n),"0"] for k,n in
                         (("WR-02",12),("frequency",480),("WR-03",12),("consistency",720),("WR-04",12),("triggers",1440))])
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            out = Path(tmp)/"new"
            run.main(out)
            self.assertEqual(sorted(p.name for p in out.iterdir()),sorted(p.name for p in OUT.iterdir()))
            for p in OUT.iterdir():
                self.assertTrue(p.read_bytes()==(out/p.name).read_bytes(),p.name)

    def test_direct_projections(self):
        signals,labels = raw("WR-02")
        results,logs = group("WR-02"),group("candidates")
        self.assertEqual(len(results),54)
        for key,(summary,) in results.items():
            rate,pattern,loss,clock = key
            original = list(range(0,320,80//int(rate)))
            nominal = original[::2] if loss=="alternate" else [t for t in original if loss!="center" or t<80 or t>=240]
            def delayed(t):
                j = original.index(t)
                return int({"regular":False,"sparse":j%4==2,"stagger":j%2==1}[pattern])
            ticks = [t+delayed(t) for t in nominal]
            counts = Counter()
            self.assertEqual(len(logs[key]),40)
            for trace,truth,n,k,listing,category,hit,diff in logs[key]:
                y = [signals[trace][i] for i in ticks]
                peaks = spectrum(y,tuple(nominal if clock=="nominal" else ticks))
                self.assertEqual(list(map(float,listing.split("|"))),peaks,(key,trace))
                target = labels[trace]
                included = min(abs(f-target) for f in peaks)<=.25
                first = abs(peaks[0]-target)
                self.near([truth,n,k,hit,diff],[target,len(y),len(peaks),int(included),first])
                expected = "tie" if len(peaks)>1 else "correct" if included else "error"
                self.assertEqual(category,expected)
                counts[expected]+=1
                counts["inside"]+=len(peaks)>1 and included
                counts["early"]+=first<=.25
                counts["err"]+=first
            self.near(summary,[len(ticks),40,counts["correct"],counts["error"],counts["tie"],
                               counts["inside"],counts["early"],counts["err"]/40])
        image = ElementTree.parse(OUT/"frequencies.svg")
        self.assertTrue(image.findall(".//{*}circle"))

    def test_masked_runs(self):
        signals,labels = raw("WR-03")
        results,logs = group("WR-03"),group("repeats")
        self.assertEqual(len(results),72)
        for key,(summary,) in results.items():
            pace,gain,loss,method = key
            counts = Counter()
            self.assertEqual(len(logs[key]),60)
            for trace,truth,x,y,label in logs[key]:
                actual = labels[trace]
                self.assertEqual((trace.split("-")[0],int(truth)),(pace,actual))
                views = []
                for r,phase in enumerate((0,5)):
                    encoded = "".join("?" if (i-phase)%10<int(loss) else
                                      "H" if int(gain)*v>50 else "L" for i,v in enumerate(signals[trace]))
                    if method=="bridge":
                        encoded = re.sub(r"(?<=H)\?{1,2}(?=H)","H",encoded)
                    n = len(re.findall("H+",encoded))
                    counts[r,"unresolved"]+=n not in (9,10)
                    counts[r,"false"]+=actual==10 and n==9
                    counts[r,"missed"]+=actual==9 and n==10
                    views.append(n)
                self.assertEqual((int(x),int(y)),tuple(views))
                correct = views.count(actual)
                same = views[0]==views[1]
                state = ("both" if correct==2 else "one" if correct==1 else "same_wrong" if same else "different_wrong")
                self.assertEqual(label,state)
                counts[label]+=1
                counts["same"]+=same
                counts["error"]+=abs(views[0]-views[1])
                counts[actual]+=correct==2
            self.near(summary,[60,counts["both"],counts["one"],counts["same_wrong"],counts["different_wrong"],
                               counts["same"],counts["error"]/60,counts[10],counts[9],
                               *(counts[r,k] for r in (0,1) for k in ("unresolved","false","missed"))])

    def test_attempt_totals(self):
        signals,labels = raw("WR-04")
        results,logs = group("WR-04"),group("attempts")
        self.assertEqual(len(results),60)
        for key,(summary,) in results.items():
            size,thr,wait,mode = key
            paths = Counter()
            times = []
            self.assertEqual(len(logs[key]),120)
            for trace,intent,start,end,trigger,path,above,rises in logs[key]:
                self.assertEqual((trace.split("-")[0],labels[trace]),(size,int(intent)))
                text = "".join("H" if y>=float(thr) else "L" for y in signals[trace])
                first = text.find("H")
                stop = min(39,first+int(wait)//50) if first>=0 else -1
                view = text[first:stop+1] if first>=0 else ""
                hold = 6 if mode=="repeat" else int(mode[-1])
                candidates = []
                if mode!="repeat" and view.startswith("H"*hold):
                    candidates.append((first+hold-1,"hold"))
                match = re.search(r"LLH",view)
                if match and not mode.startswith("hold"):
                    candidates.append((first+match.end()-1,"repeat"))
                emitted,status = min(candidates,default=(-1,"expired" if first>=0 else "no_attempt"))
                self.assertEqual(status,path)
                used = view if emitted<0 else view[:emitted-first+1]
                self.near([start,end,trigger,above,rises],[first,stop,emitted,used.count("H"),len(re.findall("H+",used))])
                paths[status]+=1
                if labels[trace]:
                    paths["high"]+=int(above)
                    paths["rises"]+=int(rises)
                    if emitted>=0:
                        times.append(50*(emitted-5))
                elif emitted>=0:
                    paths["idle"]+=1
            self.near(summary,[len(times),60-len(times),paths["idle"],60-paths["idle"],paths["no_attempt"],
                               paths["expired"],paths["hold"],paths["repeat"],sum(times)/len(times) if times else -1,
                               paths["high"],paths["rises"]])

    @unittest.skipUnless(shutil.which("node"),"Node required for independent local prototype replay")
    def test_prototype_engine_and_buttons(self):
        html = (ROOT/"prototype.html").read_text()
        engine,panel = re.findall(r'<script id="(?:engine|panel)">(.*?)</script>',html,re.S)
        js = engine+"""
const input=JSON.parse(require("fs").readFileSync(0,"utf8"));
const output=input.rows.map(([name,threshold,ms,method])=>Object.values(decide(input.data[name],threshold,ms,method)));
const controls={};
const document={getElementById(id){return controls[id]??={};}};
"""+panel+"""
const check=require("node:assert/strict");
controls.method.value="repeat";controls.threshold.value="0.45";controls.windowMs.value="500";
controls.small.onclick();controls.quiet.onclick();controls.quiet.onclick();controls.small.onclick();
check.match(controls.status.textContent,/second rise/);check.equal(controls.quiet.disabled,true);
controls.reset.onclick();controls.arm.onclick();check.equal(controls.accept.disabled,false);
controls.cancelAlt.onclick();check.equal(controls.accept.disabled,true);
controls.arm.onclick();controls.accept.onclick();check.match(controls.alternate.textContent,/confirmed locally/);
controls.threshold.onchange();check.equal(controls.quiet.disabled,false);
process.stdout.write(JSON.stringify(output));
"""
        data,_ = raw("WR-04")
        rows,expected = [],[]
        for _,threshold,ms,mode,k,_,a,b,c,way,h,n in read(OUT/"attempts.csv"):
            rows.append([k,float(threshold),int(ms),mode])
            expected.append([int(a),int(b),int(c),way,int(h),int(n)])
        cmd = subprocess.run(["node","-e",js],input=json.dumps(dict(data=data,rows=rows)),capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(cmd.stdout),expected)

    def test_inclusive_and_broken_runs(self):
        self.assertEqual(run.confirmation([.45,0,0,.45],.45,150,"repeat")["trigger"],3)
        self.assertEqual(run.confirmation([.45,0,0,.45],.45,100,"repeat")["trigger"],-1)
        self.assertEqual(run.confirmation([1,0,1,1,1],.5,500,"hold3")["trigger"],-1)
        self.assertEqual(run.count_runs([0,.5,.6,0,.6],1,0,0,"bridge"),2)
        self.assertEqual(run.peak_times([.5,.7,.7,.5]),[1])
        with self.assertRaises(ValueError):
            run.project([],())
        with self.assertRaises(ValueError):
            run.sample_grid(10,"regular","none")
