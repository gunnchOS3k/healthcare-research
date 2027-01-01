"""Test on archived aggregate cells, never microdata."""
import tempfile
import unittest
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

import compare
import verify


class Verification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells=verify.check_cells()
        cls.scores=verify.read('results/scores.csv')

    def test_alternate_intervals_and_prior_controls(self):
        self.assertEqual(len(self.cells),453)
        self.assertEqual([tuple(int(r[k]) for k in ('N','D','H','X','U'))
                         for r in verify.read('results/totals.csv')],
                         [(307402,16438,29304,13269,32473),(400432,16465,32917,12967,36415)])
        self.assertEqual([int(r['passed']) for r in verify.read('results/eligibility.csv')],[65,10,0,8])
        for r in self.cells:
            self.assertEqual(int(r['X'])+int(r['U']),int(r['D'])+int(r['H']))
            self.assertTrue(int(r['X_min'])<=int(r['U_min']) and int(r['X_max'])<=int(r['U_max']))

    def test_tiny_integer_check(self):
        # Exhaustive aggregate component bands for the existing 40-base tract.
        r=next(x for x in self.cells if x['N']=='40')
        self.assertEqual(r['GEO_ID'],'1400000US18091042602')
        out=set()
        for d,w,z,q in product(range(11,24),range(4),range(4),range(4)):
            c=40-d-w-z
            if w>q or not 16<=c<=30 or not 16<=40-d<=30:
                continue
            for g in range(16,31):
                v=40-g-q
                # [0,3] + [11,23] covers [11,26].
                if 11<=v<=26 and g>=c and v>=z:
                    out.add((d+c-g,40-c))
        self.assertIn((17,17),out)
        for i,name in enumerate(('X','U')):
            self.assertEqual(min(p[i] for p in out),int(r[name+'_min']))
            self.assertEqual(max(p[i] for p in out),int(r[name+'_max']))

    def test_subset_oracle(self):
        # Three six-area slices, all choices, rivals and endpoint corners.
        for panel in (self.cells[:6],self.cells[-6:],self.cells[::77][:6]):
            for mode in ('point','fixed'):
                def cols(k):
                    a,b=(k,k) if mode=='point' else (k+'_min',k+'_max')
                    return [(F(min(100,int(p['N']))*int(p[a]),int(p['N'])),
                             F(min(100,int(p['N']))*int(p[b]),int(p['N']))) for p in panel]
                bx,bu=cols('X'),cols('U')
                for k in (1,3,5,6):
                    subsets=list(combinations(range(6),k))
                    scores=[]
                    for band in (bx,bu):
                        regrets={s:0 for s in subsets}
                        for values in set(product(*band)):
                            gain={s:sum(values[i] for i in s) for s in subsets}
                            best=max(gain.values())
                            for s,g in gain.items():
                                regrets[s]=max(regrets[s],best-g)
                        scores.append(regrets)
                    x,u=scores
                    expected=min((max(x[s],u[s]),x[s]+u[s],s) for s in subsets)
                    answer,_,_=compare.choose(bx,bu,k)
                    self.assertEqual([min((v,s) for s,v in loss.items())[1] for loss in scores],
                                     list(answer[:2]))
                    self.assertEqual(answer[-1],expected[2])

    def test_independent_full_search(self):
        for region,mode,display in (('NW','point','11.086875'),('NW','fixed','49.082714'),
                                     ('Marion','point','14.026073'),('Marion','fixed','56.339756')):
            count,best=verify.prove(region,mode,self.cells)
            self.assertGreater(count,0)
            self.assertEqual(format(float(best),'.6f'),display)

    def test_bounds_and_ties(self):
        # Pure arithmetic checks of the verifier, with no household interpretation.
        v=(4,4,1,1)
        y=(1,1,4,4)
        self.assertTrue(verify.improves(4,v,4,y,2))
        self.assertFalse(verify.improves(5,v,5,y,2))
        tied=[(1,1)]*5
        self.assertEqual(compare.choose(tied,tied,2)[0],((0,1),(0,1),(0,1)))
        with self.assertRaises(ValueError):
            compare.choose(tied,tied,6)

    def test_rebuild(self):
        with tempfile.TemporaryDirectory(dir=verify.HERE) as td:
            fresh=Path(td)/'results'
            compare.generate(fresh)
            self.assertEqual({p.name:p.read_bytes() for p in (verify.HERE/'results').glob('*')},
                             {p.name:p.read_bytes() for p in fresh.glob('*')})


if __name__=='__main__':
    unittest.main()
