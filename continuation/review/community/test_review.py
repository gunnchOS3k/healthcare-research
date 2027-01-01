from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import run as m


class Methods(unittest.TestCase):
    def test_exact_support(self):
        p=m.Population([2,3,4,2],[1,2,2,0],[4,2,1,1],['A','A','B','B'])
        domain=[v for v in product(range(3),range(4),range(1,4),range(2))
                if sum(v[:2])==3 and sum(v[2:])==2]
        for c in product([-2,0,1],repeat=4):
            self.assertEqual(p.support(c),max(sum(a*b for a,b in zip(v,c)) for v in domain))
        with self.assertRaises(ValueError):
            m.Population([1],[2],[3],['A'])

    def test_band(self):
        # Include the upper distance boundary and exclude the lower one for losses.
        a,b,c=m.bands([3,4,5,6,7,8,9,10],4,8)
        self.assertEqual((a,b,c),({3,4},{2,3,4,5},{1,2,3,4,5,6}))
        self.assertEqual(m.bands([0],-1,1),({0},{0},{0}))

    def test_replicates(self):
        p,r=m.ratio_moe([2,2],[[3,1]]*80,{0})
        self.assertEqual(p,50)
        self.assertAlmostEqual(r,82.25)
        with self.assertRaises(ValueError):
            m.ratio_moe([2,2],[[2,2]]*79,{0})

    def test_shared_weights(self):
        p=m.Population([2,2,2],[1,1,1],[1,1,1],['A']*3)
        a=m.Plan('A',5000,{0,1},0,2,0,4,0)
        b=m.Plan('B',10000,{1,2},0,2,0,4,0)
        for q,obj in product([0,1],['reach','efficiency']):
            order,score,risk,div=m.regret(p,[a,b],q,obj)
            def value(plan,counts):
                weight=sum(counts[i]+q*(2-counts[i])/4 for i in plan.ids)
                return weight*(10000/plan.cost if obj=='efficiency' else 1)
            domain=[x for x in product(range(3),repeat=3) if sum(x)==3]
            for x,y in ((a,b),(b,a)):
                self.assertEqual(risk[x.key][0]/div,max(0,max(value(y,w)-value(x,w) for w in domain)))
        self.assertEqual(order[0],'A')

    def test_daylight(self):
        p,pts,hubs,sites,reps=m.source()
        plans=list(m.plans(p,pts,sites,'day',30,1.25,10))
        by_key={a.key:a for a in plans}
        self.assertEqual(by_key['B+C'].duplicate,98)
        self.assertEqual(by_key['A+C'].added,5608)
        self.assertEqual(by_key['A+C'].base,3283)
        x,y=by_key['A+C'],by_key['B+E']
        # Independent dual evaluation of maximum challenger advantage.
        coeff=[int(i in y.ids)-int(i in x.ids) for i in range(len(pts))]
        dual=0
        for g in set(p.county):
            group=[i for i,c in enumerate(p.county) if g==c]
            def bound(t):
                total=t*sum(p.x[i] for i in group)
                for i in group:
                    f=coeff[i]-t
                    total+=f*(max(0,p.x[i]-p.margin[i]) if f<0 else min(p.n[i],p.x[i]+p.margin[i]))
                return total
            dual+=min(map(bound,(-1,0,1)))
        self.assertEqual(dual,p.support(coeff))
        self.assertEqual(dual,4110)

    def test_clean(self):
        with TemporaryDirectory() as d:
            directory=Path(d)
            m.run(directory)
            for path in (m.ROOT/'results').glob('*.csv'):
                self.assertEqual(path.read_bytes(),(directory/path.name).read_bytes())
            for name,size in [('D02',12),('G09',144),('committed',24)]:
                self.assertEqual(len(m.read(directory/(name+'.csv'))),size)
