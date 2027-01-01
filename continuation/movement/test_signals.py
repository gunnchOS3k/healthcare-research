import math
import tempfile
import unittest
from pathlib import Path
import generate
import run


class Signals(unittest.TestCase):
    def test_alias(self):
        def wave(f):
            return [math.cos(2*math.pi*f*i/80) for i in range(320)]
        for f in [3,5,7,9,13]:
            self.assertEqual(run.spectrum(wave(f),40,'none'),f)
        self.assertEqual(run.spectrum(wave(5),8,'none'),3)
        self.assertEqual(run.spectrum(wave(13),40,'alternate'),7)

    def test_trigger(self):
        self.assertEqual(run.trigger([.5,.5,.5],.5,'hold'),2)
        self.assertIsNone(run.trigger([1,0,1],.5,'twice'))
        self.assertEqual(run.trigger([1,0,0,1],.5,'twice'),3)
        self.assertIsNone(run.trigger([0]*40,.45,'once'))

    def test_counts(self):
        self.assertEqual(run.peaks([0,.5,.9,.9,0,1,.2],4),[2])
        self.assertEqual(run.consistency([1]+[0]*19+[1], 'pace'),1)
        self.assertAlmostEqual(run.consistency([1]+[0]*19+[1], 'count'),.2)
        for k,n,y in run.read(run.ROOT/'WR-05/inputs'):
            self.assertEqual(sum(a<=.5<b for a,b in zip([0]+y,y)),n)

    def test_repeat(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            generate.save(p)
            run.run(p/'results')
            files=[x for x in p.rglob('*') if x.is_file()]
            self.assertEqual(len(files),17)
            for f in files:
                self.assertEqual(f.read_bytes(),(run.ROOT/f.relative_to(p)).read_bytes())
            folder=p/'WR-04/inputs'
            with (folder/'signals.csv').open('a') as f:
                f.write('full-0,0,0\n')
            with self.assertRaises(ValueError):
                run.read(folder)
