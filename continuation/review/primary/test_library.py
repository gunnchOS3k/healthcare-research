from pathlib import Path
import unittest,json,re,collections,csv
import library as m
D=Path(__file__).resolve().parent
def get(name):return json.loads((D/name).read_text())
class Leads(unittest.TestCase):
    def test_regeneration(self):
        for file,data in m.build().items():self.assertEqual((D/file).read_bytes(),data.encode())
    def test_reader(self):
        import reader
        text=reader.build()
        self.assertEqual(text,(D/'index.html').read_text())
        for depth,n in [('Article sections',4),('Title or abstract',45),('Record only',1)]:
            self.assertEqual(text.count('"depth":"'+depth+'"'),n)
    def test_identity(self):
        base=get('map.json');retry=get('retry.json');fresh=get('refresh.json')
        ids={r['id']:r['selected_lead_pmid'] for r in m.csvread(D.parent/'papers.csv')}
        self.assertEqual(set(retry),{k for k,v in base.items() if v.get('url') and v['status']!='mapped'})
        self.assertEqual(len(set(ids.values())),50)
        self.assertEqual(ids,{k:v['pmid'] for k,v in fresh.items()})
        self.assertEqual({k for k,v in fresh.items() if not v['length']},{'E03'})
        self.assertEqual({k for k,v in fresh.items() if v['linked_notice']},{'E03'})
        self.assertTrue(all(v['same_doi'] and v['same_title'] and v['same_abstract'] for v in fresh.values()))
    def test_section_locations(self):
        records={**get('map.json'),**get('retry.json')}
        self.assertEqual(collections.Counter(v['status'] for v in records.values()),{'no PMC id':23,'not flagged open':3,'mapped':23,'fetch failed 56':1})
        for k,v in records.items():
            if v['status']!='mapped':
                self.assertNotIn('sections',v);continue
            self.assertEqual(v['pmid'],v['xml_ids']['pmid'])
            self.assertEqual(v['doi'].lower(),v['xml_ids']['doi'].lower())
            self.assertEqual(v['pmc'][3:],v['xml_ids'].get('pmcid',v['xml_ids'].get('pmc','')).replace('PMC',''))
            self.assertRegex(v['sha256'],'^[a-f0-9]{64}$')
            for i,(j,identifier,title,n,digest) in enumerate(v['sections'],1):
                self.assertEqual(i,j);self.assertGreaterEqual(n,0);self.assertRegex(digest,'^[a-f0-9]{64}$')
        self.assertEqual(sum(len(v.get('sections',[])) for v in records.values()),621)
    def test_coverage(self):
        bib=(D/'leads.bib').read_text()
        text='\n'.join((D/n).read_text() for n in ('comparisons.md','contrasts.md'))
        for r in m.csvread(D/'register.csv'):
            self.assertEqual(bib.count('lead'+r['candidate']+'pm'+r['pmid']+','),1)
            self.assertEqual(text.count('## '+r['candidate']+' · '),1)
            self.assertIn('https://pubmed.ncbi.nlm.nih.gov/'+r['pmid']+'/',bib)
        self.assertEqual(bib.count('{'),bib.count('}'))
        self.assertEqual(bib.count('excluded, wrong question'),1)
