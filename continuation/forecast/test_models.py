import csv
import unittest
from pathlib import Path
import tempfile
import generate
import run


class TestAudit(unittest.TestCase):
    def test_timing(self):
        rows = run.read('AI-02/inputs/events.csv')
        a = run.cases(rows)
        self.assertAlmostEqual(run.fit(a,0)[0,-1],.1)
        b = {k:(i,1-x,1-y if k[0]>120 else y) for k,(i,x,y) in a.items()}
        self.assertEqual(run.fit(a,0),run.fit(b,0))
        self.assertNotEqual(run.fit(a,1),run.fit(b,1))
        with self.assertRaises(ValueError):
            run.cases(rows[:-1])

    def test_forecast(self):
        observed = {(s,int(d)):int(y) for d,s,y in run.read('AI-03/inputs/areas.csv')}
        with (run.ROOT/'results/origins.csv').open() as f:
            for code,d,actual,pred,miss in list(csv.reader(f))[1:]:
                k,_,s = code.split('-')
                history = sorted((t,y) for (site,t),y in observed.items()
                                 if site==s and t<int(d) and (int(d)-t)%7==0)
                self.assertEqual(float(pred),sum(y for t,y in history[-int(k):])/int(k))
                self.assertEqual(int(miss),int(int(actual)>float(pred)))
        with self.assertRaises(ValueError):
            run.wilson(0,0)

    def test_recreate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            generate.save(p)
            run.run(p/'results')
            files = list(p.rglob('*.csv'))+list(p.rglob('*.svg'))
            self.assertEqual(len(files),7)
            for file in files:
                self.assertEqual(file.read_bytes(),(run.ROOT/file.relative_to(p)).read_bytes())
