"""Independent arithmetic using public aggregate fields only."""

import csv
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
spec=spec_from_file_location("primary_counts_audit",HERE/"run.py")
audit=module_from_spec(spec)
spec.loader.exec_module(audit)


def read(file):
    with file.open(newline="") as f:
        return list(csv.DictReader(f))


def number(s):
    f=Fraction(s)
    return Decimal(f.numerator)/Decimal(f.denominator)


def slots():
    # Count opportunities on the 24-tick repeat directly. Count coincident
    # transmissions once per active sensor or once per cadence, respectively.
    hist={}
    for row in read(HERE/"study.csv"):
        groups=list(map(int,[row[k] for k in ("nominal_5","nominal_15","nominal_30","nominal_60")]))
        for mode in ("nested","additive"):
            sequence=[]
            for tick in range(24):
                levels=[i for i,l in enumerate((24,8,4,2)) if tick%l==0 and sum(groups[i:])]
                if not levels:
                    sequence.append((0,0))
                elif mode=="nested":
                    sequence.append((1,sum(groups[i] for i in levels)))
                else:
                    sequence.append((len(levels),sum(sum(groups[i:]) for i in levels)))
            cases=[]
            for phase in range(24):
                repeated=(sequence[phase:]+sequence[:phase])*100
                events=repeated[:2380]
                cases.append(tuple(map(sum,zip(*events))))
            hist[row["case"],mode]=set(cases)
    return hist


class Primary(unittest.TestCase):
    def test_every_clock_phase_and_integer_overhead(self):
        source={x["case"]:x for x in read(HERE/"study.csv")}
        hist=slots()
        for (k,mode),clock in hist.items():
            counts=tuple(int(source[k][key]) for key in ("nominal_5","nominal_15","nominal_30","nominal_60"))
            engine={audit.schedule(counts,mode,p) for p in range(24)}
            self.assertEqual(clock,engine)
        records=read(OUT/"cases.csv")
        self.assertEqual(len(records),208)
        for r in records:
            code=r["case"]
            source_code={"P1":"P26","P26":"P1"}.get(code,code) if r["assignment"]=="paragraph" else code
            self.assertEqual(source_code,r["configuration"])
            tickset=hist[source_code,r["cadence"]]
            rate=int(Decimal(source[code]["ethernet_rate"])*100)
            factor=20*int(r["bytes_per_unit"])
            mass=min(53*b for _,b in tickset)
            self.assertEqual(mass,int(r["min_body_bytes"]))
            self.assertEqual(200*mass>factor*(2*rate+1),bool(int(r["fails_body"])))
            valid=set()
            for frames,blocks in tickset:
                # Half the display cell spans <=102.4 bytes at 20 seconds,
                # or less than two bytes per frame for >=99 frames.
                self.assertGreaterEqual(frames,99)
                center=(factor*rate-100*53*blocks)//(100*frames)
                for h in range(max(0,center-3),center+4):
                    if abs(200*(frames*h+53*blocks)-2*factor*rate)<=factor:
                        valid.add(h)
            self.assertEqual(" ".join(map(str,sorted(valid))) or "none",r["effective_overhead_options"])

    def test_minimum_body_boundary(self):
        self.assertEqual((9+4)*4+1,53)
        self.assertEqual(16*53*1190,1009120)
        self.assertEqual(Decimal("4.505")*20*1024,Decimal("92262.4"))
        self.assertEqual(audit.schedule((15,0,0,1),"nested",0),(1190,15*99+1190))
        rows=read(OUT/"size_check.csv")
        self.assertEqual([int(x["body_exceeds"]) for x in rows],[0,0,18,17,1,1,18,17])
        self.assertEqual({r["common_overhead_P2_to_P25"] for r in rows},{"none"})
        self.assertTrue(1190*900<1071900<1072100<1190*901)
        self.assertEqual(audit.compatible(Fraction("53.60"),1000,1190,1190*16),set())
        self.assertEqual(audit.status(1,1),"edge")
        self.assertEqual(audit.status(2,1),"disjoint")
        with self.assertRaises(ValueError):
            audit.reference_range(1,100)

    def test_one_exact_denominator_for_every_reported_reduction(self):
        with localcontext() as ctx:
            ctx.prec=60
            q=lambda v:v.quantize(Decimal(".01"),rounding=ROUND_HALF_UP)
            raw=read(HERE/"study.csv")
            allrows=read(OUT/"ratios.csv")
            self.assertEqual(len(allrows),50)
            for r in read(OUT/"common.csv"):
                reference=number(r["example_reference_exact"])
                field="wifi" if r["path"]=="Wi-Fi" else "ethernet"
                printed=Decimal(raw[-1][field+"_rate"])
                self.assertEqual(q(reference),printed)
                self.assertLess(abs(reference-printed),Decimal(".005"))
                test=[item for item in allrows if item["path"]==r["path"]]
                self.assertEqual(len(test),25)
                count=0
                for orig,trial in zip(raw,test):
                    self.assertEqual(orig["case"],trial["case"])
                    x=number(trial["example_rate_exact"])
                    change=100*(reference-x)/reference
                    observed=Decimal(orig[field+"_rate"])
                    reduction=Decimal(orig[field+"_reduction"])
                    self.assertLess(abs(x-observed),Decimal(".005"))
                    self.assertLess(abs(change-reduction),Decimal(".005"))
                    self.assertEqual((q(x),q(change)),(observed,reduction))
                    count+=q(100*(printed-observed)/printed)==reduction
                self.assertEqual(count,int(r["direct_agree"]))

    def test_joint_reference_bounds_are_necessary(self):
        raw=read(HERE/"study.csv")
        for r in read(OUT/"common.csv"):
            field="wifi" if r["path"]=="Wi-Fi" else "ethernet"
            center=Decimal(raw[-1][field+"_rate"])
            h=Decimal(".005")
            for key,step in [("reference_min_exact",-1),("reference_max_exact",1)]:
                bad=number(r[key])+step*Decimal(".0000000001")
                feasible=abs(bad-center)<=h
                for row in raw[:-1]:
                    x,p=Decimal(row[field+"_rate"]),Decimal(row[field+"_reduction"])
                    minimum=100*(bad-x-h)/bad
                    maximum=100*(bad-x+h)/bad
                    feasible &= minimum<=p+h and maximum>=p-h
                self.assertFalse(feasible)

    def test_intermediate_calibration_with_nominal_rates(self):
        n={"nested":(5,15,30,60),"additive":(5,20,50,110)}
        for row in read(OUT/"endpoints.csv"):
            a,b,c,d=n[row["cadence"]]
            if row["assignment"]=="paragraph":
                a,d=d,a
            ratio=Fraction(a if row["case"]=="P1" else d,b+c)
            self.assertEqual(Fraction(row["frequency_ratio"]),ratio)
            pred=ratio*(Fraction("13.41")+Fraction("26.77"))
            self.assertLess(abs(Fraction(row["predicted"])-pred),Fraction(1,10**6))
            self.assertEqual(row["overlap"],"disjoint")

    def test_byte_reproduction(self):
        with tempfile.TemporaryDirectory(dir=HERE) as folder:
            replay=Path(folder)/"check"
            audit.build(replay)
            self.assertEqual({p.name:p.read_bytes() for p in replay.iterdir()},
                             {p.name:p.read_bytes() for p in OUT.iterdir()})


if __name__=="__main__":
    unittest.main()
