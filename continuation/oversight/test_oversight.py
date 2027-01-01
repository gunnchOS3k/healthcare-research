import unittest,tempfile
from pathlib import Path
import run

class Oversight(unittest.TestCase):
    def test_fact(self):
        data=list(run.inventory("AI-04"))
        self.assertEqual(data[0][-2:],(["late","rule"],"monitor"))
        self.assertEqual(data[5][-2:],(["rule"],"review"))
        with self.assertRaises(ValueError):run.defects(dict(scheduled=0,late=0),{})
    def test_matrix(self):
        _,trace=run.reviewers()
        allreads=[r for r in trace if r["setting"]=="all specialist up to 12"]
        self.assertEqual([r["brief"] for r in allreads if r["escaped"]],["D11"])
        self.assertEqual([r["brief"] for r in allreads if r["false_hold"]],["D10"])
        self.assertEqual([r["brief"] for r in trace if r["setting"]=="high peer up to 3" and r["second"]!="unread"],["D01","D02","D04"])
    def test_provenance(self):
        _,trace=run.governance()
        self.assertEqual([x["brief"] for x in trace if x["setting"]=="complete stage 4" and x["passes"]],["D01","D02","D08","D10","D12"])
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"new"
            run.build(p)
            self.assertEqual(len(list(p.iterdir())),6)
            for file in p.iterdir():self.assertEqual(file.read_bytes(),(run.ROOT/"results"/file.name).read_bytes())
if __name__=="__main__":unittest.main()
