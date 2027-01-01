import power as p
from pathlib import Path
from functools import lru_cache
import hashlib, unittest, tempfile, csv
from itertools import product

@lru_cache(None)
def feasible(ceilings,archive):
    # One digit per service, base seven. After six hours no carry is possible.
    masks=[]
    for x,y,z,w in product(range(2),repeat=4):
        masks.append((x+7*y+49*z+343*w,1000*x+2000*y+archive*z+2000*w))
    reach=1
    for capacity in ceilings:
        new=0
        for shift,need in masks:
            if need<=capacity:new|=reach<<shift
        reach=new
    for_return=[]
    while reach:
        k=(reach&-reach).bit_length()-1
        x,y,z,w=(k//(7**j)%7 for j in range(4))
        for_return.append((x,y,z,w))
        reach&=reach-1
    return for_return

class Power(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=p.read(p.D/'choices.csv')
    def test_hashes(self):
        for name in ('inputs.sha256','proof.sha256'):
            for line in (p.D/name).read_text().splitlines():
                val,path=line.split('  ')
                self.assertEqual(hashlib.sha256((p.D/path).read_bytes()).hexdigest(),val)
    def test_reproduce(self):
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/'choices.csv'
            p.save(f)
            self.assertEqual(f.read_bytes(),(p.D/'choices.csv').read_bytes())
    def test_prior(self):
        base=p.D/'../continuity_costs/results'
        table=p.read(base/'EX-02.csv')
        trace=p.read(base/'continuity.csv')
        count=0
        for r in table:
            if r['charge']!='0' or r['limit']!='4':continue
            m=r['objective']
            key=('path','budget','charge','limit','objective')
            seq=tuple(int(j['mask']) for j in trace if all(j[k]==r[k] for k in key))
            plan=p.choose(p.OFFICE[r['path']],p.watts(0),int(r['budget'])*1000,(0,)*4,m)
            self.assertEqual(plan[1:],(int(r['service_hours']),int(r['total_points']),int(float(r['kWh'])*1000),seq))
            count+=1
        self.assertEqual(count,12)
    def test_all_scores(self):
        self.assertEqual(len(self.rows),768)
        for r in self.rows:
            i=int(r['effect'])//50
            opt=r['option']
            power=4000-500*i*(opt=='archive')
            cap=1000*int(r['budget'])+2000*i*(opt=='energy')
            t=r['temp']
            curve={'25':4000,'40':3700,'65':3000 if r['sheet']=='standard' else 2800}
            limits=(4,3,2,4,5,6) if r['path']=='heat' else (5,6,6,7,6,7)
            indices=('25','40','65','65','40','25') if t=='vary' else (t,)*6
            caps=tuple(min(1000*k,curve[v]+250*i*(opt=='ceiling')) for k,v in zip(limits,indices))
            self.assertEqual((caps,power,cap),(tuple(map(int,r['caps_w'].split())),int(r['archive_w']),int(r['available_wh'])))
            needs=1+(r['floor']=='extended')
            best=None
            for a,b,c,d in feasible(caps,power):
                energy=1000*a+2000*b+power*c+2000*d
                if a*c==0 or min(b,d)<needs or energy>cap:continue
                val=(a+b+c+d,a+3*b+7*c+2*d,-energy)
                best=max(best,val) if best else val
            if not best:
                self.assertEqual((r['feasible'],r['hours'],r['plan']),('0','',''))
                continue
            self.assertEqual(best,(int(r['hours']),int(r['points']),-int(r['used_wh'])))
            seq=list(map(int,r['plan'].split()))
            self.assertEqual(len(seq),6)
            for code,lim in zip(seq,caps):
                self.assertLessEqual(sum(q for bit,q in enumerate([1000,2000,power,2000]) if code>>bit&1),lim)
            a,b,c,d=(sum(x>>j&1 for x in seq) for j in range(4))
            self.assertTrue(min(a,c)>=1 and min(b,d)>=needs)
            self.assertEqual(best,(a+b+c+d,a+3*b+7*c+2*d,-1000*a-2000*(b+d)-power*c))
    def test_nominal(self):
        def key(r):return tuple(r[k] for k in ('path','budget','sheet','floor','effect','option'))
        nominal={key(r):r for r in self.rows if r['temp']=='25'}
        self.assertEqual(len(nominal),192)
        for r in self.rows:
            seq=nominal[key(r)]['plan']
            if not seq:
                self.assertEqual(r['nominal_breaches'],'')
                continue
            fails=0
            for m,cap in zip(map(int,seq.split()),map(int,r['caps_w'].split())):
                use=sum(q for j,q in enumerate([1000,2000,int(r['archive_w']),2000]) if m>>j&1)
                fails+=use>cap
            self.assertEqual(fails,int(r['nominal_breaches']))
        for t,counts in zip(p.TEMPS,[(172,0,0),(64,144,36),(12,172,12),(172,157,157)]):
            z=[x for x in self.rows if x['temp']==t]
            self.assertEqual(tuple(sum(int(r['feasible']) if mode==0 else (int(r['nominal_breaches'] or 0)>0)*(1 if mode==1 else int(r['feasible'])) for r in z) for mode in (0,1,2)),counts)
    def test_primary(self):
        subset=[r for r in self.rows if (r['path'],r['budget'],r['floor'],r['effect'])==('heat','16','extended','100')]
        self.assertEqual([(x['sheet'],x['option'],x['hours']) for x in subset if x['temp']=='65' and x['feasible']=='1'],[('standard','archive','10')])
        self.assertEqual([x['hours'] for x in subset if x['temp']=='40' and x['feasible']=='1'],['10','9','10','9'])
