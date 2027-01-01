from collections import defaultdict,Counter
from fractions import Fraction
from pathlib import Path
import math,unittest,tempfile,csv
import assess as a

def estimates(row,prefix):
    return [int(row[prefix+str(j)]) for j in range(1,81)]

class Precision(unittest.TestCase):
    def test_cross_product(self):
        # Reconstruct each tract and reference using indexed CSV cells and
        # exact ratios. Calculate Var(local) + Var(reference) - 2 Cov.
        series=defaultdict(dict)
        for r in a.rows(a.C/'replicates.csv'):
            series[r['GEO_ID']][r['table'],r['line']]=estimates(r,'Var_Rep')
        for r in a.rows(a.C/'tracts.csv'):
            d=series[r['GEO_ID']]
            for (table,i),lst in d.items():lst.insert(0,int(r[table+'_E'+i.zfill(3)]))
        totals={key:list(map(sum,zip(*(d[key] for d in series.values())))) for key in next(iter(series.values()))}
        def ratio(x,n):
            return [Fraction(k,b)*100 if b else Fraction() for k,b in zip(x,n)]
        for r in a.rows(a.D/'results/contrasts.csv'):
            table,i=('B28001','11') if r['indicator']=='device' else ('B28002','4')
            current=series[r['tract']]
            ns=current[table,'1'];xs=current[table,i]
            sub=int(r['benchmark']=='rest')
            M=[u-sub*v for u,v in zip(totals[table,'1'],ns)]
            Y=[u-sub*v for u,v in zip(totals[table,i],xs)]
            u,v=ratio(xs,ns),ratio(Y,M)
            sign=-1 if i=='4' else 1
            self.assertAlmostEqual(float(r['diff']),float(sign*(u[0]-v[0])),places=10)
            if r['status']=='boundary':
                self.assertEqual(r['contrast_se'],'')
                continue
            one=[float(z-u[0]) for z in u[1:]];two=[float(z-v[0]) for z in v[1:]]
            s1=sum(x*x for x in one);s2=sum(x*x for x in two);both=sum(x*y for x,y in zip(one,two))
            self.assertAlmostEqual(math.sqrt((s1+s2-2*both)/20),float(r['contrast_se']),places=10)
            self.assertAlmostEqual(math.sqrt((s1+s2)/20),float(r['independent_se']),places=10)
            if sub==0:
                b=next(k for k in a.rows(a.C/'results/benchmarks.csv') if k['gap']==r['indicator'])
                self.assertAlmostEqual(math.sqrt(s2/20)*1.645,float(b['moe90_pp']),places=11)
    def test_screen(self):
        rows=a.rows(a.D/'results/summary.csv')
        self.assertEqual(len(rows),12)
        cases={(r['benchmark'],r['screen']):set(r['ids'].split()) for r in rows}
        self.assertEqual(len(cases['inclusive','point']),65)
        first=cases['inclusive','local']
        self.assertEqual(len(first),10)
        orig=set(a.rows(a.C/'results/PH-02.csv')[0]['detail'].split())
        self.assertEqual({x[-6:] for x in first-orig},{'030300','042404','040900'})
        self.assertEqual({x[-6:] for x in orig-first},{'042602','010600','011800'})
        for b in ('inclusive','rest'):
            for k in ('fixed','zero_covariance','local'):self.assertEqual(cases[b,k],first)
            self.assertFalse(cases[b,'strict'])
            self.assertEqual(len(cases[b,'large']),8)
        for r in rows:
            self.assertEqual(sum(int(r[k]) for k in ('pass_both','other','omit','unresolved')),201)
    def test_raw_anomalies(self):
        r=[v for v in a.rows(a.D/'results/contrasts.csv') if v['benchmark']=='inclusive']
        self.assertEqual(len(r),402)
        self.assertEqual(sum(int(x['zero_local']) for x in r),0)
        self.assertEqual(sum(int(x['negative_counts']) for x in r),16)
        self.assertEqual(sum(int(x['outside']) for x in r),16)
        self.assertEqual(Counter(x['status'] for x in r),{'assessed':400,'boundary':2})
        self.assertEqual(a.rate(12,0),0)
        self.assertEqual(a.rate(-1,4),-25)
    def test_input_guard(self):
        points=a.rows(a.C/'tracts.csv');v=a.rows(a.C/'replicates.csv')
        for data in (v[:-1],v+v[:1],[dict(v[0],Var_Rep1='0')]+v[1:],[dict(reversed(list(v[0].items())))]+v[1:]):
            with self.assertRaises(ValueError):a.load(points,data)
        with self.assertRaises(ValueError):a.se([1]*80)
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'out';a.run(p)
            self.assertEqual(len(list(p.glob('*.csv'))),4)
            for f in p.glob('*.csv'):self.assertEqual(f.read_bytes(),(a.D/'results'/f.name).read_bytes())
    def test_header_and_sensitivity(self):
        import sensitivity
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'v.csv'
            p.write_text('GEO_ID,Var_Rep80,Var_Rep80\nx,1,1\n')
            with self.assertRaisesRegex(ValueError,'duplicate header'):a.rows(p)
            out=p.with_name('screen.csv');sensitivity.main(out)
            self.assertEqual(out.read_bytes(),(a.D/'sensitivity.csv').read_bytes())
            self.assertEqual([(r['passing'],r['retained']) for r in a.rows(out)],[('10','7'),('7','6'),('0','0'),('0','0')]*2)
