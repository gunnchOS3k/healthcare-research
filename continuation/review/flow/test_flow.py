from run import *
import unittest,tempfile
class Test(unittest.TestCase):
    def test_reversal(self):
        # Unweighted (-6+1+1)/3 below zero, pooled (-6+5+5)/11 above zero
        m,se,j=ratio([1,5,5],[-6,5,5])
        self.assertAlmostEqual(m,4/11)
        self.assertAlmostEqual(j,st.stdev([1,-1/6,-1/6])*2/math.sqrt(3))
        self.assertEqual(ratio([2,0,2],[6,0,6]),(3,0,0))
    def test_rejections(self):
        with self.assertRaises(ValueError):ratio([0,0],[0,0])
        with self.assertRaises(ValueError):tally(dict(visits=6,bay_active=1,bay_done=4,bay_long_pct=0),'bay')
        with self.assertRaises(ValueError):tally(dict(visits=6,bay_active=2,bay_done=4,bay_long_pct=14),'bay')
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as t:
            file=Path(t)/'check.csv';run(file)
            self.assertEqual(file.read_bytes(),(D/'weighted.csv').read_bytes())
