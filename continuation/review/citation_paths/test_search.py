"""Offline integrity checks. No retrieval or human assessment."""
import json,csv,io,re,unittest,hashlib
from collections import Counter,defaultdict
from urllib.parse import urlparse,parse_qs
import trace,notices,tight,guide,enrich
from trace import D,read
from collect import ALLOWED,route
class Search(unittest.TestCase):
    def test_offline(self):
        for result in [trace.assemble(),notices.create()]:
            for key,payload in result.items():self.assertEqual((D/key).read_bytes(),payload)
        self.assertEqual(guide.render(),(D/'guide.md').read_bytes())
    def test_exact_routes(self):
        seen=set();unmatched=0;counts=Counter()
        for file in sorted((D/'observations').glob('*.json')):
            body=json.loads(file.read_text())
            self.assertEqual(body['code'],'200')
            self.assertEqual(body['hits'],len(body['records']))
            parts=urlparse(body['url'])
            self.assertEqual((parts.scheme,parts.hostname),('https','www.ebi.ac.uk'))
            med,uid,kind=parts.path.split('/')[-3:]
            self.assertEqual(med,'MED');seen.add((uid,kind))
            for x in body['records']:
                if not x.get('id') or not x.get('source'):unmatched+=1
                else:counts[(x['source'],x['id'])]+=1
        self.assertEqual(seen,{(k,v) for k in ALLOWED for v in ['references','citations']})
        self.assertEqual(unmatched,206)
        self.assertEqual(sum(s=='MED' for s,k in counts),1445)
        self.assertEqual(sum(counts.values()),1472)
        self.assertEqual(sum(n>1 for n in counts.values()),20)
        self.assertEqual(sum(int(x['distinct_candidates'])>1 for x in read(D/'repeated.csv')),19)
    def test_reject_route(self):
        for fake,k in [('0','reference'),('18387699','references'),('18387699?q=1','citation')]:
            with self.assertRaises(ValueError):route(fake,k)
    def test_identifiers(self):
        self.assertEqual(trace.identity({'source':'MED','id':'3','match':'N'}),'')
        self.assertEqual(trace.identity({'source':'MED','id':'abc'}),'')
        self.assertNotEqual(trace.identity({'source':'PPR','id':'7'}),trace.identity({'source':'MED','id':'7'}))
        self.assertEqual(trace.identity({'source':'MED'}),'')
    def test_phrases(self):
        self.assertEqual(len(tight.revised()),12)
        for r in tight.topics():
            data=json.loads(tight.file_for(r['id']).read_text())
            query=parse_qs(urlparse(data['url']).query)['query'][0]
            groups=re.findall(r'\(([^()]+)\)',query)
            self.assertEqual(len(groups),3)
            for actual,field in zip(groups,['first','second','third']):
                self.assertEqual(actual.replace('TITLE_ABS:',''),r[field])
                for term in actual.split(' OR '):
                    if ' ' in term:self.assertRegex(term,r'^TITLE_ABS:"[^"]+"$')
        a=read(D/'topic_pages.csv')
        self.assertEqual(sum(int(x['returned']) for x in a),189)
        self.assertEqual(len(a),16)
        for x in a:self.assertEqual(int(x['common'])+int(x['added']),int(x['returned']))
    def test_batch_ids(self):
        found=set()
        for p in (D/'metadata').glob('batch*.json'):
            result=json.loads(p.read_text())
            expected=re.findall('EXT_ID:([0-9]+)',parse_qs(urlparse(result['url']).query)['query'][0])
            actual=[z['pmid'] for z in result['records']]
            self.assertCountEqual(actual,expected);self.assertFalse(found.intersection(actual))
            self.assertFalse(any('abstractText' in r for r in result['records']))
            found.update(actual)
        self.assertEqual(len(found),1681)
        self.assertTrue(ALLOWED<=found)
        self.assertEqual(len(read(D/'metadata_check.csv')),1762)
    def test_control_events(self):
        check={x['pmid']:x for x in read(D/'metadata_check.csv')}
        self.assertTrue(check['31593271']['signal'].startswith('trace'))
        self.assertTrue(check['28300782']['signal'].startswith('inspect'))
        self.assertEqual(check['36821535']['signal'],'exclude pending integrity review')
        self.assertIn('Retraction in',check['36821535']['relations'])
        bad={k for k,x in check.items() if x['signal'].startswith('exclude')}
        self.assertEqual(len(bad),13)
        self.assertFalse(bad&{x['pmid'] for x in read(D/'priority.csv')})
        self.assertFalse(bad&ALLOWED)
        self.assertEqual({x['pmid'] for x in read(D/'priority.csv') if 'Erratum in' in x['relations']},{'17391809','22854376','41713854','42082412'})
    def test_empty_and_duplicates(self):
        q=read(D/'priority.csv')
        self.assertEqual(len({x['pmid'] for x in q}),142)
        self.assertEqual(len(q),143)
        self.assertEqual(len({x['candidate'] for x in q}),47)
        self.assertEqual({x['candidate'] for x in read(D/'candidates.csv') if not int(x['to_read'])},{'B05','G03','C04'})
        self.assertEqual(Counter(x['path'] for x in q),{'separate':35,'citation':20,'reference':88})
        self.assertTrue(all(q0['state']=='unassessed' for q0 in q))
        self.assertTrue(all((D.parent/('reading_'+k.lower())/'README.md').is_file() for k in [x['candidate'] for x in read(D/'candidates.csv')]))
    def test_terms_and_selection(self):
        self.assertEqual(trace.matches('DAILY staffING: shared-savings',['staff','shared savings','doctor','ward']),[1,2])
        rows=[dict(seed='5',linked='MED/'+str(i),position=j,year='2023',title='example',groups=v,notice_check=int(i==7))
              for j,(i,v) in enumerate([(3,2),(5,4),(6,1),(7,4),(3,3),(8,4),(4,2),(9,2)])]
        self.assertEqual([x['linked'] for x in trace.take(rows)],['MED/8','MED/3','MED/4'])
    def test_source_ids(self):
        links=read(D/'metadata_check.csv')
        watch={r['pmid']:r for r in links}
        for x in read(D/'priority.csv'):
            a=watch[x['pmid']]
            self.assertIn(x['candidate'],a['priority_for'].split())
            self.assertEqual(x['doi'],a['doi'])
            self.assertEqual(trace.words(a['title']),trace.words(x['title']))
if __name__=='__main__':unittest.main()
