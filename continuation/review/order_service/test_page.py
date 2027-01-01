import io,zipfile,unittest,re
from model import D,season,rows
import render,kit
class Page(unittest.TestCase):
    def test_render(self):
        data=render.build()
        self.assertEqual((D/'index.html').read_bytes(),data)
        self.assertNotIn(b'/*EMBED*/',data)
        for path in re.findall(r'href="([^"]+)"',data.decode()):self.assertTrue((D/path).is_file(),path)
    def test_exercise(self):
        data=kit.package()
        self.assertEqual((D/'practice.zip').read_bytes(),data)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()),8)
            self.assertEqual(z.read('START.md').count(b'## '),7)
            for p in z.namelist():
                self.assertNotIn(b'../',z.read(p))
                if p.endswith('.csv'):self.assertEqual(len(z.read(p).splitlines()),1)
        self.assertEqual(season([(28,False,True)]*4,420,40,90,'split'),(112,0,0,640,420,1,8,20))
        self.assertEqual(season([(28,False,True)]*4,419,40,90,'split')[1],12)
    def test_report(self):
        text=(D/'README.md').read_text()
        for r in rows(D/'results/scores.csv'):
            if r['family']=='12':
                src,pt=r['policy'].split('-')
                self.assertIn(f"{src.title()} {pt} · {float(r['fill']):.2f}% · {r['pass98']}",text)
        self.assertIn('922 successes',text)
        a=[r for r in rows(D/'results/primary.csv') if r['copy_pct']==r['persist_pct']=='0']
        x,y=[{r['season'] for r in a if r['rule']==t and r['attained']=='1'} for t in ['pooled','both']]
        self.assertEqual(x-y,{'284','661'})
        self.assertEqual([len(x&y),len(y-x),1024-len(x|y)],[847,57,118])
