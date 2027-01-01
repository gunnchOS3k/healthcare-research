import unittest,tempfile
from pathlib import Path
import run
class Cases(unittest.TestCase):
    def test_response(self):
        main,trace=run.transfers()
        self.assertEqual([r['deadline_gaps'] for r in main],[7,2,4,2,5])
        r=next(x for x in trace if x['task']=='J5' and x['setting']=='backup 30 extra 0')
        self.assertEqual((r["owner"],r["accepted_min"],r["dual_reply"]),("F2",70,1))
    def test_windows(self):
        self.assertEqual(run.allocate([([0,1],False),([0],True)],[1,1]),((0,2),(1,0)))
        self.assertEqual(run.allocate([([0],False),([0],True)],[1,1])[1],(2,0))
        for x in run.scheduling()[0]:
            self.assertTrue(x["greedy"]<=x["placed"]<=min(6,x["feasible"]))
    def test_versions(self):
        g=run.read("EX-04","rubric","gate")[2]
        f=run.read("EX-04","files","record")
        self.assertEqual(run.screen(g,f,"v2",3)[2],"version")
        self.assertEqual(run.screen(g,f,"v1",1)[2],"unverified")
        self.assertEqual(run.screen(g,[],"v1",2)[2],"absent")
    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"new"
            run.build(out)
            self.assertEqual(len(list(out.iterdir())),6)
            for p in out.iterdir():self.assertEqual(p.read_bytes(),(run.ROOT/"results"/p.name).read_bytes())
if __name__=="__main__":unittest.main()
