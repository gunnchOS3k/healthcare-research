from run import *
import unittest,tempfile
class Audit(unittest.TestCase):
    def test_reconstruct(self):
        v1=rows(D.parent/'results/tasks.csv');old=rows(O/'HA-03/episodes.csv')
        for n,mode,acad,extra,outage in itertools.product((9,16),('immediate','posted'),(0,1),(0,2),(0,120)):
            m,e,j=replay(n,mode,acad,extra,outage)
            self.assertEqual(len(e),n+12)
            self.assertEqual({r['visit'] for r in e},{r['visit'] for r in j if r['job']=='post'})
            self.assertEqual(len([r for r in j if r['job']=='post']),n+12)
            for r in e:
                self.assertTrue(r['arrival']<=r['placed']<=r['clear']<=r['depart']<=r['start']<r['clean']<=r['release']<=r['post'])
                self.assertEqual(r['clean']-r['start'],45)
                self.assertEqual(r['release'],r['post' if mode=='posted' else 'clean'])
            for group,start,end in [(j,'start','end'),(e,'start','clean')]+[([r for r in e if r['room']==i],'placed','release') for i in range(1,9)]:
                g=sorted(group,key=lambda r:r[start])
                self.assertTrue(all(x[end]<=y[start] for x,y in zip(g,g[1:])))
            fees=m['clean_paid_h']*30+m['cart_shifts']*20+len(e)*5+m['days']*(8*32+extra*48+25)+acad*90+m['classes']*40+m['audits']*8
            self.assertEqual(fees,m['spend_usd'])
            self.assertEqual(m['settled_usd'],1800-fees+100*len(e))
            if mode=='immediate':
                a=[r for r in old if r['early']==str(n) and r['roster']=='standard' and r['metres']=='300' and r['reserve']=='0']
                self.assertEqual({r['visit']:(int(r['placed']),int(r['ready'])) for r in a},{r['visit']:(r['placed'],r['clean']) for r in e})
                self.assertEqual([(r['job'],r['visit'],int(r['start'])) for r in v1 if r['setting']==f'{n}-standard-300-0-{acad}-{extra}-{outage}'],[(r['job'],r['visit'],r['start']) for r in j if r['day']<2])
    def test_bad(self):
        with self.assertRaises(ValueError):replay(9,'unknown',1,2,0)
        with self.assertRaises(ValueError):replay(9,'posted',1,-1,0)
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as d:
            main(Path(d))
            for p in (D/'results').glob('*.csv'):self.assertEqual(p.read_bytes(),(Path(d)/p.name).read_bytes())
