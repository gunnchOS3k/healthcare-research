import unittest
from display import build,D,load
class Display(unittest.TestCase):
    def test_rows(self):
        rows=load(D/'results/bounds.csv')
        self.assertEqual(build(rows),(D/'index.html').read_text())
        self.assertEqual(len(rows),270)
        for alt in [rows[1:],rows+[rows[0]],[dict(rows[0],at_three='1')]+rows[1:],
                    [dict(rows[0],independent='NaN')]+rows[1:],
                    [dict(rows[0],vs_direct_mean_min='10')]+rows[1:]]:
            with self.assertRaises(ValueError):build(alt)
