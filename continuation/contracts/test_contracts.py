import unittest, tempfile
from pathlib import Path
import run
class Terms(unittest.TestCase):
    def test_repeat(self):
        _,ledger,_=run.requests()
        a=[(x["end_day"],x["checks"],x["rounds"]) for x in ledger if x["case"]=="A08" and "1d prevent none" in x["setting"]]
        self.assertEqual(a,[(11,9,9),(6,9,4)])
    def test_cents(self):
        self.assertEqual(run.split(120000,90000,150000,20,0),(96000,24000,20))
        for x in [89999,90000,149999,150000,150001]:
            p,i,share=run.split(x,90000,150000,20,0)
            self.assertEqual((run.split(x+1,90000,150000,20,0)[0]-p)*100,share)
            self.assertEqual(p+i,x)
        with self.assertRaises(ValueError):run.split(1,500,50,20,0)
    def test_integer(self):
        self.assertEqual(run.threshold(20000,100,100,0,[1]*5),(40,500))
        self.assertEqual(run.threshold(20000,100,0,5,[1]*5),(None,0))
        self.assertEqual(run.threshold(20000,100,100,5,[0,0,1,1,1])[0],81)
        with self.assertRaises(ValueError):run.threshold(20000,100,100,5,[1]*4)
    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"copy"
            run.build(p)
            self.assertEqual(len(list(p.iterdir())),9)
            for path in p.iterdir():self.assertEqual(path.read_bytes(),(run.ROOT/"results"/path.name).read_bytes())
if __name__=="__main__":unittest.main()
