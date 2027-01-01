import tempfile
from pathlib import Path
import unittest
import csv
import xml.etree.ElementTree as ET
import run as m


class Transport(unittest.TestCase):
    def test_alignment(self):
        self.assertEqual(m.lost(3,1,11),{11,0,1})
        with self.assertRaises(ValueError):
            m.lost(7,2,0)
        with (m.ROOT/'results/curves.csv').open() as f:
            for row in csv.DictReader(f):
                k=int(row['lost'])
                if row['minimum']=='4':
                    # Count unaffected reports by choosing all losses outside each.
                    self.assertAlmostEqual(float(row['all_subsets_mean']),3*m.math.comb(8,k)/m.math.comb(12,k))

    def test_workload(self):
        self.assertEqual(m.recover(60,10,20,5),(7,[60,55,45,35,25,15,5]))
        self.assertEqual(m.recover(60,10,10,0)[0],-1)
        self.assertEqual(m.recover(60,10,15,5)[0],13)
        with self.assertRaises(ValueError):
            m.recover(5,6,1,2)

    def test_conflict(self):
        a=('A','09','1','R')
        b=a[:3]+('C',)
        self.assertEqual(m.verify([a,a,b],-1),[0,1,1,0,15,0])
        for i in range(4):
            self.assertEqual(m.verify([b,a,a],i)[:4],[0,1,1,0])

    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            m.run(out)
            ET.parse(out/'curves.svg')
            for file in (m.ROOT/'results').iterdir():
                self.assertEqual(file.read_bytes(),(out/file.name).read_bytes())
            for code,n in zip(['01','02','03'],[504,36,40]):
                with (out/('HC-'+code+'.csv')).open() as f:
                    rows=list(csv.DictReader(f))
                self.assertEqual(len(rows),n)
                self.assertEqual(len({r['setting'] for r in rows}),n)
