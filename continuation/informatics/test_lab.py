"""Offline acceptance of fixed cases and separate hand calculations."""
import csv, json, tempfile, unittest, sys, os
import run
from pathlib import Path

FULL=os.environ.get("EXTERNAL")=="1"

class Audit(unittest.TestCase):
    def test_manual_visit(self):
        target,msg=run.visits()
        self.assertEqual(target["Encounter/v1"]['minutes'],20)
        self.assertEqual(target["Encounter/v1"]['start'],1777697400)
        self.assertFalse(msg['entry'][1]['resource']['active'])
    def test_broken_identity(self):
        row=run.read("HI-04","forms.csv")[0]
        for field in ["desk_route","desk_id","intake_id","confirmed_language"]:
            self.assertEqual(run.intake({**row,field:""},"confirm")[0],"hold")
    def test_nonbooked(self):
        rows=run.read("HI-01","slots.csv")
        self.assertEqual(run.utilization(rows[4:],set())[0],"hold")
        self.assertEqual(run.utilization(rows[:3],{"v1","v2","v3"})[0],"3/3")
    def test_source_difference(self):
        self.assertEqual(run.classify({"1":{"speed":0}},{"rows":{"1":{"speed":None}}}),("mismatch","1.speed"))
    def test_clean_output(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"empty"
            trials=run.run(out,FULL)
            result=run.ROOT/"results"
            self.assertEqual({p.name for p in out.iterdir()},{p.name for p in result.iterdir()})
            for p in out.iterdir():
                if FULL or p.name!='trials.csv':
                    self.assertEqual(p.read_bytes(),(result/p.name).read_bytes(),p.name)
            self.assertEqual(len(trials),51)
            self.assertEqual(sum(t["outcome"]=="reject" for t in trials),37)
            if FULL:
                self.assertEqual(sum(t["schema"]=="reject" for t in trials),4)
                self.assertEqual(sum(t["parser"]=="reject" for t in trials),1)
                self.assertTrue(all(t["after_parser"]==t["outcome"] for t in trials if t["parser"]=="pass"))
            w=json.loads((out/"recovered-A.json").read_text())["rows"]
            self.assertEqual(w["1"]["speed"],0)
            self.assertIsNone(w["7"]["speed"])
            self.assertEqual(w["2"]["received"],59)
            with (out/"audit.csv").open() as f:
                audit=list(csv.DictReader(f))
            for mode,entered,ok in (("dual",23,3),("prefill",11,3),("confirm",12,4)):
                rows=[row for row in audit if row["trial"]==mode]
                self.assertEqual(sum(int(r["field"][0]) for r in rows),entered)
                self.assertEqual(sum(r["outcome"]=="complete" for r in rows),ok)

if __name__=="__main__": unittest.main()
