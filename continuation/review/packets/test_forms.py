from pathlib import Path
import unittest,hashlib,csv,re
from collections import Counter
import make as m
class Forms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output=m.generate()
        cls.register=m.rows('review/packets/index.csv')
    def test_rebuild(self):
        self.assertEqual(len(self.output),53)
        for p,v in self.output.items():
            self.assertEqual((m.D/p).read_bytes(),v.encode())
    def test_locations(self):
        qty=0
        for file,v in self.output.items():
            if not file.endswith('.md'):continue
            for link in re.findall(r'\]\(([^)]+)\)',v):
                p=((m.D/file).parent/link).resolve()
                self.assertTrue(p.is_file() and p.is_relative_to(m.C),link)
                qty+=1
        self.assertGreater(qty,500)
    def test_history(self):
        self.assertEqual(len(self.register),50)
        self.assertEqual(Counter(x['history'] for x in self.register),{'standalone':17,'no_text':32,'component_only':1})
        self.assertEqual({x['status'] for x in self.register},{'unreviewed'})
        self.assertEqual({x['release'] for x in self.register},{'unauthorized'})
        for p in self.register:
            text=self.output[p['worksheet']]
            self.assertIn('Jordan A. McGee followed by Edmund Gunn, Jr.',text)
            self.assertEqual('QI01 component only.' in text,p['candidate']=='G20')
            self.assertIn('G15 remains unauthorized',text)
            self.assertIn('G14 remains unverified',text)
        self.assertIn('excluded, wrong question',self.output['forms/G20.md'])
        self.assertIn('no abstract in first screen',self.output['forms/E03.md'])
        for k in ['D01','F04','G17']:self.assertIn('Only the broader session record',self.output[f'forms/{k}.md'])
    def test_digests(self):
        a=m.rows('review/packets/sources.csv')
        self.assertEqual(len(a),1231)
        self.assertEqual(len({r['file'] for r in a}),384)
        self.assertEqual(len({(r['candidate'],r['file']) for r in a}),len(a))
        c=Counter(r['candidate'] for r in a)
        for row in self.register:self.assertEqual(int(row['source_count']),c[row['candidate']])
        for r in a:
            self.assertEqual(r['revision'],m.REV)
            b=(m.C/r['file']).read_bytes()
            self.assertEqual(len(b),int(r['bytes']))
            self.assertEqual(hashlib.sha256(b).hexdigest(),r['sha256'])
    def test_coverage(self):
        pairs=[(r['candidate'],p) for r in self.register for p in r['projects'].split('|')]
        self.assertEqual(len(pairs),174)
        self.assertEqual(len({p for k,p in pairs}),114)
        cases=m.rows('inputs/handoff/control/projects_120.csv')
        reverse={(k,r['id']) for r in cases for k in r['related_paper_ids'].split('|') if k!='Standalone portfolio'}
        self.assertEqual(reverse,set(pairs))
        for k,p in pairs:self.assertIn('### '+p+' ·',self.output['forms/'+k+'.md'])
    def test_tampered(self):
        e=m.rows('review/decisions/edges.csv')[0]
        for field,value in [('row_a',e['row_b']),('row_b','0'),('value_b','changed'),('sha256','0'*64)]:
            with self.assertRaises(ValueError):m.validate_edge(dict(e,**{field:value}))
    def test_status_change(self):
        r=m.rows('review/venue_status.csv')[0]
        for field in ['submitted','accepted','published','indexed','G14','G15','package_prepared','human_review']:
            with self.assertRaises(ValueError):m.guard(dict(r,**{field:'claimed approval'}))
    def test_browser_data(self):
        import base64,json,reader
        page=(m.D/'index.html').read_text()
        self.assertEqual(page,reader.build())
        a=json.JSONDecoder().raw_decode(page.split('const sheets=',1)[1])[0]
        self.assertEqual(len(a),50)
        for r in a:
            self.assertEqual(base64.b64decode(r['encoded']),self.output[r['worksheet']].encode())
            self.assertEqual(r['html'].count('<section>'),5)
            self.assertEqual(r['html'].count('<h3>'),len(r['projects'].split('|')))
            self.assertIn('G15 remains unauthorized',r['html'])
            self.assertNotIn('<script',r['html'])
