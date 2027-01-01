"""Independent polar series, Jacobi checks, motion identities and frozen archives."""
from collections import Counter
from decimal import Decimal
from itertools import product
from math import atan2,cos,sin,pi,sqrt,hypot
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from factors import polar,singular_limits,transfer,inverse,apply
from run import BASE,ROOT,read,run,load,state


def result(name):
    return read(ROOT/'results'/(name+'.csv'))


def mm(a,b):
    return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def gram(m):
    return mm(list(zip(*m)),m)


def gram_polar(c):
    # For these near-identity matrices the binomial series in C^T C - I
    # converges rapidly for both the square root and inverse square root.
    g = gram(c)
    z = [[g[i][j]-int(i==j) for j in range(3)] for i in range(3)]
    if max(sum(map(abs,r)) for r in z)>=.01:
        raise ValueError('outside tested series region')
    def power(p):
        a = [[float(i==j) for j in range(3)] for i in range(3)]
        last = a
        for n in range(1,13):
            term = mm(z,last)
            last = [[v*(p-n+1)/n for v in row] for row in term]
            a = [[a[i][j]+last[i][j] for j in range(3)] for i in range(3)]
        return a
    return mm(c,power(-.5)),power(.5)


def independent_singular(m):
    g = gram(m)
    for _ in range(40):
        i,j = max(((0,1),(0,2),(1,2)),key=lambda pair:abs(g[pair[0]][pair[1]]))
        if abs(g[i][j])<1e-24:
            break
        angle = atan2(2*g[i][j],g[i][i]-g[j][j])/2
        t = [[float(u==v) for v in range(3)] for u in range(3)]
        t[i][i] = t[j][j] = cos(angle)
        t[j][i] = sin(angle)
        t[i][j] = -sin(angle)
        g = mm(mm(list(zip(*t)),g),t)
    values = sorted(sqrt(max(0,g[i][i])) for i in range(3))
    return values[0],values[2]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.motions,cls.matrices = load()
        cls.grid = {tuple(list(r.values())[:5]):r for r in result('C01')}

    def test_independent_gram_polar_and_inverse(self):
        for c in self.matrices.values():
            for a,b in zip(polar(c),gram_polar(c)):
                for i,j in product(range(3),repeat=2):
                    self.assertAlmostEqual(a[i][j],b[i][j],places=13)
            for x in ((1.,0.,0.),(-40.,220.,105.),(.05,.03,.01)):
                y = [sum(a*b for a,b in zip(row,x)) for row in c]
                for u,v in zip(x,apply(inverse(c),y)):
                    self.assertAlmostEqual(u,v,places=11)

    def test_full_decomposition_and_alternates(self):
        rows = result('benchmark')
        self.assertEqual(len(rows),72)
        totals = Counter()
        for row in rows:
            c = self.matrices[int(row['system']),int(row['calibration'])]
            method = row['method']
            q,s = gram_polar(c)
            if method=='linear':
                q,s = c,c
            mu = [(s[j][i]+s[i][j])*500 for i in range(3) for j in range(i)]
            eta = [(q[i][j]-q[j][i])*500 for i in range(3) for j in range(i)]
            if method=='log':
                from math import asin
                z = sqrt(sum(x*x for x in eta))/1000
                eta = [asin(z)*x/z for x in eta]
            vector = mu if row['quantity'].startswith('mu') else eta
            calculated = max(map(abs,vector)) if row['quantity'].endswith('max') else sqrt(sum(t*t for t in vector))
            self.assertAlmostEqual(calculated,float(row['computed_mrad']),delta=6e-11)
            totals[method]+=int(abs(calculated-float(row['printed_mrad']))<=1e-5)
        self.assertEqual(dict(totals),{'polar':0,'log':0,'linear':22})

    def test_decimal_witness_for_largest_linear_residual(self):
        value = (Decimal('0.012748961')+Decimal('0.011171775'))*500
        self.assertEqual(value,Decimal('11.960368'))
        self.assertEqual(Decimal('11.960400')-value,Decimal('0.000032'))
        found = [r for r in result('benchmark') if r['method']=='linear' and r['within_tolerance']=='0']
        self.assertEqual({(r['system'],r['calibration'],r['quantity']) for r in found},
                         {('3','2','eta_max'),('3','2','eta_l2')})

    def test_singular_limits_and_rotation_invariance(self):
        for n in (1,2,3):
            old,new = self.matrices[n,1],self.matrices[n,2]
            raw = inverse(new)
            computed = {}
            for rule,k,lo,hi,stretch,error in transfer(old,new):
                h = mm(k,raw)
                a,b = independent_singular(h)
                self.assertAlmostEqual(a,lo,places=12)
                self.assertAlmostEqual(b,hi,places=12)
                delta = [[h[i][j]-int(i==j) for j in range(3)] for i in range(3)]
                self.assertAlmostEqual(independent_singular(delta)[1],error,places=12)
                self.assertAlmostEqual(stretch,max(abs(a-1),abs(b-1)),places=12)
                computed[rule] = stretch
            self.assertAlmostEqual(computed['raw'],computed['rotation'],places=13)
        self.assertEqual(singular_limits(((2,0,0),(0,2,0),(0,0,2))),(2.,2.))

    def test_earlier_reference_replay(self):
        rows = result('controls')
        self.assertEqual(len(rows),492)
        native = [r for r in rows if r['max_native_diff']!='']
        self.assertEqual(len(native),123)
        self.assertTrue(all(float(r['max_original_diff'])<=5.1e-8 for r in rows))
        self.assertTrue(all(float(r['max_native_diff'])<=1e-7 for r in native))
        source = read(ROOT.parent/'signal_gaps/results/WR_summary.csv')
        r = next(r for r in source if list(r.values())[:3]==['pulse','burst','visible'])
        self.assertEqual(int(r['wrong_definite']),14)

    def test_every_peak_and_no_hidden_rows(self):
        self.assertEqual(len(self.grid),720)
        for (motion,s,mode,rule,gap),r in self.grid.items():
            keep = [i for i in range(200) if {'intact':True,'front':i>=40,
                    'center':i<80 or i>=120,'spread':i%5!=0}[gap]]
            self.assertEqual(len(keep),int(r['kept']))
            self.assertAlmostEqual(float(r['peak_error']),
                  sum(float(r[k]) for k in ('loss_term','mount_term','calibration_term')),places=8)
            self.assertEqual(r['wrong_side'],str(int((float(r['true_peak'])>200)!=(float(r['estimated_peak'])>200))))
            if rule=='rotation':
                raw = self.grid[motion,s,mode,'raw',gap]
                self.assertAlmostEqual(float(r['estimated_peak']),float(raw['estimated_peak']),places=8)
            if rule in ('current','tracked'):
                # z rotation preserves squared transverse speed. Derive the comparison
                # without forming any rotation matrix, corrected vector or pilot series.
                expected,relative = [],[]
                for i in keep:
                    x,y,z = self.motions[motion][i]
                    h = {'slow':40,'fast':10}.get(mode,0)
                    u = 0.
                    if rule=='current' and abs(i-100)<h:
                        u = 1125*pi/h*cos((i-100)*pi/(2*h))
                    relative.append(u)
                    expected.append(sqrt(x*x+y*y+(z+u)**2))
                self.assertAlmostEqual(max(expected),float(r['estimated_peak']),places=8)
                self.assertAlmostEqual(sqrt(sum(x*x for x in relative)/len(relative)),float(r['vector_rmse']),places=8)

    def test_angular_rate_as_angle_derivative(self):
        for mode,duration in [('slow',1.6),('fast',.4)]:
            def theta(t):
                u,_ = state(mode,t)
                return atan2(u[0][1],u[0][0])*180/pi
            for t in (2-duration/3,2.,2+duration/3):
                approx = (theta(t+.000001)-theta(t-.000001))/.000002
                self.assertAlmostEqual(approx,state(mode,t)[1],delta=1e-6)
            self.assertAlmostEqual(theta(3.9)-theta(0.),90,places=12)

    def test_indistinguishable_worlds(self):
        rows = result('twins')
        self.assertEqual(len(rows),24)
        for r in rows:
            self.assertEqual(float(r['still_body_peak']),0.)
            self.assertAlmostEqual(float(r['turning_body_peak']),45*pi/({'slow':1.6,'fast':.4}[r['mount']]),places=8)
            self.assertLessEqual(float(r['max_full_difference']),1e-9)
            self.assertEqual(r['retained_turning_body_peak'],r['retained_still_mount_peak'])
            if r['mount']=='fast' and r['gap']=='center':
                self.assertEqual(float(r['retained_turning_body_peak']),0.)

    def test_kit_and_bytes(self):
        with ZipFile(ROOT/'results/inputs.zip') as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),{'coefficients.csv','credit.txt','traces.csv','masks.csv','rotations.csv'})
            for name in z.namelist():
                where = ROOT/'inputs' if name in ('credit.txt','coefficients.csv') else BASE
                self.assertEqual(z.read(name),(where/name).read_bytes())
        with TemporaryDirectory(dir=ROOT) as t:
            folder = Path(t)/'new'
            run(folder)
            expected = ROOT/'results'
            self.assertEqual(sorted(p.name for p in folder.iterdir()),sorted(p.name for p in expected.iterdir()))
            for p in folder.iterdir():
                self.assertEqual(p.read_bytes(),(expected/p.name).read_bytes(),p.name)


if __name__=='__main__':
    unittest.main()
