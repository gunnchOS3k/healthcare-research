import unittest,csv,hashlib
from collections import Counter
from xml.etree import ElementTree as ET
import extract as ex,locate as z

D=ex.D
class IdentifierAudit(unittest.TestCase):
    def test_locked(self):
        for name,text in z.product().items():
            self.assertEqual(text,(D/name).read_text())
        for row in (D/'snapshot.sha256').read_text().splitlines():
            digest,f=row.split('  ')
            self.assertEqual(hashlib.sha256((D/f).read_bytes()).hexdigest(),digest)
    def test_queries(self):
        self.assertEqual(len(ex.pids()),32)
        self.assertEqual(ex.sources(),{r['filename']:r['source'] for r in z.read(D/'requests.csv')})
        pub=z.read(D/'snapshot.csv')
        self.assertEqual(len(pub),35)
        self.assertEqual([r['pmid'] for r in pub if r['provider']=='PubMed'],ex.pids())
        self.assertEqual([r['doi'] for r in pub if r['provider']=='Crossref'],list(ex.DOIS.values()))
    def test_locations(self):
        base={x['inventory']:x for x in z.read(z.V/'numeric_review/lines.csv')}
        lines=z.read(D/'lines.csv')
        self.assertEqual(len(lines),75)
        self.assertEqual(Counter(x['category'] for x in lines if x['prior_detail']=='0'),{'references':22,'heading':8})
        found={}
        for x in z.read(D/'expressions.csv'):
            key=x['inventory'];a=base[key]
            t=(z.V/'numeric_review'/a['original']).read_text().splitlines()[int(x['line'])-1]
            u,v=int(x['first'])-1,int(x['last'])
            self.assertEqual(t[u:v],x['expression'])
            self.assertTrue(any(q.isdigit() for q in x['expression']))
            seen=found.setdefault(key,set())
            self.assertFalse(seen & set(range(u,v)))
            seen.update(range(u,v))
        self.assertEqual(set(found),{x['inventory'] for x in lines})
        for i,spans in found.items():
            a=base[i]
            t=(z.V/'numeric_review'/a['original']).read_text().splitlines()[int(a['line'])-1]
            self.assertFalse(''.join(q for n,q in enumerate(t) if q.isdigit() and n not in spans))
    def test_event(self):
        a=z.read(D/'expressions.csv')
        self.assertEqual(Counter(x['comparison'] for x in a),{'context only':137,'agrees':166,'disagrees':1,'event needs review':1})
        self.assertEqual([(x['inventory'],x['value'],x['indexed']) for x in a if x['comparison'] in ('disagrees','event needs review')],
                         [('193','2025','2024'),('193','February 2026','2025-05-22 electronic')])
        self.assertEqual([x['indexed'] for x in a if x['role']=='online'],['2019'])
        self.assertEqual(sum(x['role']=='pages' for x in a),22)
        self.assertTrue(all(x['human']=='open' for x in a))
        self.assertEqual([x['value'] for x in a if x['role']=='component handoff'],['G20'])
    def test_wrong_record(self):
        record=dict(pmid='3',doi='10.5/a')
        registry=dict(key='local',pmid='3',doi='10.5/A')
        self.assertEqual(z.source([record],registry),record)
        with self.assertRaises(ValueError):z.source([record,record],registry)
        with self.assertRaises(ValueError):z.source([record],dict(registry,pmid='5'))
        with self.assertRaises(ValueError):z.source([record],dict(registry,doi='10.5/b'))
    def test_isolate_citing_record(self):
        x=ET.fromstring("""<PubmedArticle><MedlineCitation><PMID>3</PMID><Article><Journal><JournalIssue><PubDate><Year>2001</Year></PubDate></JournalIssue></Journal>
        <ELocationID EIdType="pii">123</ELocationID></Article></MedlineCitation><PubmedData>
        <ArticleIdList><ArticleId IdType="pubmed">3</ArticleId></ArticleIdList>
        <ReferenceList><Reference><ArticleIdList><ArticleId IdType="doi">10.5/b</ArticleId></ArticleIdList></Reference></ReferenceList>
        </PubmedData></PubmedArticle>""")
        r=ex.pubmed(x)
        self.assertEqual((r['doi'],r['location']),('','123'))
        x.find('MedlineCitation/PMID').text='4'
        with self.assertRaises(ValueError):ex.pubmed(x)
    def test_page_range(self):
        for p,x in [('917-22','917–922'),('155-8','155–158'),('7-16','7–16'),('e44061','e44061')]:
            self.assertEqual(z.expand(p),x)
        with self.assertRaises(ValueError):z.expand('399-11')
    def test_ambiguity(self):
        self.assertEqual(z.compare('year','2019',dict(issue_year='2020',electronic='2019-11-03'))[1],'disagrees')
        self.assertEqual(z.compare('online','2019',dict(issue_year='2020',electronic='2019-11-03'))[1],'agrees')
        with self.assertRaises(ValueError):list(z.mark('1. 2021 5',['year'],'1'))
    def test_different_views(self):
        views=z.read(D/'date_views.csv')
        self.assertEqual({(x['pmid'],x['pmcid'],x['pages'],x['human']) for x in views},{('41726443','PMC12919617','919-928','open')})
        self.assertTrue((D/views[0]['source']).is_file())
        self.assertEqual([x['volume_or_collection'] for x in views],['2025','2025','2024','2024'])
        self.assertEqual([x['article_date'][:7] for x in views],['2026-02','2026-02','2025-05','2025-05'])
        self.assertIn('cached',views[1]['method'])
