"""Independent checks on printed percentages and the earlier 144-case comparison."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import importlib.util
import unittest

BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("local_loss_ledger",BASE/"audit.py")
s=importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def table(name):
    with (BASE/"results"/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def displayed(k,n,mode):
    a,b=divmod(10000*k,n)
    return a+int(mode=="nearest" and 2*b>=n)


class Rates(unittest.TestCase):
    def test_figures_and_endpoints(self):
        cells=[(v["section"],v["method"],int(v["hundredths_of_percent"]))
               for v in s.read(BASE/"figures.csv")]
        self.assertEqual(cells,[("5A","ETPC",551),("5A","constant_TPC",287),
            ("5B","ETPC",375),("5B","Gao",369),("5B","Xiao",353),("5B","constant_TPC",287)])
        for _,_,r in cells:
            for mode,policy in [("nearest",ROUND_HALF_UP),("truncate",ROUND_DOWN)]:
                low,high=s.bounds(r,mode)
                for q,inside in [(low,True),(high,False),((low+high)/2,True)]:
                    d=Decimal(q.numerator)*100/Decimal(q.denominator)
                    self.assertEqual(Decimal(r)/100==d.quantize(Decimal("0.01"),rounding=policy),inside)
        self.assertEqual(s.counts(551,20000,"nearest"),(1101,1102))
        with self.assertRaises(ValueError):
            s.counts(551,0,"nearest")

    def test_no_common_factor(self):
        for mode in ["nearest","truncate"]:
            out={v["method"]:v for v in table("definitions") if v["mode"]==mode}
            self.assertGreater(F(out["ETPC"]["denominator_B_over_A_above"]),
                               F(out["constant_TPC"]["denominator_B_over_A_below"]))
            self.assertLess(F(out["ETPC"]["converted_B_per_received_high_pct"]),4)
            self.assertTrue(all(row["converted_overlaps_A"]=="0" for row in out.values()))
        self.assertLess(F(376,10000)/(1-F(376,10000)),F(5505,100000))
        gaps=[F(v["printed_difference_pp"]) for v in table("contrasts")]
        self.assertEqual(gaps,[F(264,100),F(6,100),F(22,100),F(88,100)])

    def test_direct_search(self):
        # Enumerate all possible loss counts up to 6%, beyond every printed rate.
        goals={"5A":{551,287},"5B":{375,369,353,287},
               "both_distinct_loss_counts":{551,375,287,369,353}}
        for mode in ["nearest","truncate"]:
            first={}
            for n in range(1,10001):
                found={displayed(k,n,mode) for k in range(n*6//100+1)}
                for key,required in goals.items():
                    if key not in first and required<=found:
                        first[key]=n
                if len(first)==3:
                    break
            self.assertEqual(len(first),3)
            for row in table("witnesses"):
                if row["mode"]==mode:
                    n=first[row["case"]]
                    self.assertEqual(int(row["first_feasible_denominator"]),n)
                    num=int(row["one_numerator"])
                    value=F(row["printed_pct"])*100
                    # A second ratio with identical display is always available.
                    self.assertEqual(displayed(num,n,mode),value)
                    self.assertEqual(displayed(2*num,2*n,mode),value)

    def test_batch_filter(self):
        rows=table("batches")
        self.assertEqual(len(rows),40)
        for r in rows:
            n=int(r["hypothetical_sent"])
            self.assertEqual(n*int(r["instants_per_batch"]),15000)
            found={displayed(k,n,"nearest") for k in range(n+1)}
            self.assertEqual({287,551}<=found,r["5A_possible"]=="1")
            self.assertEqual({287,375,369,353}<=found,r["5B_possible"]=="1")
        self.assertEqual([r["instants_per_batch"] for r in rows
                          if r["5A_possible"]==r["5B_possible"]=="1"],["1","2"])

    def test_independent_frame_replay(self):
        # Rebuild actions from circular loss starts rather than trusting totals.
        records=s.selected("examples")
        index={(r["rule"],int(r["loss_start"]),int(r["notice_start"])):
               [int(r["tick12"]),int(r["tick13"])] for r in records}
        for rule in ("oldest","certified"):
            total=Counter()
            for i in range(12):
                for j in range(12):
                    lost=[(p-i)%12<4 for p in range(12)]
                    acts=[]
                    for t in [12,13]:
                        hidden=[(p-j)%12<4 and t==12 for p in range(12)]
                        if rule=="oldest":
                            a=next((p for p in range(12) if lost[p] and not hidden[p]),-1)
                        else:
                            fits=[]
                            for start in [0,4,8]:
                                whole=slice(start,start+4)
                                count=sum(lost[whole])
                                if not any(hidden[whole]) and 0<count<=14-t:
                                    fits.append((count,start+lost[whole].index(True)))
                            a=min(fits)[1] if fits else -1
                        acts.append(a)
                        if a!=-1:
                            total["attempts"]+=1
                            if t==13:
                                total["failed"]+=1
                            else:
                                lost[a]=False
                    self.assertEqual(acts,index[rule,i,j])
                    total["positions"]+=sum(lost)
                    total["reports"]+=sum(any(lost[x:x+4]) for x in (0,4,8))
            expected={"initial_positions":(576,1728),"retry_attempts":(total["failed"],total["attempts"]),
                      "all_attempts":(576+total["failed"],1728+total["attempts"]),
                      "positions_after_retry":(total["positions"],1728),
                      "incomplete_reports":(total["reports"],432)}
            for row in table("fictional"):
                if row["rule"]!=rule:
                    continue
                a,n=expected.pop(row["unit"])
                self.assertEqual((a,n),(int(row["missing_or_failed"]),int(row["denominator"])))
                self.assertAlmostEqual(a*100/n,float(row["percentage"]),places=7)
            self.assertFalse(expected)

    def test_reproduction(self):
        with TemporaryDirectory(dir=BASE) as d:
            fresh=Path(d)/"new"
            self.assertEqual(s.run(),s.run(fresh))
            for p in (BASE/"results").glob("*.csv"):
                self.assertEqual(p.read_bytes(),(fresh/p.name).read_bytes())
            with self.assertRaises(FileExistsError):
                s.run(fresh)


if __name__=="__main__":
    unittest.main()
