from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
import csv
import generate
import run


class Checks(unittest.TestCase):
    def test_recreation(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            generate.save(p)
            run.run(p/'results')
            files=list(p.rglob('*.csv'))
            self.assertEqual(len(files),9)
            for path in files:
                self.assertEqual(path.read_bytes(),(run.ROOT/path.relative_to(p)).read_bytes())

    def test_balance(self):
        data=[list(map(int,r)) for r in run.raw('SC-02','orders')]
        for b in [0,20,35]:
            for common in [0,1]:
                rows=list(run.inventory(data,7,common,b))
                self.assertEqual(sum(r[3] for r in rows)+sum(rows[-1][-2:]),860)
                if common:
                    self.assertEqual(rows,list(run.inventory(data,7,1,0)))
        with self.assertRaises(ValueError):
            list(run.inventory(data,-1,1,0))

    def test_fleet(self):
        with (run.ROOT/'results/SC-03.csv').open() as f:
            summary={r[0]:r[1:] for r in list(csv.reader(f))[1:]}
        self.assertEqual(float(summary['0-60-26000-0'][0]),22075+60*578)
        self.assertTrue(all(r[3]=='0' for x,r in summary.items() if '-22000-' in x and not x.endswith('-0')))
        self.assertEqual(sum(int(v[-1]) for v in summary.values()),8)

    def test_scores(self):
        with (run.ROOT/'results/SC-04.csv').open() as f:
            scores={r[0]:r for r in list(csv.reader(f))[1:]}
        self.assertAlmostEqual(float(scores['12-0-85-1'][3]),50*(1+528/619),places=5)
        self.assertEqual(scores['12-0-100-1'][1],'0')
        self.assertEqual(scores['12-0-85-2'][1],'3')

    def test_flex(self):
        rows=[(2,10,11,25,10,2),(1,8,10,40,10,1)]
        self.assertEqual(run.mixes(rows,0,0,27),(28,[]))
        self.assertEqual(run.mixes(rows,0,0,30)[1][0],(60,30,(0,1)))
