"""Independent boundary checks plus a complete offline replay."""
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import importlib.util
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('audit_access',HERE/'audit_access.py')
a=importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
def result(name):
    return a.read(HERE/'results'/(name+'.csv'))
def value(i,j):
    row,=[r for r in result('tokens') if int(r['inventory_line'])==i and int(r['ordinal'])==j]
    return float(row['computed'])

class Audit(unittest.TestCase):
    def test_inventory_coverage(self):
        inventory=a.read(a.REVIEW/'number_inventory.csv')
        lines=result('lines')
        tokens=result('tokens')
        self.assertEqual(len(lines),80)
        self.assertEqual(len(tokens),398)
        for line in lines:
            i=int(line['inventory_line'])
            actual=[t for t in tokens if int(t['inventory_line'])==i]
            self.assertEqual(' '.join(t['token'] for t in actual),inventory[i-2]['tokens_requiring_review'])
            text=(a.ROOT/inventory[i-2]['original_path']).read_text().splitlines()[int(line['md_line'])-1]
            for j,t in enumerate(actual,1):
                self.assertEqual(int(t['ordinal']),j)
                self.assertTrue(text.startswith(t['token'],int(t['start_column'])-1))
                self.assertEqual(t['human_review'],'pending')
        self.assertEqual(Counter(t['result'] for t in tokens),Counter({'match':180,'setting reproduced':32,
          'reference open':102,'source review open':23,'assumption open':39,'identifier located':10,'identifier only':12}))

    def test_all_tables_and_prior_cells(self):
        tables=result('tables')
        self.assertEqual(len(tables),14)
        self.assertEqual(sum(int(r['cells']) for r in tables),15465)
        self.assertFalse(any(int(r['mismatches']) for r in tables))
        prior=result('prior')
        old=[r for r in prior if r['prior_file']=='tables/numeric.csv']
        self.assertEqual(len({r['inventory_line'] for r in old}),18)
        self.assertEqual(len({r['prior_line'] for r in old}),87)
        self.assertEqual(len(prior),90)
        self.assertTrue(all(r['status']=='match' for r in prior))

    def test_exact_digital_threshold(self):
        rows=a.raw('PH-02','tracts')
        triples=[tuple(int(t[k]) for k in ['B28001_E001','B28002_E004','B28001_E011']) for t in rows]
        N,B,C=map(sum,zip(*triples))
        # Strict integer products, with no rounded regional shares.
        both=[n for n,b,c in triples if b*N<B*n and c*N>C*n]
        self.assertEqual((len(both),sum(both)),(value(233,1),value(233,2)))
        self.assertEqual(sum(min(n-b,d) for n,b,d in triples),value(233,5))
        self.assertEqual(sum(n==0 for n,b,d in triples),5)
        self.assertEqual(sum(n-b for n,b,d in triples),value(227,4))

    def test_standardization(self):
        sizes=a.raw('PH-01','sizes')
        counties=[r for r in sizes if r['GEO_ID'].endswith(('18089','18091','18127'))]
        total=sum(int(r['households']) for r in counties)
        def standard(part):
            return sum(F(100*int(r['no_vehicle'])*sum(int(t['households']) for t in counties if t['size']==r['size']),
                         total*int(r['households'])) for r in part)
        for i,c in enumerate(['18089','18127','18091','1714000'],260):
            self.assertAlmostEqual(float(standard([r for r in sizes if r['GEO_ID'].endswith(c)])),value(i,6),places=10)
        self.assertTrue(0.125<value(264,8)<0.13)
        self.assertGreater(value(264,8),0.12)

    def test_shared_overlaps(self):
        # Replace travel times with squared distances and count all repeated claims explicitly.
        sites=a.raw('CP-02','partners')
        tracts=a.raw('CP-02','tracts')
        def within(r,s):
            return sum(((D(r[k])-D(s[k]))*factor)**2 for k,factor in [('lat',111),('lon',83)])*D('1.25')**2<=64
        totals=Counter()
        for t in tracts:
            included={s['id'] for s in sites if within(t,s)}
            if included.intersection({'H1','H2','H3'}):continue
            weight=int(t['B08201_E002'])
            for plan in ('B','C','BC'):
                if included.intersection(plan):totals[plan]+=weight
            if {'B','C'}<=included:totals['both']+=weight
        self.assertEqual((totals['B'],totals['C'],totals['both']),(value(435,1),value(435,2),value(435,3)))
        self.assertEqual(totals['BC'],value(432,2))
        self.assertTrue(value(432,3)<value(433,3)<value(435,4))

    def test_exact_comparison_and_rounding(self):
        self.assertTrue(a.check('6.00',5.997))
        self.assertFalse(a.check('6.00',5.994))
        self.assertFalse(a.check('40',39.999))
        self.assertEqual(a.margin(10,10,1,3)[1],1)
        self.assertEqual(a.margin(1,10,2,1)[1],0)

    def test_rebuild_every_byte(self):
        with TemporaryDirectory(dir=HERE) as tmp:
            dest=Path(tmp)/'replay'
            a.run(dest)
            expected=sorted((HERE/'results').glob('*.csv'))
            self.assertEqual(len(expected),5)
            for file in expected:self.assertEqual(file.read_bytes(),(dest/file.name).read_bytes())
            with self.assertRaises(FileExistsError):a.run(dest)
