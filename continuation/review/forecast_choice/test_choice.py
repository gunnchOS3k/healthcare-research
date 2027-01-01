import unittest
import compare as c
from fractions import Fraction as F
from itertools import product
class Decision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q=c.totals()
        cls.rows=list(c.test_future(cls.q))
    def test_rebuild(self):
        for name,data in c.build().items():self.assertEqual(data,(c.D/name).read_bytes())
    def test_export_aggregation(self):
        # Separate implementation on values rounded to six places in the historical export.
        rows=c.read('results/predictions.csv')
        for (group,b,m),r in self.q.items():
            vals=[x for x in rows if x['area'] in c.GROUPS[group] and x['model']==m and (not b or int(x['window'])==b)]
            gaps=[int(v['actual'])-F(v['forecast']) for v in vals]
            self.assertEqual(sum(d>0 for d in gaps),r['below'])
            for sign,key in [(1,'deficit84'),(-1,'excess84')]:
                self.assertLessEqual(abs(sum(max(sign*d,0) for d in gaps)-F(r[key],84)),F(len(vals),2000000))
    def test_partition(self):
        for m in c.METHODS:
            for name in ['deficit84','excess84','arrivals','below','n']:
                pooled=self.q['all',0,m][name]
                self.assertEqual(pooled,sum(self.q[g,0,m][name] for g in ['low','high']))
                self.assertEqual(pooled,sum(self.q[a,b,m][name] for a,b in product(c.AREAS,range(1,5))))
    def test_history_only(self):
        for b in [2,3,4]:
            short={k:x for k,x in self.q.items() if k[1] and k[1]<b}
            for r in self.rows:
                if r['block']==b:self.assertEqual(c.select(short,r['group'],r['weight'],b,r['rule']),r['pick'])
    def test_ties(self):
        a={'deficit84':1,'excess84':1}
        self.assertEqual(c.crossing(a,a),'coincident')
        self.assertEqual(c.crossing(a,dict(a,excess84=2)),'parallel')
        self.assertEqual(c.select({('all',1,m):a for m in c.METHODS},'all',2,2,'recent'),'lag7')
    def test_all_crossings(self):
        for g,b,a,t in product(c.GROUPS,range(5),c.METHODS,c.METHODS):
            if a==t:continue
            x,y=self.q[g,b,a],self.q[g,b,t]
            k=c.crossing(x,y)
            if k not in ('parallel','coincident'):self.assertEqual(c.loss(x,F(k)),c.loss(y,F(k)))
    def test_primary(self):
        x,y=self.q['all',0,'neighbors3'],self.q['all',0,'weekday4']
        self.assertLess(c.loss(x,1),c.loss(y,1))
        self.assertGreater(c.loss(x,2),c.loss(y,2))
        self.assertEqual(c.crossing(x,y),'925/501')
        self.assertEqual(F(x['deficit84']-y['deficit84'],84),F('41.75'))
    def test_sequence(self):
        recent=[r for r in self.rows if r['weight']==2 and r['group']=='all' and r['rule']=='recent']
        self.assertEqual([x['pick'] for x in recent],['neighbors3','lag7','neighbors3'])
        self.assertEqual(sum(r['n'] for r in recent),336)
        self.assertEqual(sum(F(r['score84']-r['fixed84'],84) for r in recent),F(340,3))
        self.assertEqual(len(self.rows),315)
        for r in self.rows:self.assertGreaterEqual(r['gap84'],0)
