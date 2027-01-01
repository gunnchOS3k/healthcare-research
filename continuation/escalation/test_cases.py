import unittest,tempfile
from pathlib import Path
import run

class AdministrativeCases(unittest.TestCase):
    def test_reports(self):
        summaries,detail=run.ownership()
        expected={"R01":105,"R02":120,"R04":135,"R06":150,"R10":None}
        times={r["ticket"]:r["accepted"] for r in detail if r["setting"]=="A returns 90, lead only" and r["state"]!="on time"}
        self.assertEqual(times,expected)
        for row in summaries:
            self.assertEqual(row["late"]+row["on_time"]+row["unassigned"],10)
        for role in ("leadA","leadB","cover"):
            for row in summaries:
                elapsed=[r for r in detail if r["setting"]==row["setting"] and r["owner"]==role]
                self.assertTrue(all(r["accepted"]<=s["start"] for r,s in zip(elapsed,elapsed[1:])))
                self.assertTrue(all(r["accepted"]<=(210 if role=="cover" else 240) for r in elapsed))
    def test_response(self):
        summaries,detail=run.complaints()
        logs={r["case"]:r for r in detail if r["setting"]=="central A starts 0 transfer 30"}
        self.assertEqual(logs["Q02"]["late_min"],0)
        self.assertEqual(logs["Q04"]["response"],135)
        self.assertEqual({k for k,r in logs.items() if r["change"]=="new miss"},{"Q04","Q05","Q08"})
        for r in summaries:
            base=next(b["late_cases"] for b in summaries if b["setting"].startswith("unit A starts "+r["setting"].split()[3]+" "))
            self.assertEqual(base-r["recovered"]+r["new_misses"],r["late_cases"])
    def test_gaps(self):
        summaries,detail=run.dashboard()
        trend=[x for x in detail if x['setting']=="rate either 3 weeks"]
        self.assertEqual([x['week'] for x in trend if x['series']=="S5" and x['review']],[6])
        self.assertEqual([x['week'] for x in trend if x['series']=="S4" and x['review']],[])
        self.assertTrue(all(x["detected"]+x["missed"]==5 and x["exceptions"]==2 for x in summaries))
        self.assertTrue(all(not r["review"] for r in detail if r["exception"]))
    def test_invalid(self):
        with self.assertRaises(ValueError):run.desk([],"unit",30,0)
        with self.assertRaises(ValueError):list(run.flags({},{},"rate",1,"spike"))
        with self.assertRaises(ValueError):run.appointments([],{},None,30,0)
    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"replay"
            run.build(p)
            self.assertEqual(len(list(p.glob("*.csv"))),6)
            for path in p.glob("*.csv"):
                self.assertEqual(path.read_bytes(),(run.ROOT/"results"/path.name).read_bytes())

if __name__=="__main__":unittest.main()
