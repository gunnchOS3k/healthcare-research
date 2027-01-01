import itertools,hashlib,unittest,tempfile
from county import D,F,load,read,value,Path,splits,best,run
class Coverage(unittest.TestCase):
    def test_freeze(self):
        for s in (D/'county-inputs.sha256').read_text().splitlines():
            want,file=s.split()
            self.assertEqual(hashlib.sha256((D/file).read_bytes()).hexdigest(),want)
    def test_subsets(self):
        p={i:F((i+1)%4,7) for i in range(9)};area={i:i%3 for i in p}
        for k in (3,6,8):
            for floor in range(k//3+1):
                feasible=[s for s in itertools.combinations(p,k) if min(sum(area[i]==j for i in s) for j in range(3))>=floor]
                score=lambda s:sum(p[i] for i in s)
                self.assertEqual(best(splits(p,area,k),floor)[1],min(feasible,key=lambda s:(-score(s),s)))
    def test_independent_greedy(self):
        p=load()[0]['NW'];rank=sorted(p,key=lambda g:(-value(p,g,100),g))
        for r in read(D/'county/floors.csv'):
            required=int(r['minimum']);forced=[]
            for code in ('18089','18091','18127'):forced.extend([g for g in rank if g[9:14]==code][:required])
            s=forced+[g for g in rank if g not in forced][:10-len(forced)]
            self.assertEqual(sorted(s),r['selection'].split())
            self.assertEqual(sum(value(p,g,100) for g in s),F(r['exact_expected']))
    def test_reproduction(self):
        with tempfile.TemporaryDirectory() as tmp:
            run(Path(tmp))
            for p in (D/'county').glob('*.csv'):self.assertEqual((Path(tmp)/p.name).read_bytes(),p.read_bytes())
