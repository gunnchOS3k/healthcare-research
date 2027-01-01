import csv,itertools,unittest
from fractions import Fraction as F
from compare import D,load,build,limits,adverse
def get(n):return list(csv.DictReader((D/n).read_text().splitlines()))
class Coverage(unittest.TestCase):
    def test_external_margins(self):
        a,p,q,b=load()
        self.assertEqual((sum(r[1] for r in a),sum(r[2] for r in a),p,q),(22536,14385,118,98))
        self.assertEqual((a[0],a[-1]),((3,2831,2285,142000),(8,2660,1351,51000)))
        self.assertEqual(sum(t[2] for t in a)+p,14503)
    def test_enumerate_all_eligible_denominators(self):
        choices=[(n,a) for n in range(1,6) for a in range(1,n+1)]
        for h,l,c in itertools.product(choices,choices,[0,1,39,40,41,62,63,75,80,99,100]):
            n,a=h;m,b=l
            gap=[F(a,u)-F(b,v) for u in range(a,n+1) for v in range(b,m+1) if 100*u>=c*n and 100*v>=c*m]
            self.assertEqual(limits(h,l,c)[:2],(min(gap),max(gap)))
        for c in [-2,101]:
            with self.assertRaises(ValueError):limits((1,1),(2,1),c)
    def test_assignment_all_allocations(self):
        def splits(t):return [(i,j) for i in range(t+1) for j in range(t-i+1)]
        for p,q in itertools.product(range(5),repeat=2):
            g=[F(5+x,8+x+y)-F(2+z,7+w+z) for (x,z),(y,w) in itertools.product(splits(p),splits(q))]
            self.assertEqual(adverse((8,5),(7,2),p,q),(min(g),max(g)))
    def test_floor_independent(self):
        a,*_=load()
        # Strict positivity requires at least floor(b*n/a)+1 opportunities in the lower-rate ward.
        rows=get('pairs.csv')
        self.assertEqual(len(rows),28)
        for (i,n,a,_),(j,m,b,_),r in zip_data(rows):
            if a*m < b*n:n,a,m,b=m,b,n,a
            least=((b*n)//a)*100//m+1
            self.assertEqual(least,int(r['first_strict_floor_pct']))
        self.assertEqual(sum(int(r['first_strict_floor_pct'])<=80 for r in rows),15)
        self.assertEqual(sum(float(r['activation_gap_pp'])<0 for r in rows),5)
        self.assertEqual(sum(float(r['assignment_min_pp'])<=0<=float(r['assignment_max_pp']) for r in rows),2)
    def test_specific_witness_and_totals(self):
        self.assertLess(2285*1650,1351*2831)
        self.assertGreater(2285*1676,1351*2831)
        rates={r['measure']:round(float(r['percent']),1) for r in get('denominators.csv')}
        self.assertEqual([rates[x] for x in ('missing_all','missing_inactive','remaining_assigned')],[23.1,35.1,82.3])
        self.assertEqual(404+186+2750+1669,5009)
    def test_rebuild(self):
        self.assertEqual(len(get('curves.csv')),2828)
        for name,s in build().items():self.assertEqual((D/name).read_bytes(),s.encode())

def zip_data(rows):
    for (h,l),row in zip(itertools.combinations(load()[0],2),rows):
        if [h[0],l[0]]!=[int(row[k+'_income_ward']) for k in ('higher','lower')]: raise ValueError
        yield h,l,row

class Kit(unittest.TestCase):
    def test_first_attempt(self):
        import packet,zipfile
        self.assertEqual(packet.pack(),(D/'Practice.zip').read_bytes())
        with zipfile.ZipFile(D/'Practice.zip') as z:
            self.assertEqual(set(z.namelist()),{'START.md','checks.json','wards.csv','sources.md'})
            self.assertNotIn(b'../',z.read('sources.md'))
            self.assertIsNone(z.testzip())
