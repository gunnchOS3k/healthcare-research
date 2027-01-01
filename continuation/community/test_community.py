import csv
import math
from fractions import Fraction
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import run as lab


class Checks(TestCase):
    def test_money_free_sdr(self):
        self.assertAlmostEqual(lab.sdr(.1,[.1]*79+[.2]),1.645*.1/math.sqrt(20))
        with self.assertRaises(ValueError):
            lab.sdr(.1,[.2]*79)

    def test_denominator_crosscheck(self):
        t=lab.blocks()
        self.assertEqual([sum(r[1][i] for r in t.values()) for i in range(3)],[16438,29304,18435])
        self.assertEqual(sum(r[0] for r in t.values()),307402)
        geo=next(iter(t))
        reps=lab.read('replicates','GEO_ID','table','line')
        reps[geo,'B28001','1']['Var_Rep77']='-200'
        with patch.object(lab,'read',return_value=reps),self.assertRaisesRegex(ValueError,'misalignment'):
            lab.region(t)

    def test_direct_rank(self):
        t=lab.blocks()
        # Rational arithmetic, unscaled summed rates, no call to the production ranking.
        vals={k:v for k,v in t.items() if v[0]}
        rates=sorted(vals,key=lambda k:(-Fraction(sum(vals[k][1]),vals[k][0]),k))
        counts=sorted(vals,key=lambda k:(-sum(vals[k][1]),k))
        self.assertEqual(len(set(rates[:10])&set(counts[:10])),3)
        with (lab.BASE/'results/CP-01.csv').open() as f:
            got=list(csv.DictReader(f))
        for i,a in enumerate((rates,counts)):
            self.assertEqual(got[i]['detail'].split(),a[:10])
        self.assertEqual(lab.rank({'b':2,'a':2},1),(['a'],1))
        with self.assertRaises(ValueError):
            lab.rank({},0)

    def test_gap_stress(self):
        x=(100,(8,20,10),10,(2,5,4))
        r,n=lab.stress(x,-1)
        self.assertEqual(n,[6,5,6])
        self.assertAlmostEqual(r[1],5/90)
        self.assertEqual(lab.stress((1,(1,1,0),2,(3,3,3)),1)[0],[1]*3)

    def test_audit(self):
        with (lab.BASE/'results/PH-03.csv').open() as f:
            v=list(csv.DictReader(f))
        self.assertEqual([v[i]['missing_group'] for i in [0,6]],['2','0'])
        self.assertEqual(v[2]['missing_hours'],'4')

    def test_serial_clock(self):
        u=lab.read('routing','unit')
        q=lab.read('referrals','case')
        self.assertEqual(lab.route(q['Q2'],u,90,120)[:3],(0,2,155))
        self.assertEqual(lab.route(q['Q2'],u,30,115)[:3],(1,1,115))
        self.assertEqual(lab.route(q['Q3'],u,30,480)[:3],(0,1,''))
        with TemporaryDirectory() as scratch:
            u['A']['delay']='-3'
            with patch.object(lab,'read',side_effect=[u,q]), self.assertRaisesRegex(ValueError,'timing'):
                lab.referral(lab.Path(scratch))

    def test_replay(self):
        with TemporaryDirectory() as scratch:
            path=lab.Path(scratch)
            lab.run(path)
            ref=lab.BASE/'results'
            self.assertEqual({p.name:p.read_bytes() for p in path.iterdir()},
                             {p.name:p.read_bytes() for p in ref.iterdir() if p.suffix in ('.csv','.svg')})
