import itertools,math,hashlib,unittest,random
from statistics import mean
from rank import D,Q,N,queue,select,load,keyed,run
import tipping

class Sharp(unittest.TestCase):
    def test_extrema(self):
        rng=random.Random(910001)
        for n in (1,2,3,4):
            for _ in range(8):
                values={(j,o):rng.randint(-3,4) for j in range(1,n+1) for o in (3,6)}
                for quota in range(n+1):
                    for mode in ('same','separate','pooled'):
                        legal=[]
                        for t in itertools.combinations(values,2*quota):
                            a,b=({j for j,h in t if h==o} for o in (3,6))
                            if mode=='same' and a!=b:continue
                            if mode=='separate' and len(a)!=len(b):continue
                            legal.append(sum(values[j] for j in t))
                        for top in (True,False):
                            pick=select(values,n,quota,mode,top)
                            self.assertEqual(len(pick),2*quota)
                            self.assertEqual(sum(values[k] for k in pick),(max if top else min)(legal))
    def test_incomplete(self):
        for wrong,n,scope in [({(1,3):1},1,'pooled'),({(1,3):0,(1,6):float('nan')},1,'same'),
                              ({(1,3):0,(1,6):0},-1,'same'),({(1,3):0,(1,6):1},2,'separate'),
                              ({(1,3):0,(1,6):0},1,'unknown')]:
            with self.assertRaises(ValueError):select(wrong,1,n,scope,True)
        with self.assertRaises(ValueError):keyed([dict(day=1)]*2,['day'])
    def test_by_hand(self):
        # The third of three simultaneous requests waits ten minutes.
        self.assertEqual(queue([(0,12,30)]*3,0,'desk',10),(10/3,0.,0.))
        self.assertEqual(queue([(0,12,30)]*3,0,'bay',0),(4.,0.,0.))
        # At exactly sixty minutes the third request is still within the threshold.
        self.assertEqual(queue([(0,60,30)]*3,0,'bay',0),(20.,0.,0.))
        self.assertEqual(queue([(0,61,30)]*3,0,'bay',0)[1],100/3)
        self.assertEqual(queue([(470,20,130)],3,'bay',0),(0.,0.,30.))
        self.assertEqual(queue([(0,12,30)],6,'bay',15),(3.,0.,0.))
    def test_invalid_clock(self):
        for v in ([],[(1,2,3),(0,4,2)],[(2,4,-1)]):
            with self.assertRaises(ValueError):queue(v,0,'desk',10)
        with self.assertRaises(ValueError):queue([(2,4,2)],3,'desk',-2)
    def test_historical_endpoints(self):
        # The independent source stores whole-day changes at p=0 and p=1.
        prior=load(Q/'results/primary.csv')
        parts=load(D/'results/patterns.csv')
        self.assertEqual(len(prior),1024)
        base=mean(float(r['vs_direct_p0']) for r in prior)
        correction=sorted(float(r['vs_direct_p1'])-float(r['vs_direct_p0']) for r in prior)
        rows=load(D/'results/bounds.csv')
        self.assertEqual(len(rows),270)
        for r in rows:
            if r['objective']!='vs_direct_mean_min' or r['percent']!='50':continue
            if r['scope']=='same':
                offset=correction[:512] if r['endpoint']=='minimum' else correction[512:]
                expected=base+sum(offset)/N
            elif r['scope']=='separate':
                picked=[q for q in parts if q['endpoint']==r['endpoint'] and q['false_zero']=='1']
                self.assertEqual(len(picked),1024)
                self.assertEqual(sum(q['occupied']=='6' for q in picked),512)
                expected=base+sum(float(q['vs_direct_mean_min']) for q in picked)/(6*N)
            else:continue
            self.assertAlmostEqual(float(r['vs_direct_mean_min']),expected,10)
    def test_only_contrasts(self):
        rows=load(D/'results/bounds.csv')
        for r in rows:
            for m in ('mean_min','over60_pp','overrun_min'):
                self.assertAlmostEqual(float(r['vs_direct_'+m]),float(r['verify_'+m])-float(r['direct_'+m]),10)
            if r['percent']=='50':
                self.assertLess(float(r['verify_mean_min']),0)
                self.assertGreater(float(r['verify_over60_pp']),0)
        self.assertEqual(sum(r['endpoint']=='minimum' for r in rows),135)
    def test_exchange(self):
        a=load(D/'results/patterns.csv')
        assert len(a)==4096
        for o in ('3','6'):
            for end in ('minimum','maximum'):
                ordered=sorted((float(r['vs_direct_mean_min']),r['false_zero']) for r in a if r['occupied']==o and r['endpoint']==end)
                self.assertLess(ordered[511][0],ordered[512][0])
                self.assertEqual([x[1] for x in ordered],(['1']*512+['0']*512)[::1 if end=='minimum' else -1])
    def test_tipping(self):
        x,points=tipping.profile(-2,3,-7)
        self.assertAlmostEqual(x,.2)
        self.assertAlmostEqual(next(t[-1] for t in points if t[0]==x),0)
        rows=load(D/'results/probabilities.csv')
        for mode in ('same','separate'):
            a=[x for x in rows if x['design']==mode]
            self.assertEqual(len(a),9)
            high=next(float(x['high_sec']) for x in a if float(x['spread_pp'])==10)
            self.assertEqual(high>0,mode=='separate')
    def test_locked(self):
        for x in (D/'followup.sha256').read_text().splitlines():
            h,p=x.split('  ',1)
            self.assertEqual(hashlib.sha256((D/p).read_bytes()).hexdigest(),h)
        for k,s in run().items():self.assertEqual((D/'results'/k).read_text(),s)
        self.assertEqual(tipping.calculate(),(D/'results/probabilities.csv').read_text())
        self.assertEqual(tipping.boundaries(),(D/'results/cutoffs.csv').read_text())
