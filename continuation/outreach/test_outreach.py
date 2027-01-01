from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from itertools import product
import run as m


class Checks(TestCase):
    def test_quota(self):
        data=m.load('PH-04','areas')
        self.assertEqual(m.split(data,40,50,0)[0],[14,12,14])
        self.assertEqual(m.split(data,40,25,0)[0],[18,12,10])
        for h,w,p in product((12,24,40),range(0,101,25),(0,50,100)):
            assigned,_=m.split(data,h,w,p)
            self.assertEqual(sum(assigned),h)
            self.assertTrue(all(x%2==0 for x in assigned))
        with self.assertRaises(ValueError):
            m.split(data,11,50,0)

    def test_slots(self):
        data=m.load('CP-03','referrals')
        rows=list(m.track(data,2,2,3))
        self.assertEqual(rows[0],['R1',1,'Original',3,5,0,1])
        self.assertEqual(rows[1],['R2',1,'Backup',3,5,0,1])
        self.assertEqual(rows[5][2],'School')
        with self.assertRaises(ValueError):
            list(m.track([['X','no','1','2']],2,1,3))

    def test_duration(self):
        self.assertEqual(m.duration(375,100,1),2+15+3+2+30)
        self.assertEqual(m.duration(100,100,0),10)
        self.assertEqual(m.duration(375,0,1),-1)
        with self.assertRaises(ValueError):
            m.duration(-1,1,0)

    def test_compare(self):
        with TemporaryDirectory() as t:
            p=Path(t)
            m.run(p)
            for path in (m.ROOT/'results').glob('*.csv'):
                self.assertEqual(path.read_bytes(),(p/path.name).read_bytes())
