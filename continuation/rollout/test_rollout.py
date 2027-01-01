import unittest,tempfile
from pathlib import Path
import run

class Rollout(unittest.TestCase):
    def test_queue(self):
        rows=run.queue(run.get("DH-03","week"),2,6,2)
        self.assertEqual([r["closing"] for r in rows[:3]],[85,165,175])
        self.assertEqual(sum(r["handled"] for r in rows)+rows[-1]["closing"],1380)
        self.assertEqual(rows[-1]["closing"],110)
    def test_requirements(self):
        counts,_=run.requirements()
        self.assertEqual([x["traceable"] for x in counts],[2,1,4,2,4,3,6,4])
        with self.assertRaises(ValueError):
            run.assess(dict(required="1",passed="2"),30)
    def test_future(self):
        base=run.get("RA-05","dossier")
        new=base+run.get("RA-05","additions")
        self.assertEqual(run.evaluate(base,15,30),run.evaluate(new,15,30))
        self.assertEqual(run.evaluate(new,55,30)[4]["passed"],1)
        self.assertEqual(run.evaluate(new,55,30)[1]["gap"],"stale")
        with self.assertRaises(ValueError):run.evaluate(base+base,15,30)
    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"copy"
            run.build(out)
            self.assertEqual(len(list(out.iterdir())),7)
            for p in out.iterdir():self.assertEqual(p.read_bytes(),(run.ROOT/"results"/p.name).read_bytes())
if __name__=="__main__":unittest.main()
