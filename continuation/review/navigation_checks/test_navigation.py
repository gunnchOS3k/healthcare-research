from contextlib import redirect_stdout
from html.parser import HTMLParser
import io
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from controls import HERE,PREV,FILES,load,replay
from independent import schedules,language,portal,combined,table
from models import support,portable,SLOTS
from run import build


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags=[]
    def handle_starttag(self,tag,attrs):
        self.tags.append((tag,dict(attrs)))


class Case(unittest.TestCase):
    def test_control_match(self):
        log=replay(*load())
        self.assertEqual([sum(r[k] for r in log) for k in ('rows','lab_rows')],[140,132])

    def test_schedules(self):
        self.assertEqual(schedules(load()[0]),48)
        self.assertEqual([int(r['route_hours']) for r in table('repairs')],[26,25,23,23,46,46,43,43])

    def test_guide(self):
        self.assertEqual(language(),216)
        data=load()[1]
        for key,finish,cost in [('Original',1,2),('Step 2',0,3)]:
            r,path=support(data,'arabic',key,2,'run')
            self.assertEqual((r['finished'],r['needed']),(finish,cost))
            self.assertEqual(path[-1]['status'],'assisted' if finish else 'stop')

    def test_portal(self):
        self.assertEqual(portal(),48)
        for t in SLOTS:
            for when in ('review','confirm'):
                r=portable(t,'chosen',when,'recheck',1)
                self.assertNotEqual(r['result'],t)
                self.assertEqual((r['valid'],r['reselections'],r['stale'],r['substituted']),(1,1,0,0))
                self.assertEqual(portable(t,'both',when,'recheck',1)['attempted'],0)

    def test_linked(self):
        self.assertEqual(combined(),128)
        self.assertEqual([r['combinations'] for r in table('linked') if r['rule']=='minimum_wait'
                          and r['hour']=='7' and r['retry']=='1'],['12','8'])

    def test_pages(self):
        for name in ('booking','guide','portal'):
            html=(HERE/'results'/(name+'.html')).read_text()
            page=Page()
            page.feed(html)
            ids=[v['id'] for _,v in page.tags if 'id' in v]
            self.assertEqual(len(ids),len(set(ids)))
            labels={v['for'] for k,v in page.tags if k=='label'}
            for tag,v in page.tags:
                if tag in ('input','select'):
                    self.assertIn(v['id'],labels)
                if tag=='input':
                    self.assertEqual(v['type'],'radio')
            for x in ('fetch(','localStorage','https://','http://','<form'):
                self.assertNotIn(x,html)
            self.assertIn('role="status"',html)
            self.assertIn("default-src 'none'",html)

    def test_invalid(self):
        self.assertRaises(ValueError,portable,'unknown','chosen','review','recheck',1)
        self.assertRaises(ValueError,support,load()[1],'arabic','Step 2',-1,'run')

    def test_archive(self):
        with ZipFile(HERE/'results/practice.zip') as z:
            self.assertEqual({n:z.read(n) for n in z.namelist()},
                             {k+'/'+v+'.csv':(PREV/k/'inputs'/(v+'.csv')).read_bytes() for k,v in FILES.items()})

    def test_byte_identical(self):
        def collect(d):
            return {f.name:f.read_bytes() for f in d.iterdir() if not f.name.startswith('.')}
        with tempfile.TemporaryDirectory(dir=HERE) as d,redirect_stdout(io.StringIO()):
            build(Path(d))
            self.assertEqual(collect(Path(d)),collect(HERE/'results'))
