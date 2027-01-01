"""Use only fixed fixture rows and logical binary completions for bound checks."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import importlib.util
import unittest
import zipfile
import io

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("ai02_replay",HERE/"study.py")
s=importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def rows(name):
    return s.data(HERE/"results"/(name+".csv"))


def allsets(seq):
    for k in range(len(seq)+1):
        yield from combinations(seq,k)


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel=s.load()
        cls.pred,cls.control=s.reconcile(cls.panel)
        cls.all=rows("comparison")

    def test_preservation_and_embargo(self):
        self.assertEqual([c["rows"] for c in self.control],[8,20,40,112,280,672])
        # Independent band-only calendar formula. No flags and no pending rows.
        for (epoch,step,mode),pred in self.pred.items():
            self.assertEqual(len(pred),800 if epoch=="early" else 700)
            seen={}
            for key,observed in pred.items():
                day,i=key
                b=self.panel[key][0]
                opening=day-((day-151)%step)
                if (opening,b) not in seen:
                    last=opening-45
                    first=last-89 if mode=="mature" else opening-90
                    ys=[y for (d,_),(band,flag,y) in self.panel.items() if b==band and first<=d<=last]
                    seen[opening,b]=F(sum(ys)+1,len(ys)+2)
                    # Fail on any access outside the authorized training window.
                    filtered={k:(v[0],None,v[2]) for k,v in self.panel.items() if first<=k[0]<=last}
                    fitted=s.train(filtered,opening,45,mode)[0]
                    self.assertEqual(fitted[b,-1],seen[opening,b])
                self.assertEqual(observed,seen[opening,b])
        self.assertEqual(self.pred["late",7,"drop"][287,2],F(1,7))
        self.assertEqual(self.pred["late",7,"mature"][287,2],F(17,145))

    def test_exact_tiny_adversaries(self):
        # Exhaustively minimize over every subset, and maximize over every
        # possible release conditional on totals. Uses actual forecast pairs.
        keys=[(287,1),(287,2),(288,2),(291,1),(291,7),(298,1),(298,3)]
        p,q=(self.pred["late",7,k] for k in ("mature","drop"))
        b=[self.panel[k][0] for k in keys]
        impacts=[s.Item(k,band,2*(p[k]-q[k])) for k,band in zip(keys,b)]
        constant=sum(q[k]**2-p[k]**2 for k in keys)
        logical=[]
        for bits in product((0,1),repeat=len(keys)):
            loss=sum((q[k]-y)**2-(p[k]-y)**2 for k,y in zip(keys,bits))
            logical.append((bits,loss-constant,tuple(sum(y for label,y in zip(b,bits) if label==j)
                                                    for j in (0,1))))
        for info in ("none","total","band"):
            counts=s.authority(self.panel,impacts,info)
            allowed=[r for r in logical if info=="none" or
                    (info=="total" and (sum(r[0]),)==counts) or (info=="band" and r[2]==counts)]
            optimal={}
            for reviewed in allsets(range(len(keys))):
                ranges=defaultdict(list)
                for event,score,bands in allowed:
                    ranges[tuple(event[j] for j in reviewed)].append((score,bands))
                worst=F(0)
                for revealed,outcomes in ranges.items():
                    labels={keys[j]:v for j,v in zip(reviewed,revealed)}
                    low,high,lo,hi=s.bounds(impacts,counts,labels)
                    losses=[r[0] for r in outcomes]
                    self.assertEqual((low,high),(min(losses),max(losses)))
                    for j in (0,1):
                        possible=[t[1][j] for t in outcomes]
                        self.assertEqual((lo[j],hi[j]),(min(possible),max(possible)))
                    worst=max(worst,high-low)
                optimal[tuple(keys[j] for j in reviewed)]=worst
            best={}
            for chosen,loss in optimal.items():
                best[len(chosen)]=min(best.get(len(chosen),loss),loss)
            for budget in range(len(keys)+1):
                selection,achieved=s.plan(impacts,counts,budget,"minimax")
                self.assertEqual(achieved,best[budget])
                self.assertEqual(achieved,optimal[tuple(k for k in keys if k in selection)])
            self.assertEqual(s.zero_cost(s.partition(impacts,counts)),min(k for k,v in best.items() if v==0))

    def test_complete_brier_and_nesting(self):
        self.assertEqual(244,len(self.all))
        terminal={}
        for (epoch,step,method),forecast in self.pred.items():
            terminal[epoch,step,method]=sum((v-self.panel[k][2])**2 for k,v in forecast.items())/len(forecast)
        by_key={}
        for r in self.all:
            e,w=r["epoch"],int(r["refit_days"])
            d=terminal[e,w,"drop"]-terminal[e,w,"mature"]
            self.assertAlmostEqual(float(d),float(r["final"]),places=9)
            self.assertGreaterEqual(d,float(r["lower"])-1e-10)
            self.assertLessEqual(d,float(r["upper"])+1e-10)
            self.assertLessEqual(float(r["width"]),float(r["worst_width"])+1e-10)
            self.assertIn(r["decision"],{"open",r["final_choice"]})
            self.assertEqual(int(r["pending_start"]),10*(45-int(r["days_after_end"])))
            self.assertEqual(int(r["checks"]),int(r["band0_checks"])+int(r["band1_checks"]))
            if r["days_after_end"]=="45":
                self.assertEqual(r["lower"],r["upper"])
                self.assertEqual(r["upper"],r["final"])
            if r["information"]=="band":
                for j in (0,1):
                    self.assertEqual(r[f"band{j}_mature_gap_lo_pp"],r[f"band{j}_mature_gap_hi_pp"])
            key=(e,w,r["days_after_end"],r["information"],r["checks"],r["method"])
            self.assertNotIn(key,by_key)
            by_key[key]=r
        for (e,w,d,info,budget,method),r in by_key.items():
            if method=="minimax":
                for alternative in ("oldest","disagreement"):
                    alt=by_key[e,w,d,info,budget,alternative]
                    self.assertLessEqual(float(r["worst_width"]),float(alt["worst_width"])+1e-10)
            # Same review choices only. Different optimizer inputs may change the batch.
            if info in ("total","band") and method!="minimax":
                wider=by_key[e,w,d,"none" if info=="total" else "total",budget,method]
                self.assertGreaterEqual(float(r["lower"]),float(wider["lower"]))
                self.assertLessEqual(float(r["upper"]),float(wider["upper"]))

    def test_zero_width_thresholds(self):
        for r in rows("precision"):
            epoch,w,day=r["epoch"],int(r["refit_days"]),int(r["days_after_end"])
            p,q=[self.pred[epoch,w,mode] for mode in ("mature","drop")]
            last=230 if epoch=="early" else 300
            items=[s.Item(k,self.panel[k][0],p[k]-q[k]) for k in p if k[0]+45>last+day]
            totals=s.authority(self.panel,items,r["information"])
            budget=int(r["checks_to_ensure_zero_width"])
            self.assertEqual(s.plan(items,totals,budget,"minimax")[1],0)
            if budget:
                self.assertGreater(s.plan(items,totals,budget-1,"minimax")[1],0)

    def test_misleading_subsets_and_invalid_counts(self):
        wrong=[r for r in self.all if r["linked_choice"]!=r["final_choice"]]
        self.assertEqual([int(r["checks"]) for r in wrong],[10,30,60])
        self.assertTrue(all(r["decision"]=="open" and r["method"]=="minimax"
                            and r["information"]=="total" for r in wrong))
        x=s.Item((287,2),0,2*(F(17,145)-F(1,7)))
        for args in [([x],(0,),{x.key:1}),([x],(2,),{}),([x],(None,),{(300,1):0})]:
            with self.assertRaises(ValueError):
                s.bounds(*args)
        with self.assertRaises(ValueError):
            s.plan([x,x],(None,),1,"minimax")
        with self.assertRaises(ValueError):
            s.plan([x],(0,),2,"minimax")
        self.assertEqual(s.verdict(0,1),"open")
        self.assertEqual(s.verdict(-1,0),"open")
        self.assertEqual(s.verdict(0,0),"tie")

    def test_blind_practice(self):
        spec=importlib.util.spec_from_file_location("label_packet",HERE/"packet.py")
        pack=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pack)
        self.assertEqual(pack.packet(),(HERE/"Practice.zip").read_bytes())
        with zipfile.ZipFile(HERE/"Practice.zip") as z:
            self.assertEqual(z.namelist(),["learn.md","visible.csv","counts.csv"])
            panel=list(csv.DictReader(io.StringIO(z.read("visible.csv").decode())))
            self.assertEqual(len(panel),3000)
            self.assertEqual(sum(r["event"]=="" for r in panel),140)
            self.assertEqual(set(panel[0]),{"day","id","band","event"})
            for r in panel:
                d,i=int(r["day"]),int(r["id"])
                self.assertEqual(r["event"],str(self.panel[d,i][2]) if d<=286 else "")
            selected=[r for r in panel if 150<=int(r["day"])<=239 and r["band"]=="0"]
            self.assertEqual((len(selected),sum(int(r["event"]) for r in selected)),(433,50))
            self.assertEqual(z.read("counts.csv").decode().splitlines()[1:],["pooled,43","0,15","1,28"])

    def test_byte_rebuild(self):
        with TemporaryDirectory(dir=HERE) as d:
            dest=Path(d)/"new"
            s.run(dest)
            for p in (HERE/"results").glob("*.csv"):
                self.assertEqual((dest/p.name).read_bytes(),p.read_bytes())
            with self.assertRaises(FileExistsError):
                s.run(dest)


if __name__=="__main__":
    unittest.main()
