import unittest,itertools,tempfile,hashlib
import outreach as o
from fractions import Fraction as F
from pathlib import Path
D=o.D
def score(v,c):
    n,x,*_=v
    return x if n<=c else F(c*x,n)
class TestOutreach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.frames,cls.omitted=o.load()
    def test_frozen(self):
        for s in (D/'freeze.sha256').read_text().splitlines():
            want,file=s.split()
            self.assertEqual(hashlib.sha256((D/file).read_bytes()).hexdigest(),want)
        self.assertEqual(len(set(self.omitted)),6)
        self.assertTrue(all(not set(p).intersection(self.omitted) for p in self.frames.values()))
    def test_all_boundaries(self):
        for label,p in self.frames.items():
            start=1
            for r in o.read(D/'results/intervals.csv'):
                if r['frame']!=label:continue
                a,b=map(int,(r['first'],r['last']))
                self.assertEqual(start,a)
                self.assertGreaterEqual(b,a)
                for c in {a,b,(a+b)//2}:
                    brute=sorted(p,key=lambda g:(-score(p[g],c),g))[:10]
                    self.assertEqual(sorted(brute),r['selection'].split())
                start=b+1
            self.assertEqual(start,max(v[0] for v in p.values())+1)
    def test_full_landmarks(self):
        for r in o.read(D/'results/landmarks.csv'):
            p=self.frames[r['frame']];c=int(r['per_tract']);s=r['selection'].split()
            self.assertEqual(len(set(s)),10)
            best=sum(sorted((score(v,c) for v in p.values()),reverse=True)[:10])
            actual=sum(score(p[g],c) for g in s)
            self.assertEqual(actual,F(r['exact_units']))
            self.assertEqual(best-actual,F(r['exact_loss']))
            self.assertEqual(int(r['unused']),sum(max(0,c-p[g][0]) for g in s))
            if r['rule']=='targeted':
                self.assertEqual(s,sorted(sorted(p,key=lambda g:(-min(c,p[g][1]),g))[:10]))
    def test_subset_and_pool(self):
        p={'d':(4,3),'c':(4,3),'a':(1,1),'b':(2,1),'e':(3,0)}
        for k in range(1,6):
            subsets=list(itertools.combinations(p,k))
            seq=list(o.scan(p,k))
            self.assertEqual(seq,list(o.scan(dict(reversed(p.items())),k)))
            for c,selected in seq:
                high=max(sum(score(p[g],c) for g in s) for s in subsets)
                self.assertEqual(o.expected(p,selected,c),high)
                for s in subsets:
                    b=k*c
                    brute=max(sum(F(t*p[g][1],p[g][0]) for t,g in zip(v,s))
                        for v in itertools.product(*(range(p[g][0]+1) for g in s)) if sum(v)<=b)
                    self.assertEqual(o.pooled(p,s,b),(brute,max(0,b-sum(p[g][0] for g in s))))
        self.assertEqual(seq[-1][0],4)
        self.assertEqual(list(o.scan(p,1))[-1][1],('c',))
    def test_invalid(self):
        for fn in [o.expected,o.pooled]:
            for s,b in [(['a','a'],1),(['a'],-1)]:
                with self.assertRaises(ValueError):fn({'a':(4,3)},s,b)
        with self.assertRaises(ValueError):o.top({'a':2},2)
    def test_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            o.run(Path(tmp))
            self.assertEqual({p.name:p.read_bytes() for p in Path(tmp).glob('*.csv')},
                             {p.name:p.read_bytes() for p in (D/'results').glob('*.csv')})
