"""CP-02. Coverage, overlap, budget, geography and file checks."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import run


class InvestmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables=run.analyze()
        cls.origins,cls.sites=run.load(run.HERE)

    def test_inclusive_reach_and_deduplication(self):
        o={str(i):dict(county=c,households=10,no_vehicle=3,lat=0,lon=i)
           for i,c in enumerate(run.COUNTIES)}
        base=dict(day=1,evening=1,cost=0,lat=0,lon=0)
        a=dict(base,cost=100,lon=1)
        plans=list(run.scores(o,{"H":base,"A":a,"B":a},"day",10))
        both=plans[-1]
        self.assertEqual((both["base_no_vehicle"],both["added_no_vehicle"],
                          both["duplicate_no_vehicle"],both["final_no_vehicle"]),(3,3,3,6))
        self.assertEqual(run.choose(plans,99,"added_households")["plan"],"none")
        self.assertEqual(run.choose(plans,100,"added_households")["plan"],"A")

    def test_distance(self):
        a=dict(lat=0,lon=0)
        b=dict(lat=4/111,lon=3/83)
        self.assertAlmostEqual(run.minutes(a,b), 25.625)
        self.assertEqual(run.minutes(a,a),10)

    def test_ph01_compatibility(self):
        base=next(r for r in self.tables["plans"] if r["window"]=="day"
                  and r["cutoff_min"]==30 and r["plan"]=="none")
        self.assertEqual(base["base_no_vehicle"],3283)
        self.assertEqual(len(self.origins),201)

    def test_inventory_and_hours(self):
        self.assertEqual(len(self.tables["plans"]),144)
        self.assertEqual(len(self.tables["decisions"]),72)
        for row in self.tables["plans"]:
            self.assertEqual(row["base_no_vehicle"]+row["added_no_vehicle"],row["final_no_vehicle"])
            self.assertLessEqual(row["final_no_vehicle"],18435)
            self.assertGreaterEqual(row["duplicate_no_vehicle"],0)
            if row["window"]=="evening":
                self.assertNotIn("B",row["plan"])
        for r in self.tables["decisions"]:
            self.assertLessEqual(r["cost_usd"],r["budget_usd"])

    def test_base_choices(self):
        winners=[r["plan"] for r in self.tables["decisions"]
                 if (r["window"],r["cutoff_min"],r["budget_usd"])==("day",30,90000)]
        self.assertEqual(winners,["A+C","A+C","B","A+E"])

    def test_invalid_partner(self):
        with TemporaryDirectory() as t:
            src=Path(t)
            (src/"tracts.csv").write_bytes((run.HERE/"tracts.csv").read_bytes())
            sites=run.read(run.HERE/"partners.csv")
            sites[0]["evening"]="unknown"
            with (src/"partners.csv").open("w",encoding="utf8",newline="") as f:
                w=csv.DictWriter(f,fieldnames=sites[0])
                w.writeheader()
                w.writerows(sites)
            with self.assertRaises(ValueError):
                run.load(src)

    def test_reproduction(self):
        with TemporaryDirectory() as t:
            run.save(Path(t),self.tables)
            for key in ("minutes","plans","decisions"):
                f=key+".csv"
                self.assertEqual((Path(t)/f).read_bytes(),(run.HERE/"results"/f).read_bytes())


if __name__=="__main__":
    unittest.main()
