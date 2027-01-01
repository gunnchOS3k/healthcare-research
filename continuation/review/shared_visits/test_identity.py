import unittest,tempfile,math
from pathlib import Path
import audit_visits as a
D=Path(__file__).resolve().parent
class Verify(unittest.TestCase):
    def test_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'result'
            a.build(out)
            self.assertEqual(len(list(out.glob('*.csv'))),4)
            for f in out.glob('*.csv'):self.assertEqual(f.read_bytes(),(D/'results'/f.name).read_bytes())
    def test_preimages(self):
        rows=a.read(D/'results/fields.csv')
        self.assertEqual(len(rows),96)
        for r in rows:
            k=r['key']
            distinct='V' in k or ('M' in k and r['mode']=='actual')
            if 'S' not in k:maps=6
            elif distinct:maps=1
            elif 'A' in k and r['edition']!='3':maps=2
            else:maps=6
            self.assertEqual(int(r['maps_per_pattern']),maps)
            self.assertEqual(int(r['observed_patterns'])*maps,math.factorial(3))
            self.assertEqual(int(r['minimal']),int(maps==1 and len(k)==2))
    def test_crossed(self):
        past={r['rule']:r for r in a.read(D.parent/'revisions/results/totals.csv')}
        rows=a.read(D/'results/crossed.csv')
        self.assertEqual(len(rows),128)
        for r in rows:
            ref=past[r['rule']]
            key=r['key']
            unique='S' in key and ('V' in key or 'M' in key and r['mode']=='actual')
            self.assertEqual(int(r['missing']),int(ref['held']))
            self.assertEqual(int(r['ambiguous']),(3840-int(ref['held']))*int(not unique))
            for field,original in [('current','current'),('stale','stale'),('same_total_stale','stale_same_total')]:
                self.assertEqual(int(r[field]),int(unique)*int(ref[original]))
    def test_witness(self):
        v,s=a.load()
        self.assertEqual([v['visit'] for v in v],['v1','v2','v3'])
        r=a.read(D.parent/'revisions/results/cases.csv')[4]
        self.assertEqual(a.replay(r,11),(3,3))
        self.assertEqual(a.replay(r,12),(3,1))
        self.assertEqual(a.count(a.catalog(v,1),'SV'),(6,1))
        self.assertEqual(a.count(a.catalog(v,3),'SA'),(1,6))
        self.assertEqual(a.count(a.catalog(v,2),'SA'),(3,2))
        self.assertEqual(sum(p[2] for p in a.catalog(v,3)),sum(p[2] for p in a.catalog(v,1)))
        self.assertNotEqual(a.catalog(v,3)[1][1],a.catalog(v,1)[1][1])
        self.assertEqual([int(x['wrong_supported']) for x in a.linkage(v,s)],[0,2])
