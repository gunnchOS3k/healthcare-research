from run import *
import tempfile, unittest
class Check(unittest.TestCase):
    def test_small_cross_table(self):
        for n in range(1,7):
            for e in range(n+1):
                for r in range(n+1):
                    for y in range(r+1):
                        observed={}
                        for m in itertools.product([0,1],repeat=n-r):
                            a=[1]*y+[0]*(r-y)+list(m)
                            for exits in itertools.combinations(range(n),e):
                                observed.setdefault(sum(a),set()).add(sum(a[i] for i in exits))
                        for k,(lo,hi) in counts(n,e,r,y).items():
                            self.assertEqual(observed[k],set(range(lo,hi+1)))
    def test_boundaries(self):
        with self.assertRaises(ValueError):counts(10,2,4,5)
        with self.assertRaises(ValueError):gap(8,1,8,1)
        self.assertEqual(gap(1000,65,496,0),-F(6500,504))
        self.assertEqual(gap(1000,65,271,65),F(6500,271))
    def test_combination(self):
        a=counts(4,2,3,2);b=counts(5,1,3,1)
        combos=[(k+j,m+n) for k,u in a.items() for j,v in b.items() for m in range(u[0],u[1]+1) for n in range(v[0],v[1]+1)]
        for k,(low,high) in merge(a,b).items():
            self.assertEqual(set(z for i,z in combos if i==k),set(range(low,high+1)))
    def test_single_opening(self):
        self.assertEqual(cumulative({'a':(1,'other',200)},'',2,40,40,4),[0,700,1200,3000,3000])
    def test_late_and_pair(self):
        p=posts()
        cost=lambda selected:cumulative(p,selected,6,40,40,57)
        self.assertEqual(cost('')[52]-cost('EH')[52],12200)
        self.assertEqual(cost('')[57]-cost('EH')[57],16000)
        self.assertEqual(cost('')[52]-cost('A')[52]-cost('B')[52]+cost('AB')[52],1400)
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as t:
            run(Path(t))
            for p in (D/'results').glob('*.csv'):
                self.assertEqual((Path(t)/p.name).read_bytes(),p.read_bytes())
