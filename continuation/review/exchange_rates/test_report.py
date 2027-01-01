import unittest,csv,re
from report import D,rows,screens,screen,outputs
class Comparison(unittest.TestCase):
    def test_transcription(self):
        self.assertEqual([(x['code'],int(x['percent']),int(x['study_n'])) for x in rows()],[('CAN',19,2284),('AUS',34,747),('NZ',75,503),('US',42,1001)])
        old=list(csv.DictReader((D/'../../comparison/GH-03/inputs/indicators.csv').read_text().splitlines()))
        self.assertEqual(old[1]['reported_pct'],'')
        self.assertEqual(old[1]['action'],'mixed')
    def test_definitions(self):
        a,b=rows()[:2]
        for m,keys in screens.items():
            for k in keys:
                for v in ('','other'):
                    self.assertIn(k,screen(a,dict(b,**{k:v}),m)[0])
        self.assertEqual(screen(a,dict(b,percent='0'),'core')[1:],[-19,-19.5,-18.0])
        self.assertEqual(screen(a,dict(b,percent=''),'core')[1:],['','',''])
        for x in ['-1','101','nan']:
            with self.assertRaises(ValueError):screen(a,dict(b,percent=x),'core')
    def test_panel(self):
        files=outputs()
        for p,b in files.items():self.assertEqual((D/p).read_bytes(),b)
        results=list(csv.DictReader(files['screens.csv'].decode().splitlines()))
        self.assertEqual([r['points'] for r in results],['15','56','','15','56','23','','',''])
        for r in results:
            if r['points']:
                self.assertEqual(float(r['rounding_low']),int(r['points'])-1)
                self.assertEqual(float(r['rounding_high']),int(r['points'])+1)
        text=files['index.html'].decode()
        self.assertEqual(re.findall(r'width:(\d+)%"></b>',text),['19','34','75','19','34','75','42','19'])
        self.assertEqual(text.count('No matched value'),4)
        for p in re.findall(r'href="([^"]+)"',text):self.assertTrue((D/p).is_file())
