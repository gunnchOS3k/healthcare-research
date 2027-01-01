import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import run as m


class GateTests(TestCase):
    def test_rank(self):
        d=m.read('HS-03','teams')
        z=m.organization(d,85,80,25,False)
        self.assertEqual(z['B'][2],91.25)
        self.assertEqual(m.choose(z,{'A':0,'B':0,'C':1}),(2,3,1))
        self.assertEqual(m.choose(z,dict.fromkeys('ABC',0)),(2,0,0))
        d['C']['eligible']=0
        with self.assertRaises(ValueError):
            m.organization(d,85,80,50,True)

    def test_shifts(self):
        r=m.read('HW-04','roster')
        ok,gaps,who=m.staff(r,1,1,'A night',True)
        self.assertEqual(who,[('night','A')])
        self.assertEqual(ok['C'],0)
        self.assertEqual(sum(gaps.values()),1)
        self.assertEqual(m.staff(r,1,2,'None',False)[2],[])
        with self.assertRaises(ValueError):
            m.staff(r,1,0,'C night',False)

    def test_net(self):
        d=m.read('DH-04','network')
        self.assertEqual(m.digital(d,2,95,0,'None'),({'A':0,'B':0,'C':1},1,1,70))
        self.assertEqual(m.digital(d,2,95,3,'Both')[3],70)
        d['A']['total']=15
        with self.assertRaises(ValueError):
            m.digital(d,1,90,0,'None')

    def test_joint(self):
        with TemporaryDirectory() as t:
            dest=Path(t)
            m.run(dest)
            for f in (m.ROOT/'results').glob('*.csv'):
                self.assertEqual(f.read_bytes(),(dest/f.name).read_bytes())
            with (dest/'combined.csv').open() as f:
                data=list(csv.DictReader(f))
            self.assertEqual(len({r['setting'] for r in data}),32)
            for i,r in enumerate(data):
                key=r['setting']
                ready=[int('weeks 2' in key and ('Restore' in key or 'Both' in key)),
                       int(('weeks 2' in key or 'upper 1' in key) and ('Support' in key or 'Both' in key)),
                       int('Relief 1' in key)]
                self.assertEqual(int(r['teams_ready']),sum(ready))
                self.assertEqual([int(r[k+'_ready']) for k in 'ABC'],ready)
