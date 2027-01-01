import unittest,tempfile
from run import D,compare,write,Path
class Test(unittest.TestCase):
    def test_combinatorics(self):
        for cap in (0,100,400,800):
            n=cap+1
            difference=(100+cap)/1000-.1
            tri=n*(n-1)//2
            self.assertEqual(compare(cap),[cap,-round(difference*100),round(difference*100),tri,n,tri])
        with self.assertRaises(ValueError):compare(801)
    def test_output(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a';write(p)
            self.assertEqual(p.read_bytes(),(D/'identification.csv').read_bytes())
