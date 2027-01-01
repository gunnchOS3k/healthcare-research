from decimal import Decimal as D
import tempfile
from pathlib import Path
from itertools import product
import unittest
import run


class Audit(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)
            run.run(path)
            for file in ('board.csv','nominal.csv','threshold.csv'):
                self.assertEqual((path/file).read_bytes(),(run.ROOT/'results'/file).read_bytes())

    def test_check_thresholds(self):
        base = run.terms('subscribe',0,0,0,0,D('.55'))[0]
        for b, lag, d, extra in product((D('.80'),D('.65')),(0,6),(D(0),D('.1')),(0,2000,2001)):
            flag, x = run.crossover(b,lag,d,extra)

            def difference(a):
                return run.terms('purchase',a,b,D(lag),d,D('.55'),extra)[0]-base

            if flag == 'barred':
                self.assertEqual(extra,2001)
            elif flag == 'no_strict_win':
                self.assertLessEqual(difference(1),0)
            else:
                self.assertLess(difference(x-D('.0001')),0)
                self.assertGreater(difference(x+D('.0001')),0)

    def test_boundaries(self):
        self.assertEqual(run.terms('purchase',1,1,0,0,1)[3:],(50000,50000))
        self.assertEqual(run.terms('subscribe',0,0,0,0,0)[1:],(5000,34000,0,0))
        self.assertEqual(run.terms('purchase',D('.3'),D('.8'),0,0,D('.55'))[3:],(14850,39600))
        with self.assertRaises(ValueError):
            run.terms('purchase',0,0,15,0,0)
