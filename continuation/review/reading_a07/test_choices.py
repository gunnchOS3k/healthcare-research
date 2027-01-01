import hashlib,csv,unittest,tempfile
from pathlib import Path
from fractions import Fraction as F
from zipfile import ZipFile
import choices as c,practice

class Registration(unittest.TestCase):
    def test_input(self):
        for name in ('inputs.sha256','proof.sha256'):
            for line in (c.D/name).read_text().splitlines():
                digest,path=line.split('  ')
                self.assertEqual(hashlib.sha256((c.D/path).read_bytes()).hexdigest(),digest)
        self.assertEqual(26+38+39,103)
    def test_fresh(self):
        with tempfile.TemporaryDirectory() as path:
            d=Path(path)
            c.save(d)
            practice.build(d/'Practice.zip')
            for p in d.iterdir():
                self.assertEqual(p.read_bytes(),(c.D/p.name).read_bytes())
            with ZipFile(d/'Practice.zip') as z:
                self.assertEqual(z.namelist(),['first.md','worksheet.csv','update.md'])
                rows=list(csv.reader(z.read('worksheet.csv').decode().splitlines()))
                self.assertEqual(len(rows),31)
                self.assertTrue(all(len(r)==10 and not any(r[3:]) for r in rows[1:]))
    def test_closed_form(self):
        outcomes,contracts=c.build()
        self.assertEqual((len(outcomes),len(contracts)),(1260,84))
        for r in outcomes:
            w=F(r['weight'])
            first=5-r['gain']*w
            second=5-4*w
            price=r['deposit']
            linked=r['linked'] and r['offer']=='protect'
            if r['offer']=='protect':a=0
            elif r['offer']=='commit':a=1
            else:a=int(first<0)
            b=int(not linked and r['funded'] and second<0)
            expect=12*w+first*a+second*b+price*(r['offer']=='reserve')
            self.assertEqual((r['loss'],r['first'],r['second']),(expect,a,b))
            self.assertEqual((r['day'],r['evening']),(80-(40-5*a-price*(r['offer']=='reserve'))-(40-5*b),28-(8+a*r['gain'])-(8+4*b)))
            self.assertGreaterEqual(r['regret'],0)
        for r in contracts:
            w=F(r['weight'])
            potential=max(0,4*w-5)
            sacrifice=max(0,5-(0 if r['range']=='wide' else 3)*w)
            # With full information, only a blocked second day can make reserving better than both alternatives.
            plain=potential*(1+r['linked'])
            early=sacrifice
            self.assertEqual((r['protect'],r['commit'],r['reserve']),(plain,early,r['deposit']))
            self.assertEqual(r['minimax'],min(plain,early,r['deposit']))
    def test_change(self):
        _,b=c.build()
        self.assertEqual(sum(x['choose']!=y['choose'] for x,y in zip(b[::2],b[1::2])),28)
        self.assertEqual(sum(x['choose']!=y['choose'] for x,y in zip([r for r in b if not r['linked']],[r for r in b if r['linked']])),3)
        self.assertEqual([sum(r['minimax']>0 for r in b if r['range']==t) for t in c.DOMAINS],[20,4])
    def test_reference(self):
        a,b=c.build()
        subset=[r for r in a if (r['weight'],r['deposit'],r['linked'],r['gain'],r['funded'])==('2',1,1,3,0)]
        self.assertEqual([(r['day'],r['evening'],r['loss']) for r in subset],[(0,12,24),(5,9,23),(6,9,24)])
        self.assertEqual([(r['choose'],r['minimax']) for r in b if (r['weight'],r['deposit'],r['linked'])==('2',1,1)],[('reserve',1),('commit',0)])
