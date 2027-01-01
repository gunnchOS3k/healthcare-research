import csv,io,zipfile,unittest
from decimal import Decimal as N
from fractions import Fraction as F
import package
class Panel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(package.D/'Board-corrections.zip') as z:
            cls.names=set(z.namelist())
            cls.data={k:list(csv.DictReader(io.StringIO(z.read(k).decode()))) for k in cls.names if k.endswith('.csv')}
    def test_packet(self):
        for k,x in package.build().items():self.assertEqual((package.D/k).read_bytes(),x)
        self.assertEqual(self.names,{'brief.md','reach.csv','roster.csv','forecast.csv','payments.csv','decision.csv'})
        for r in self.data['decision.csv']:self.assertFalse(any(x for k,x in r.items() if k!='assignment'))
    def test_cash(self):
        for rule,low,month,margin,close in [('visit',16225,3,6000,20600),('linked','-9703.80',4,'10131.20','-3894.40')]:
            cash=N(30000);earned=N(0);b=[]
            for r in self.data['payments.csv']:
                if r['plan']!=rule:continue
                self.assertNotIn('closing',r)
                earned+=N(r['net_earned']);cash+=N(r['ordinary_paid'])+N(r['adj_paid'])-N(r['cost'])
                self.assertEqual(cash+N(r['pending']),30000+earned)
                b.append(cash)
            self.assertEqual(len(b),16)
            self.assertEqual((min(b),b.index(min(b))+1,b[11],earned,b[-1]),(N(low),month,N(close),N(margin),30000+N(margin)))
        self.assertEqual(min(b)+9000,N('-703.80'))
    def test_shared(self):
        x={r['plan']:(int(r['added_no_vehicle']),int(r['cost_usd'])) for r in self.data['reach.csv']}
        (a,c),(b,d),(u,p)=[x[k] for k in ('B+C','A+C','A+B+C')]
        self.assertEqual((a+b-u,u-b,u-a,b-a),(2070,2594,3538,944))
        self.assertTrue(c<=80000<d<=90000<p)
        self.assertEqual(p-90000,40000)
    def test_score(self):
        def gap(w):
            loss={r['model']:(w*int(r['deficit84'])+int(r['excess84']))/F(84*int(r['n'])) for r in self.data['forecast.csv']}
            return loss['neighbors3']-loss['weekday4']
        self.assertLess(gap(1),0);self.assertLess(gap(F(3,2)),0)
        self.assertEqual(gap(F(925,501)),0);self.assertGreater(gap(2),0)
    def test_roles(self):
        q={(r['roster'],r['role']):r for r in self.data['roster.csv']}
        def change(s,r,k='mean_wait_min'):return round(N(q[s,r][k])-N(q['middle',r][k]),2)
        self.assertEqual([change('PCT focus',r) for r in ['RN','PCT','both']],list(map(N,['12.51','-11.48','-1.45'])))
        self.assertEqual(change('PCT focus','both','overtime_usd'),-30)
        self.assertTrue(all(change('late',role)<0 for role in ['RN','PCT']))
