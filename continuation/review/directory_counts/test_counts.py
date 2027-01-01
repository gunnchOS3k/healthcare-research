import csv
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"reading_d03"
OUT = HERE/"results"
spec = spec_from_file_location("directory_counts_model",HERE/"run.py")
model = module_from_spec(spec)
spec.loader.exec_module(model)
FIELDS=("calls","network","offer","in_person")


def data(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def sumrows(records,**criteria):
    subset=[r for r in records if all(r[k]==str(v) for k,v in criteria.items())]
    return [sum(int(r[k]) for r in subset) for k in FIELDS]


def bound_states(total,success):
    # A relaxed problem using calls and offers only.
    for a in range(1,total):
        for x in range(max(0,success-(total-a)),min(success,a)+1):
            yield a,x


def rating(x,y):
    return Fraction(35-y,240-x)-Fraction(16+y,116+x)


def percent(k,n):
    return int((Decimal(100*k)/Decimal(n)).quantize(Decimal(1),rounding=ROUND_HALF_UP))


class Counts(unittest.TestCase):
    def setUp(self):
        self.source=data(OLD/"ny_detail.csv")
        self.summary={r["unit"]:[int(r[k]) for k in FIELDS] for r in data(OLD/"ny_summary.csv")}
        self.results=data(OUT/"new_york.csv")

    def test_city_contrast_and_scenario_description(self):
        self.assertEqual(len(self.source),36)
        self.assertEqual(len({(r["table"],r["city"]) for r in self.source}),18)
        self.assertEqual(sumrows(self.source),[396,144,56,32])
        self.assertEqual(sumrows(self.source,table=6),[20,9,3,2])
        self.assertEqual(self.summary["Rochester"],[20,8,3,3])
        self.assertEqual([396*2//3,396//3],[264,132])
        self.assertEqual([sumrows(self.source,profile=x)[0] for x in "AB"],[246,150])
        self.assertEqual([self.summary[x][0] for x in "AB"],[240,156])
        printed=[r for r in self.source if r["table"]!="6"]
        residual=data(OUT/"rochester.csv")
        for p,expected in (("A",[7,2,1,1]),("B",[13,6,2,2])):
            self.assertEqual([a-b for a,b in zip(self.summary[p],sumrows(printed,profile=p))],expected)
            self.assertEqual(sumrows(residual,profile=p,basis="conditional_residual"),expected)
            self.assertNotEqual(sumrows(residual,profile=p,basis="labels_swapped"),expected)
            self.assertEqual(sumrows(self.source,table=5,profile=p),sumrows(self.source,table=6,profile=p))

    def test_extremal_certificates_every_margin(self):
        examples=data(OUT/"examples.csv")
        self.assertEqual((len(examples),len(self.results)),(432,12))
        for setting in self.results:
            rows=[r for r in examples if all(r[k]==setting[k] for k in ("margins","scope","extreme"))]
            self.assertEqual(len(rows),36)
            for profile in "AB":
                self.assertEqual(sumrows(rows,profile=profile),self.summary[profile])
            for city in ["NYC","Albany","Buffalo","Rochester"]:
                self.assertEqual(sumrows(rows,city=city),self.summary[city])
            changed=set()
            for r in rows:
                k=(r["table"],r["city"])
                n,m,a,i=(int(r[f]) for f in FIELDS)
                self.assertTrue(0<=i<=a<=n and 0<=m<=n and n>0)
                if setting["margins"]=="nested":
                    self.assertLessEqual(a,m)
                if [n,m,a,i]!=sumrows(self.source,table=k[0],city=k[1],profile=r["profile"]):
                    changed.add(k)
                if k[0]!="6":
                    self.assertEqual(sumrows(self.source,table=k[0],city=k[1]),
                                     sumrows(rows,table=k[0],city=k[1]))
                self.assertEqual(r["flag_selected"]=="1",k[0] not in ("6","9"))
            self.assertIn(("6","Rochester"),changed)
            self.assertLessEqual(len(changed),{"one":1,"at_most_two":2,"free":18}[setting["scope"]])
            self.assertEqual(sumrows(rows,flag_selected=1),[356,131,51,29])
            a,b=[sumrows(rows,flag_selected=1,profile=p) for p in "AB"]
            self.assertEqual(Fraction(a[2],a[0])-Fraction(b[2],b[0]),Fraction(setting["a_minus_b_exact"]))
            self.assertEqual((a[0],a[2],b[0],b[2]),tuple(int(setting[k]) for k in
                              ("a_calls","a_offers","b_calls","b_offers")))

    def test_relaxed_outer_bounds_meet_feasible_certificates(self):
        # If only T9 and Rochester change, the retained rows still yield the
        # same rates. Otherwise T9 stays fixed, and we may relax Rochester.
        ronly=[rating(15,1)]
        local=[rating(8+c,k) for c,k in bound_states(20,3)]
        free=[rating(a+b,x+y) for (a,x),(b,y) in product(bound_states(20,3),bound_states(20,2))]
        for row in self.results:
            rates={"one":ronly,"at_most_two":local,"free":free}[row["scope"]]
            check=min if row["extreme"]=="minimum" else max
            self.assertEqual(Fraction(row["a_minus_b_exact"]),check(rates))
            self.assertEqual(len(set(rates)),int(row["distinct_differences"]))
        self.assertLess(min(local),0)
        self.assertGreater(max(local),0)

    def test_free_split_counts_by_disjoint_categories(self):
        # Nested model is a split of four disjoint classes, removing the
        # all-A and all-B cases. For the weaker model split offers and
        # remaining calls first, then count possible confirmations.
        def count(n,network,offer,ip):
            nested=(ip+1)*(offer-ip+1)*(network-offer+1)*(n-network+1)-2
            weak=0
            for i,v,other in product(range(ip+1),range(offer-ip+1),range(n-offer+1)):
                adult=i+v+other
                if 0<adult<n:
                    weak+=min(network,adult)-max(0,network-(n-adult))+1
            return nested,weak
        for kind,i in (("nested",0),("separate",1)):
            expected=count(20,8,3,3)[i]*count(20,4,2,1)[i]
            self.assertEqual({int(r["omitted_split_pairs"]) for r in self.results
                              if r["scope"]=="free" and r["margins"]==kind},{expected})

    def test_denominators_and_ties(self):
        for r in data(OUT/"selected_rates.csv"):
            n,k,p,q=map(int,[r["calls"],r["offers"],r["success"],r["complement"]])
            self.assertEqual(percent(k,n),int(r["recomputed_success"]))
            self.assertEqual(percent(n-k,n),int(r["rounded_separately"]))
            matches=[str(d) for d in range(k,n+1) if percent(k,d)==p and p+q==100]
            self.assertEqual(" ".join(matches) or "none",r["possible_denominators"])
        for r in data(OUT/"australia.csv"):
            k,n,p=map(int,[r["count"],r["printed_or_assumed_base"],r["display_percent"]])
            rate=percent if r["rule"]=="nearest" else lambda a,b:int(Decimal(100*a)/b)
            self.assertEqual(rate(k,n),int(r["at_base"]))
            ns=" ".join(str(d) for d in range(k,103) if rate(k,d)==p)
            ks=" ".join(str(a) for a in range(n+1) if rate(a,n)==p)
            self.assertEqual(ns or "none",r["possible_denominators_up_to_102"])
            self.assertEqual(ks or "none",r["numerators_at_base"])
        self.assertEqual(percent(1,8),13)
        self.assertEqual(percent(7,8),88)
        with self.assertRaises(ValueError):
            model.percent(4,3)

    def test_coverage_by_independent_set_union_recursion(self):
        possible={0}
        for band in [42,16,8,3,4]:
            possible={previous+band-overlap for previous in possible
                      for overlap in range(max(0,previous+band-72),min(previous,band)+1)}
        rows=data(OUT/"year_bands.csv")
        self.assertEqual(possible,{int(r["covered"]) for r in rows})
        self.assertEqual((min(possible),max(possible)),(42,72))
        for r in rows:
            self.assertEqual(int(r["extra_memberships"])-int(r["unclassified_of_72"]),1)
            self.assertEqual(int(r["partition"]),0)

    def test_reproducible(self):
        with tempfile.TemporaryDirectory(dir=HERE) as folder:
            anew=Path(folder)/"fresh"
            model.build(anew)
            self.assertEqual({x.name:x.read_bytes() for x in OUT.iterdir()},
                             {x.name:x.read_bytes() for x in anew.iterdir()})


if __name__=="__main__":
    unittest.main()
