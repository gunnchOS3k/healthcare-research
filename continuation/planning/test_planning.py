import run as m
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase


class Checks(TestCase):
    def test_allocation(self):
        p=list(m.choices(m.read('HF-05','districts')))
        self.assertEqual(len(p),9*7*6)
        self.assertEqual(m.select(p,800,1,0),(4,1,1,6,1,750,9))
        self.assertIsNone(m.select(p,899,2,0))
        self.assertIsNone(m.select(p,2200,2,6))
        self.assertEqual(m.select(p,900,2,5)[3],6)
        invalid=m.read('HF-05','districts')
        invalid[0]['visit_usd']='-1'
        with self.assertRaises(ValueError):
            list(m.choices(invalid))

    def test_phase(self):
        p=m.read('HS-01','phases')
        self.assertEqual(m.path(p,60,30,'Legacy')[0],[2,4,5])
        s,a=m.path(p,60,30,'Run')
        self.assertEqual(s,[2,4])
        self.assertEqual(a[-1][7],5*60-2*30-130-3*5-8)
        self.assertEqual(m.path(p,85,30,'Buffer')[0],[1,3,5])
        with self.assertRaises(ValueError):
            m.path(p,40,80,'Run')

    def test_union(self):
        cal=m.read('HS-04','calendar')
        s=m.slots(cal+cal,['East','West','Bridge'],21)
        self.assertEqual(len(s['Bridge']&s['East']),2)
        self.assertEqual(len((s['Bridge']|s['East'])-s['Current']),13-2-3)
        with self.assertRaises(ValueError):
            m.slots([dict(cal[0],end='15')],[],21)

    def test_rebuild(self):
        with TemporaryDirectory() as tmp:
            fresh=Path(tmp)
            m.run(fresh)
            def files(root):
                return {p.name:p.read_bytes() for p in root.glob('*.csv')}
            self.assertEqual(files(fresh),files(m.ROOT/'results'))
            for k,size in [('HF-05',48),('HS-01',27),('HS-04',16)]:
                with (fresh/(k+'.csv')).open() as f:
                    self.assertEqual(len({r['setting'] for r in m.csv.DictReader(f)}),size)
