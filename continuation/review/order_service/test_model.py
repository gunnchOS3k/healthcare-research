import math,unittest
from itertools import product
from collections import defaultdict
from fractions import Fraction as F
from statistics import mean
import model as m,holdout as h
class Orders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files={k:m.rows(m.D/'results'/(k+'.csv')) for k in ['historical','grid','selection','scores','contrasts','primary']}
    def test_original(self):
        self.assertEqual(m.encode(m.controls()),(m.D/'results/historical.csv').read_bytes())
    def test_reproduction(self):
        h.verify()
    def test_control_order(self):
        for path in [[(n,a,b) for _ in range(10)] for n,a,b in product((0,10,28,60),(True,False),(True,False))]:
            for s,b,p in product(m.SOURCES,(0,399,400,420,1600),(30,110)):
                self.assertEqual(m.season(path,b,40,p,s),m.independent(path,b,40,p,s))
        self.assertEqual(m.season([(25,True,True)]*4,420,40,90,'split')[-1],40)
        self.assertEqual(m.season([(28,False,False)]*4,400,40,90,'single')[:2],(112,0))
    def test_frozen_keys_and_choice(self):
        k=lambda r:(*h.identify(r),int(r['target']))
        rows=self.files['selection'];self.assertEqual(len(rows),162)
        self.assertEqual({k(r) for r in rows},{(b,c,p,l,t) for b,(c,p),l,t in product(m.BUDGETS,m.ENVS,m.LOTS,m.GOALS)})
        self.assertEqual(len(self.files['scores']),165)
        lookup={(k(r),r['rule']):r['policy'] for r in self.files['scores']}
        self.assertEqual(lookup,{(k(r),name):r[name] for r in rows for name in ('pooled','both') if r[name]!='none'})
        for r in rows:
            for rule in ('pooled','both'):
                t=int(r['target'])
                eligible=[v for v in self.files['grid'] if h.identify(r)==h.identify(v) and F(v['unfilled'])/int(v['units'])<=F(100-t,100)
                          and (rule=='pooled' or int(v['pass'+str(t)])>=461)]
                if eligible:
                    choice=min(eligible,key=lambda z:(F(z['holding']),F(z['days']),F(z['spend']),int(z['policy'].split('-')[1]),z['policy'].split('-')[0]))
                    self.assertEqual(choice['policy'],r[rule])
                else:self.assertEqual(r[rule],'none')
    def test_prefix_full_primary(self):
        from random import Random
        data=self.files['primary'];self.assertEqual(len(data),9*1024)
        self.assertEqual(len({(r['copy_pct'],r['persist_pct'],r['rule'],r['season']) for r in data}),len(data))
        # Rebuild the primary calendars from the stream specification instead of calling draws or calendar.
        for r in data:
            rng=[Random(39100000+10*(int(r['season'])-1)+v) for v in range(5)]
            path=[]
            for i in range(60):
                need=rng[0].randint(12,28)
                delay,other,copy,persist=[rd.random() for rd in rng[1:]]
                if i and persist*100<int(r['persist_pct']):a,b=path[-1][1:]
                else:
                    a=delay<1/4;b=a if 100*copy<int(r['copy_pct']) else other<1/4
                path.append((need,a,b))
            expected=m.independent(path,12000,40,*m.arm(r['policy']))
            self.assertEqual(tuple(int(r[f]) for f in ('demand','lost','shortage_days','holding_cents','purchases','blocked','close','open_units')),expected)
            self.assertEqual(int(r['attained']),int(F(expected[1],expected[0])<=F(1,50)))
    def test_marginal_supplier_control(self):
        lookup=defaultdict(list)
        for r in self.files['grid']:
            if r['policy'].startswith('single-'):
                lookup[r['cap'],r['lot'],r['persist_pct'],r['policy']].append((r['fill'],r['holding'],r['spend'],r['pass98']))
        self.assertEqual(len(lookup),90)
        for a in lookup.values():self.assertEqual((len(a),len(set(a))),(3,1))
    def test_precision(self):
        self.assertEqual(h.lower(1024,0,12),0)
        self.assertAlmostEqual(h.lower(1024,1024,12),(.05/12)**(1/1024),12)
        for n,k in [(5,1),(10,7),(50,45),(100,91)]:
            p=h.lower(n,k,12)
            self.assertAlmostEqual(sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1)),.05/12,12)
        for r in self.files['scores']:
            n=int(r['n']);k=int(r['pass'+r['target']])
            if k:
                p=float(r['lower_pct'])/100
                # Independent log-probability sum, no recurrence or bisection.
                self.assertAlmostEqual(math.fsum(math.exp(math.log(math.comb(n,i))+i*math.log(p)+(n-i)*math.log1p(-p)) for i in range(k,n+1)),.05/int(r['family']),7)
    def test_aggregate(self):
        samples=defaultdict(list)
        for r in self.files['primary']:samples[r['copy_pct'],r['persist_pct'],r['rule']].append(r)
        for r in self.files['scores']:
            if r['family']!='12':continue
            z=samples[r['copy_pct'],r['persist_pct'],r['rule']]
            self.assertEqual(sum(int(i['attained']) for i in z),int(r['pass98']))
            self.assertAlmostEqual(mean(int(i['purchases']) for i in z),float(r['spend']))
            self.assertEqual(sum(int(i['lost']) for i in z),int(r['unfilled']))
            self.assertEqual(int(r['units']),1229033)
        self.assertEqual(len(samples),9)
    def test_tie_and_floor(self):
        def row(p):return dict(n=10,unfilled=2,units=100,pass98=p,days=1,holding=25,spend=400)
        rows={(70,'split'):row(9),(70,'single'):row(9),(30,'single'):row(8)}
        self.assertEqual(m.choose(rows,98),'single-30')
        self.assertEqual(m.choose(rows,98,'both'),'single-70')
        self.assertEqual(m.choose(rows,99),'none')
        self.assertEqual(m.passes((100,2),98),True)
    def test_cost_contrast(self):
        pairs=[r for r in self.files['contrasts'] if r['cap']=='12000' and r['lot']=='40' and r['target']=='98']
        self.assertEqual(len(pairs),3)
        for r in pairs:
            vals=[(r2['rule'],int(r2['season']),int(r2['attained'])) for r2 in self.files['primary']
                  if r2['copy_pct']==r['copy_pct'] and r2['persist_pct']==r['persist_pct']]
            d={(rule,j):x for rule,j,x in vals}
            q=[100*(d['both',j]-d['pooled',j]) for j in range(1,1025)]
            self.assertAlmostEqual(sum(q)/1024,float(r['pass_pp']))
            self.assertAlmostEqual(math.sqrt((sum(x*x for x in q)-sum(q)**2/1024)/(1023*1024)),float(r['se_pass_pp']))
            self.assertEqual(q.count(100),int(r['gain']));self.assertEqual(q.count(-100),int(r['loss']))
