import unittest,tempfile
from pathlib import Path
import model as m
import reserve
from test_model import by,reference
D=Path(__file__).resolve().parent
def table(name):return m.read(D/'evaluation'/(name+'.csv'))
class Evaluation(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'output'
            reserve.build(p)
            for f in p.iterdir():self.assertEqual((D/'evaluation'/f.name).read_bytes(),f.read_bytes())
    def test_independent_pricing(self):
        raw=table('streams');cases=table('choices')
        self.assertEqual(len(cases),56)
        self.assertEqual(len(by(raw,'gate plan width seed')),6144)
        x=by(raw,'gate plan width')
        for group,rows in x.items():
            self.assertEqual([int(r['seed']) for r in rows],list(range(512)))
            for r in rows:
                self.assertEqual(int(r['cost'])-int(r['advance']),1800)
        for row in cases:
            g=row['gate'];b=int(row['reserve'])
            training={};test={}
            for p in ('relief','base','cart'):
                runs=x[g,p,row['width'] if p=='cart' else '45']
                train=runs[:256];test[p]=runs[256:]
                if any(int(r['advance'])>b or int(r['deadline']) for r in train):continue
                training[p]=(sum(int(r['wait']) for r in train),sum(int(r['cost']) for r in train))
            if not training:
                self.assertEqual(row['choice'],'hold')
                self.assertTrue(all(not row[k] for k in list(row)[4:]))
                continue
            limit=min(x[0] for x in training.values())+15*30*256
            _,_,plan=min((c,w,p) for p,(w,c) in training.items() if w<=limit)
            self.assertEqual(plan,row['choice'])
            v=test[plan]
            self.assertEqual(int(row['over_budget']),sum(int(r['advance'])>b for r in v))
            self.assertEqual(int(row['late']),sum(int(r['deadline']) for r in v))
            self.assertEqual(int(row['shortfall']),max([0]+[int(r['advance'])-b for r in v]))
            self.assertAlmostEqual(float(row['test_min']),sum(int(r['wait']) for r in v)/7680)
            self.assertAlmostEqual(float(row['test_usd']),sum(int(r['cost']) for r in v)/256)
    def test_grid(self):
        raw=by(table('streams'),'gate plan width seed')
        h,c=m.load()[m.case(16)]
        for seed in (256,511):
            for width in (30,35,40,45):
                for g in ('linked','separate'):
                    v=[dict(vars(x)) for x in h+m.select(m.intake(seed),10)]
                    daily=reference(v,g,'cart',width)
                    r,=raw[g,'cart',str(width),str(seed)]
                    self.assertEqual(int(r['wait']),sum(x['placed']-x['arrival'] for x in v if x['visit'].startswith('N')))
                    self.assertEqual(int(r['cost']),sum(x[0] for x in c)+sum(y[-1] for y in daily))
        with self.assertRaises(ValueError):m.run((h,c),[],'linked','cart',cart_time=46)
    def test_tie_and_fail_closed(self):
        p={k:dict(mean_usd=20,mean_min=15,max_advance=10,miss=0) for k in reserve.plans}
        p['relief'].update(mean_min=0,mean_usd=25)
        self.assertEqual(reserve.decide(p,9),'hold')
        self.assertEqual(reserve.decide(p,10),'base')
        p['base']['miss']=1
        self.assertEqual(reserve.decide(p,10),'cart')
        p['cart']['mean_min']=15.01
        self.assertEqual(reserve.decide(p,10),'relief')
    def test_reader(self):
        from explore import render
        self.assertEqual((D/'explore.html').read_text(),render())
