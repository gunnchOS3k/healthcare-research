"""Independent integer scans, small-set checks and local regeneration."""
from pathlib import Path
import csv
from fractions import Fraction
import importlib.util
from itertools import product
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("g15_inactive_bounds", HERE/"bounds.py")
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


def read(name):
    with (HERE/"results"/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def display(k,n):
    whole, partial = divmod(100*k,n)
    return whole+int(partial*2 >= n)


class CheckBounds(unittest.TestCase):
    def test_source_margins(self):
        # Directly add published Table 2 categories, using neither the total
        # cells transcribed in available.csv nor the production subtraction.
        categories = {
            "Biological Sex":[(16362,10906),(10495,3075)],
            "Race/Ethnicity":[(2103,1432),(13817,7565),(8336,3453),(1634,990)],
            "Language Spoken":[(22234,13192),(3408,658),(320,97)],
            "Partner/marital status":[(20525,10679),(4926,3003)],
            "Insurance type":[(18724,7574),(8029,6396)],
            "Current smoker":[(18357,11696),(5604,1910)]}
        for r in read("missing"):
            no, yes = map(sum, zip(*categories.pop(r["field"])))
            self.assertEqual((no+int(r["missing_no"]),yes+int(r["missing_yes"])),(26870,13982))
            self.assertEqual(40852-no-yes,int(r["missing_total"]))
        self.assertFalse(categories)
        self.assertEqual(9435+17435+8165+5817,40852)
        self.assertEqual(sum(int(r["missing_total"]) for r in read("missing")
                             if r["in_methods_list"]=="1"),5893)

    def test_partition_by_enumeration(self):
        n = 26870
        direct = {}
        pending = [j for j in range(n+1) if display(j,n)==43]
        for m in range(n+1):
            if display(m,n)==23:
                possibles=[j for j in pending if j+m <= n and display(n-j-m,n)==34]
                if possibles:
                    direct[m]=min(possibles),max(possibles),len(possibles)
        self.assertEqual(sum(v[2] for v in direct.values()),54271)
        self.assertEqual(9435-max(direct),3121)
        for r in read("partition"):
            m = int(r["no_information"])
            self.assertEqual(direct.pop(m), tuple(int(r[k]) for k in
                ["pending_min","pending_max","triples"]))
            self.assertEqual(int(r["other_max"]),n-m-int(r["pending_min"]))
            self.assertEqual(int(r["other_min"]),n-m-int(r["pending_max"]))
        self.assertFalse(direct)
        hit = [r for r in read("permutations") if r["numeric_matches"]=="3"]
        self.assertEqual(len(hit),1)
        self.assertEqual(tuple(hit[0][k] for k in ("column_for_43","column_for_23","column_for_34")),
                        ("Not Activated","No Information","Enrolled"))
        self.assertEqual([display(v,40852) for v in [17435,9435,13982]],[43,23,34])

    def test_whole_and_rounding(self):
        valid = [x for x in range(26871) if display(13982,40852-x)==46]
        row = read("whole")[0]
        self.assertEqual(valid,list(range(int(row["inactive_to_exclude_low"]),
                                          int(row["inactive_to_exclude_high"])+1)))
        self.assertEqual((min(valid)-9435,max(valid)-9435),(688,1348))
        for n in range(1,101):
            for p in (23,34,37,43,46,50):
                lo, hi = b.counts(n,p)
                self.assertEqual([j for j in range(n+1) if display(j,n)==p],list(range(lo,hi+1)))
            for a in range(1,n+1):
                lo, hi = b.exclusions(n,a,46)
                self.assertEqual([j for j in range(n-a+1) if display(a,n-j)==46],list(range(lo,hi+1)))
        self.assertTrue(b.compatible(200,91,46))
        self.assertFalse(b.compatible(200,93,46))

    def test_attainability_union_small_sets(self):
        # Every mask is a subset of four abstract positions.
        possible = {}
        for x,y,z in product(range(16),repeat=3):
            sizes = tuple(bin(i).count("1") for i in (x,y,z))
            possible.setdefault(sizes,set()).add(bin(x|y|z).count("1"))
        for sizes, unions in possible.items():
            a,c = b.union_range(sizes,4)
            self.assertEqual(unions,set(range(a,c+1)))

    def test_model_scan(self):
        # Enumerate every feasible intersection directly using independent
        # division and parity. Never materialize an individual record.
        cases = {(int(r["model_n"]),int(r["active"])):r for r in read("feasible")}
        self.assertEqual(len(cases),598)
        summary = {(int(r["model_n"]),int(r["fields"])):r for r in read("models")}
        for c in (34724,34687):
            self.assertEqual(int(summary[c,5]["min_unexplained_drop"]),40852-c-5893)
            self.assertEqual(int(summary[c,5]["pair_count"]),0)
            total, lower, upper = 0, 9436, -1
            for a in range(13983):
                if display(a,c)!=37:
                    continue
                drop_yes,drop_no = 13982-a,26870-(c-a)
                if not (542 <= drop_yes <= 1266 and 2909 <= drop_no <= 6346):
                    continue
                possible = [x for x in range(9436)
                            if x <= c-a and 9435-x <= drop_no and display(a,c-x)==46]
                if not possible:
                    continue
                r = cases.pop((c,a))
                self.assertEqual(possible,list(range(int(r["no_info_in_model_low"]),
                                                     int(r["no_info_in_model_high"])+1)))
                self.assertEqual(len(possible),int(r["compatible_pairs"]))
                self.assertTrue(all(display(x,c-a)>23 for x in possible))
                self.assertEqual(int(r["also_display_23"]),0)
                self.assertEqual(int(r["no_info_dropped_high"]),9435-min(possible))
                self.assertEqual(int(r["retained_low"]),c-max(possible))
                total += len(possible)
                lower = min(lower,min(possible))
                upper = max(upper,max(possible))
            self.assertEqual(total,int(summary[c,6]["pair_count"]))
            self.assertEqual((9435-upper,9435-lower),
                tuple(int(summary[c,6][s]) for s in ["no_info_dropped_low","no_info_dropped_high"]))
            self.assertLess(upper,9435)
        self.assertFalse(cases)

    def test_rate_ceiling_needs_no_model_size(self):
        # Even the supremum using the two upper rounding endpoints misses 45.5%.
        r, m = Fraction(375,1000), Fraction(235,1000)
        self.assertLess(r/(1-m*(1-r)), Fraction(455,1000))
        self.assertEqual(display(13000,34724),37)
        self.assertEqual(display(13000,34724-6500),46)
        self.assertEqual(display(13000,34724-6300),46)

    def test_learner_case(self):
        r, = (v for v in read("feasible") if v["model_n"]=="34687" and v["active"]=="12900")
        self.assertEqual([int(r[k]) for k in ("no_info_in_model_low","no_info_in_model_high",
                          "max_to_display_23","compatible_pairs")],[6336,6945,5119,610])
        self.assertEqual([display(12900,34687-x) for x in [0,6400,6600,9435]],[37,46,46,51])
        self.assertEqual([f"{100*12900/(34687-x):.2f}" for x in [0,6400,6600,9435]],
                         ["37.19","45.60","45.93","51.09"])

    def test_local_reproduction(self):
        with tempfile.TemporaryDirectory(dir=HERE) as td:
            tmp = Path(td)/"new"
            self.assertEqual(b.run(tmp), b.run())
            self.assertEqual(sorted(q.name for q in tmp.iterdir()),
                             sorted(q.name for q in (HERE/"results").iterdir()))
            for f in tmp.iterdir():
                self.assertEqual(f.read_bytes(),(HERE/"results"/f.name).read_bytes())
            with self.assertRaises(FileExistsError):
                b.run(tmp)


if __name__ == "__main__":
    unittest.main()
