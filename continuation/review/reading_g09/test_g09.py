import unittest,collections,itertools,math
import compare_g09 as m
class Investment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=m.read(m.D/'b25044.csv')
        cls.orig=m.read(m.R/'tracts.csv')
        cls.weights,cls.checks=m.matched(cls.source,cls.orig)
        cls.inc,cls.plans=m.network(cls.weights)
    def test_frame(self):
        self.assertEqual(len(self.source),618)
        self.assertEqual(len(self.inc),81)
        self.assertEqual(sum(x[0] for x in self.weights.values()),18435)
        self.assertEqual({r[-1] for r in self.checks[1:]},{0})
        neg=[r['GEOID'] for r in self.source for k in m.fields[3:] if int(r[k])<0]
        self.assertEqual((len(neg),len(set(neg))),(14,3))
    def test_bad_data(self):
        for bad in [self.source[1:],self.source+[self.source[0]],[dict(reversed(list(self.source[0].items())))]+self.source[1:],[dict(self.source[0],ESTIMATE='1')]+self.source[1:],[dict(self.source[1],Var_Rep1='-999999')]+self.source[:1]+self.source[2:]]:
            with self.assertRaises(ValueError):m.matched(bad,self.orig)
        with self.assertRaises(ValueError):m.limits([0]*80)
    def test_assignment_independent_split(self):
        for a,b,h,k in itertools.product(range(6),repeat=4):
            brute=max(min(k,a+x)+min(k,b+h-x) for x in range(h+1))
            self.assertEqual(brute,m.cap2(a+h,b+h,h,k))
            if b+h<=k:self.assertEqual(brute,b+h+min(k,a))
        with self.assertRaises(ValueError):m.cap2(2,4,3,5)
    def test_precision_independent_reconstruction(self):
        # Expand every possible division of the overlap for each two-site precision statistic.
        sums=collections.Counter()
        for p in self.plans:
            if p=='none':continue
            l,*right=p.split('+')
            r=right[0] if right else 'X'
            key=[(key,l in label,r in label) for key,label in self.inc.items()]
            series=[]
            for j in range(81):
                a,b,h=[sum(self.weights[k][j] for k,u,v in key if (u,v)==xy) for xy in ((True,False),(False,True),(True,True))]
                series.append(max(min(3000,a+i)+min(3000,b+h-i) for i in range(h+1)))
            sums[p]=sum((v-series[0])**2 for v in series[1:])
            if p=='A+C':ac=series
            if p=='B+C':bc=series
        sums['AC_minus_BC']=sum((a-b-43)**2 for a,b in zip(ac,bc))
        for row in m.read(m.D/'precision.csv'):self.assertEqual(sums[row['measure']],int(row['squared_deviation_sum']))
    def test_survey_contrast(self):
        ids={r['GEO_ID'] for r in m.read(m.P/'incremental.csv') if r['options'] in ('B','A B')}
        total=[sum(int(r[key]) for r in self.source if r['GEOID'] in ids and r['ORDER']!='1') for key in m.fields[2:]]
        self.assertEqual(total[0],2957)
        margin=1.645*math.sqrt(.05*sum((x-2957)**2 for x in total[1:]))
        self.assertAlmostEqual(margin,415.64645,places=5)
        self.assertEqual(m.limits([42]*81),[42,0,0,42,42,42,42])
        self.assertEqual(m.limits(total)[1],m.limits([3000-x for x in total])[1])
    def test_decision(self):
        grid={int(r['per_site']):r for r in m.read(m.D/'capacity.csv')}
        self.assertEqual((grid[2957]['winner'],grid[2958]['winner']),('B+C','A+C'))
        self.assertEqual(grid[3000]['difference'],'43')
        self.assertEqual(grid[3000]['envelope_lo'],'0')
        self.assertEqual(grid[3000]['envelope_hi'],'580.698753')
        self.assertEqual(grid[2100]['envelope_hi'],'')
        self.assertFalse(any(int(r['all_three']) for r in grid.values()))
    def test_rebuild(self):
        for key,v in m.build().items():self.assertEqual((m.D/key).read_bytes(),v.encode())

class Pair(unittest.TestCase):
    def test_cancellation(self):
        from paired_g09 import supplement
        # Cancel shared A and B-only membership before forming sums.
        signs={r['GEO_ID']:int('A' in r['options'])-int('B' in r['options'] and 'C' not in r['options']) for r in m.read(m.P/'incremental.csv')}
        src=m.read(m.D/'b25044.csv')
        vals=[sum(signs.get(r['GEOID'],0)*int(r[name]) for r in src if r['ORDER'] in ('3','10')) for name in m.fields[2:]]
        self.assertEqual(vals[0],944)
        self.assertAlmostEqual(math.sqrt(sum((v-944)**2 for v in vals[1:])/20),376.401979,6)
        self.assertEqual(collections.Counter(signs.values()),{1:25,-1:22,0:3+1+13+5+12})
        rows=m.read(m.D/'paired.csv')
        self.assertEqual([int(r['per_site']) for r in rows if int(r['strict'])],list(range(3500,4001,100)))
        self.assertEqual(supplement().encode(),(m.D/'paired.csv').read_bytes())
    def test_identity(self):
        for a,b,k in itertools.product(range(12),repeat=3):
            d=min(k,a)-min(k,b)
            self.assertEqual(d>0,min(k-b,a-b)>0)
            if d>0:self.assertEqual(d,min(k-b,a-b))
