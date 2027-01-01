"""Independent checks of cohort membership and shared median extrema."""

import csv
from decimal import Decimal
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path
from statistics import median
import tempfile
import unittest

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parents[1]/"benchmark"
OUT=ROOT/"results"


def module(name):
    spec=spec_from_file_location("hq_context_"+name,ROOT/(name+".py"))
    loaded=module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


engine=module("run")
download=module("retrieve")


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def independent(floor,partial):
    records=read(OLD/"input.csv")
    return {r["Facility ID"]:int(Decimal(r["Score"])*100) for r in records
            if r["Measure ID"]=="READM_30_HF" and r["Footnote"] in ({"","29"} if partial else {""})
            and int(r["Denominator"])>=floor}


def brute(ref,alt,radius):
    # Enumerate individual shifts, never groups of ranks. Only facilities
    # tied at a central display in either set can alter a median.
    critical=set()
    for side in (ref,alt):
        vals=sorted(side.values())
        centers={vals[len(vals)//2],vals[(len(vals)-1)//2]}
        critical.update(i for i,v in side.items() if v in centers)
    changes=[]
    for signs in product((-radius,radius),repeat=len(critical)):
        shifts=dict(zip(critical,signs))
        m,n=(median([v+shifts.get(i,0) for i,v in x.items()]) for x in (ref,alt))
        changes.append(int(2*(n-m)))
    return min(changes),max(changes)


class Context(unittest.TestCase):
    def test_denominators_and_codes(self):
        raw=read(OLD/"input.csv")
        records=[r for r in raw if r["Measure ID"]=="READM_30_HF"]
        self.assertEqual((len(raw),len(records)),(228,114))
        self.assertEqual(len([r for r in records if not r["Facility ID"].isdigit()]),2)
        self.assertEqual([sum(r["Footnote"]==c for r in records) for c in ("","1","5","29")],
                         [84,17,7,6])
        for r in records:
            self.assertEqual((r["Start Date"],r["End Date"]),("07/01/2023","06/30/2025"))
            self.assertEqual(r["Lower Estimate"],"Not Available")
            self.assertEqual(r["Higher Estimate"],"Not Available")
        agency=read(ROOT/"agency.csv")
        self.assertEqual([r["Facility ID"] for r in agency], [r["Facility ID"] for r in records])
        self.assertEqual({r["Compared to National"] for r in agency},{"Not Available"})
        visible=[int(r["Denominator"]) for r in records if r["Denominator"].isdigit()]
        self.assertEqual((len(visible),min(visible),max(visible)),(90,26,1935))
        self.assertEqual(sum(r["Score"].isdigit() for r in records),12)
        self.assertEqual(sum(int(x["rows"]) for x in read(OUT/"controls.csv")),4632)

    def test_refuse_drift(self):
        raw,agency=read(OLD/"input.csv"),read(ROOT/"agency.csv")
        for field,value in (("Footnote","9"),("Score","21.03"),("Start Date","07/01/2024"),
                            ("Lower Estimate","18.5"),("Facility ID","zz"),("Denominator","0")):
            changed=raw.copy()
            changed[1]={**changed[1],field:value}
            with self.assertRaises(ValueError):
                engine.panel(changed,agency)
        for wrong in [agency[1:],agency[1:]+agency[1:2],[{**agency[0],"Compared to National":"0"}]+agency[1:]]:
            with self.assertRaises(ValueError):
                engine.panel(raw,wrong)
        with self.assertRaises(ValueError):
            download.inspect(b"new release")
        with self.assertRaises(ValueError):
            engine.bound({"a":2100},{"a":2110},4)
        with self.assertRaises(ValueError):
            engine.bound({"a":2100},{"a":2100},6)

    def test_all_paired_intervals_exhaustive(self):
        records=read(OUT/"paired.csv")
        ref=independent(1,0)
        self.assertEqual(len(records),32)
        for row in records:
            alt=independent(int(row["floor"]),int(row["allow_partial"]))
            radius=int(Decimal(row["radius_pp"])*100)
            low,high=brute(ref,alt,radius)
            self.assertEqual((Decimal(row["paired_low_pp"])*200,Decimal(row["paired_high_pp"])*200),
                             (low,high))
            self.assertEqual(int(row["shared"]),len(set(ref)&set(alt)))
            self.assertEqual(Decimal(row["displayed_shift_pp"])*100,
                             median(alt.values())-median(ref.values()))

    def test_continuous_interior_and_tied_endpoints(self):
        ref={"a":2090,"b":2100,"c":2100,"d":2110}
        alt={"a":2090,"b":2100,"e":2090}
        for radius in (0,2,5):
            scores=[]
            for shifts in product(range(-radius,radius+1),repeat=5):
                adjusted={k:x+v for (k,x),v in zip({**ref,**alt}.items(),shifts)}
                scores.append(2*(median(adjusted[k] for k in alt)-median(adjusted[k] for k in ref)))
            self.assertEqual((min(scores),max(scores)),engine.bound(ref,alt,radius)[:2])
            self.assertEqual((0,0),engine.bound(ref,ref,radius)[:2])

    def test_certificates(self):
        rows=read(OUT/"blocks.csv")
        ref=independent(1,0)
        for run in read(OUT/"paired.csv"):
            alt=independent(int(run["floor"]),int(run["allow_partial"]))
            radius=int(Decimal(run["radius_pp"])*100)
            for goal in ("low","high"):
                shifts={}
                for block in rows:
                    if any(block[field]!=run[field] for field in ("floor","allow_partial","radius_pp")):
                        continue
                    score=Decimal(block["display_pct"])*100
                    x={k for k,v in ref.items() if v==score}
                    y={k for k,v in alt.items() if v==score}
                    parts=(sorted(x-y),sorted(x&y),sorted(y-x))
                    counts=list(map(int,block[goal+"_plus_counts"].split()))
                    self.assertEqual([len(p) for p in parts],list(map(int,block["group_sizes"].split())))
                    for part,n in zip(parts,counts):
                        self.assertTrue(0<=n<=len(part))
                        for j,k in enumerate(part):
                            shifts[k]=radius if j<n else -radius
                a,b=(median([v+shifts.get(k,0) for k,v in side.items()]) for side in (ref,alt))
                self.assertEqual(b-a,Decimal(run["paired_"+goal+"_pp"])*100)

    def test_workload_and_key_loss(self):
        for r in read(OUT/"workload.csv"):
            vals=list(independent(int(r["floor"]),int(r["allow_partial"])).values())
            self.assertEqual(int(r["display_equal"]),vals.count(2100))
            for label,delta in (("min",-4),("max",4)):
                workload=sum(x+delta>2100 for x in vals)
                self.assertEqual(int(r["possible_"+label]),workload)
                self.assertEqual(int(r[label+"_shortfall"]),max(workload-40,0))
        for r in read(OUT/"key_loss.csv"):
            a=independent(int(r["floor"]),int(r["allow_partial"]))
            b=[v for k,v in a.items() if k.isnumeric()]
            self.assertEqual(int(r["lost"]),len(a)-len(b))
            self.assertEqual(Decimal(r["after_loss_pct"])*100,median(b))
            self.assertEqual(int(r["numeric_only_base"]),112)

    def test_static_display_and_regeneration(self):
        card=(OUT/"scorecard.html").read_text()
        self.assertNotIn("<script",card)
        self.assertNotIn("http",card.replace("http-equiv",""))
        self.assertIn("−0.13 to −0.01",card)
        self.assertIn("82 strict rows",card)
        self.assertNotRegex(card,r"@[a-z0-9]+@")
        for r in read(ROOT/"agency.csv"):
            self.assertNotIn(r["Facility ID"],card)
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            new=Path(tmp)/"replay"
            engine.build(new)
            self.assertEqual({p.name:p.read_bytes() for p in new.iterdir()},
                             {p.name:p.read_bytes() for p in OUT.iterdir()})


if __name__=="__main__":
    unittest.main()
