"""Independent Cartesian finite differences, trigonometric checks and closed cases."""
from collections import Counter
import csv
from fractions import Fraction
from itertools import product
from math import exp, pi, sin, cos, radians, hypot, isclose
from pathlib import Path
import tempfile
import unittest

import replay

HERE = Path(__file__).resolve().parent


def results(name):
    with (HERE/'results'/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def speed(name, t):
    if name=='pulse':
        return .35+7*exp(-((t-2)/.16)**2)
    if name=='cycle':
        return 3*sin(2*pi*t)
    return 2*sin(pi*t)+sin(5*pi*t)


def coordinate_acceleration(name, offset, ticks, i):
    # Integrate the raw angular velocity over a local increment by Simpson's rule.
    # No differentiated slide or radial/tangential acceleration formulas are used.
    t = i*.02
    def location(dt):
        w = (speed(name,t)+4*speed(name,t+dt/2)+speed(name,t+dt))/6
        t1 = t+dt
        u = min(1,max(0,.5+(t1-2)/(.02*ticks))) if ticks else 1
        # Fifth-degree Bernstein curve, controls 0,0,0,1,1,1.
        radius = .05+offset*.001*(10*u**3*(1-u)**2 + 5*u**4*(1-u) + u**5)
        axial = -.15*sin(3*pi*t1)/(3*pi)**2
        return radius*cos(w*dt),radius*sin(w*dt),axial
    h = 3e-5
    if ticks and abs(i-100)==ticks//2:
        # Stay on the constant-radius side of a third-derivative discontinuity.
        h *= 1 if i>100 else -1
        coeff, steps = (2,-5,4,-1), (0,1,2,3)
    else:
        coeff, steps = (1,-2,1), (-1,0,1)
    radial,tangent,axial = (sum(a*b for a,b in zip(coeff,coords))/h**2
                             for coords in zip(*(location(j*h) for j in steps)))
    return (.8*axial+.6*tangent,.6*axial-.8*tangent,radial)


class Study(unittest.TestCase):
    def test_cartesian_reconstruction(self):
        raw, _ = replay.load_reference()
        motions = ('cycle','pulse','mixed')
        cases = [(-5,0),(0,0),(5,0)] + list(product((-5,5),(10,20,40)))
        largest = 0
        count = 0
        for motion,(offset,ticks) in product(motions,cases):
            samples, _ = replay.profile(raw,motion,offset,ticks)
            for i,(_,model,_) in enumerate(samples):
                expected = coordinate_acceleration(motion,offset,ticks,i)
                largest = max(largest, hypot(*(x-y for x,y in zip(model,expected))))
                count += 1
        self.assertEqual(count,5400)
        self.assertLess(largest,1.6e-6)

    def test_printed_bench_and_envelopes(self):
        # Direct difference of angular position and quarter-period rate.
        for row in results('bench'):
            f = int(row['frequency_hz'])
            top = radians(34 if f==5 else 13)/(1 if row['angle_as']=='peak' else 2)
            def theta(t):
                return top*cos(2*pi*f*t)
            h = 1e-5
            tan = .17*(2*theta(0)-theta(h)-theta(-h))/h**2
            w = (theta(.25/f+h)-theta(.25/f-h))/(2*h)
            radial = .17*w*w/(2 if row['radial_as']=='harmonic' else 1)
            self.assertAlmostEqual(tan, float(row['tangential_m_s2']), delta=2e-5)
            self.assertAlmostEqual(radial,float(row['radial_m_s2']), delta=2e-5)
            self.assertEqual(row['common_angle_exists'],str(int(
                row['angle_as']=='span' and row['radial_as']=='maximum')))
            if row['common_angle_exists']=='1':
                self.assertEqual(row['both_at_print'],str(int(f==8)))
                angle = 33.75 if f==5 else 13
                self.assertLess(float(row['printed_angle_lower_deg']),angle)
                self.assertGreater(float(row['printed_angle_upper_deg']),angle)
                self.assertLess(abs(.17*(2*pi*f)**2*radians(angle/2)-49),.5)
                self.assertLess(abs(.17*(2*pi*f*radians(angle/2))**2-(15 if f==5 else 6)),.5)
        low,mid,high = results('gain')
        self.assertAlmostEqual(float(low['scale_difference_pct']),-150/423,places=8)
        self.assertAlmostEqual(float(high['equivalent_fixed_offset_mm']),180/423,places=8)
        self.assertEqual(float(mid['equivalent_fixed_offset_mm']),0)

    def test_reference_integrals_and_historical(self):
        counts = Counter()
        for row in results('controls'):
            counts[row['table']] += int(row['rows'])
        self.assertEqual(counts, {'features':984,'comparisons':3936,'stability':288})
        trace = results('reference')
        self.assertEqual(len(trace),600)
        for a,b in zip(trace,trace[1:]):
            if a['motion']!=b['motion']:
                continue
            s = float(a['t_s'])
            values = [speed(a['motion'],s+k*.0025) for k in range(9)]
            integral = sum(v*w for v,w in zip(values,[1,4,2,4,2,4,2,4,1]))*.0025/3
            self.assertAlmostEqual(float(b['angle_rad'])-float(a['angle_rad']),integral,delta=3e-9)

    def test_matched_counts_and_threshold(self):
        rows = results('decisions')
        self.assertEqual(len(rows),len({tuple(r[k] for k in
            ('motion','offset_mm','slide_ms','method')) for r in rows}))
        self.assertEqual(len(rows),189)
        expected = {'unchanged':(0,6),'position':(4,8),'oracle':(18,0),'sampled':(18,0),
                    'late':(12,2),'rounded':(4,10),'wide':(18,0)}
        for m,(passes,hidden) in expected.items():
            subset = [r for r in rows if r['slide_ms']!='0' and r['method']==m]
            self.assertEqual(len(subset),18)
            traces = [float(r['normalized_rms_error_pct'])<=5 for r in subset]
            peaks = [abs(float(r['est_peak_m_s2'])/float(r['ref_peak_m_s2'])-1)<=.05 for r in subset]
            good = sum(t and p for t,p in zip(traces,peaks))
            self.assertEqual((good,sum(peaks)-good),(passes,hidden))
        self.assertEqual(replay.screen(5,5),1)
        self.assertEqual(replay.screen(5,5.0001),0)
        self.assertEqual(replay.screen(5.0001,5),0)
        self.assertEqual(replay.round_position(Fraction(-1,20)),-.0001)

    def test_worked_point_and_fixed_cases(self):
        row = results('pulse')[100]
        self.assertEqual(row['sample'],'100')
        self.assertAlmostEqual(float(row['ref_norm_m_s2']),.05*7.35**2)
        self.assertAlmostEqual(float(row['position_error_m_s2']),2*.046875*7.35)
        self.assertAlmostEqual(float(row['radial_position_m_s2']),-.0025*7.35**2)
        self.assertAlmostEqual(float(row['measured_model_norm_m_s2']),
                               hypot(.0525*7.35**2,2*.046875*7.35))
        for row in results('decisions'):
            if row['method']=='oracle' or (row['slide_ms']=='0' and row['method']=='position'):
                self.assertEqual(float(row['max_vector_error_m_s2']),0)
        with self.assertRaises(ValueError):
            replay.features([(0,0,1),(1,2,3),(0,0,1)],{1})
        with self.assertRaises(ValueError):
            replay.displacement(5,13,100)

    def test_chart_points(self):
        from xml.etree import ElementTree
        svg = ElementTree.parse(HERE/'results/pulse.svg')
        rows = results('pulse')[88:113]
        paths = svg.findall('.//{http://www.w3.org/2000/svg}polyline')
        self.assertEqual(len(paths),5)
        for p in paths:
            field = p.get('id')
            base,height,maximum = (335,174,4) if 'norm' in field else (555,138,.6)
            pts = p.get('points').split()
            self.assertEqual(len(pts),25)
            for i,point in enumerate(pts):
                x,y = map(float,point.split(','))
                self.assertEqual(x,96+33*i)
                self.assertTrue(base-height<=y<=base)
                self.assertAlmostEqual((base-y)*maximum/height,float(rows[i][field]),delta=2e-6)
        self.assertEqual([max(rows,key=lambda r:float(r[k]))['sample'] for k in
            ('ref_norm_m_s2','measured_model_norm_m_s2')],['100','102'])

    def test_rebuild(self):
        with tempfile.TemporaryDirectory(dir=HERE) as root:
            target = Path(root)/'rerun'
            replay.run(target)
            self.assertEqual({p.name:p.read_bytes() for p in target.iterdir()},
                             {p.name:p.read_bytes() for p in (HERE/'results').iterdir()})


if __name__=='__main__':
    unittest.main()
