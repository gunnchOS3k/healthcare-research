import tempfile
import unittest
from pathlib import Path
import run


class Audit(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            run.run(dest)
            for name in ('HA-01.csv','HQ-01.csv','exclusions.csv'):
                self.assertEqual((dest/name).read_bytes(),(run.ROOT/'results'/name).read_bytes())

    def test_controls(self):
        rows = run.read(run.ROOT/'input.csv')
        with self.assertRaises(ValueError):
            run.hospitals(None,rows[:-1]+rows[:1])
        r = rows[1]
        self.assertEqual(run.screen(r,140,False),'included')
        self.assertEqual(run.screen(r,141,False),'floor')
        self.assertEqual(run.screen(dict(r,Footnote='1'),1,True),'small')
        self.assertEqual(run.screen(dict(r,Footnote='29'),1,False),'partial')
        self.assertEqual(run.screen(dict(r,**{'End Date':'06/30/2026'}),1,True),'other_window')
        with self.assertRaises(ValueError):
            run.screen(dict(r,Score='Not Available'),1,False)
        with self.assertRaises(ValueError):
            run.extract(b'wrong release')

    def test_center(self):
        rows = run.read(run.ROOT/'input.csv')
        scores = sorted(float(r['Score']) for r in rows if r['Measure ID']=='READM_30_HF' and not r['Footnote'])
        self.assertEqual(len(scores),84)
        self.assertEqual((scores[41]+scores[42])/2,21)
        self.assertEqual(run.paired([0,2]),[1,1-1.96,1+1.96])
