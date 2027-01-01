from pathlib import Path
import csv,io,re,unittest
import map_sources as m
class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out=m.make()
        cls.links=m.read(m.D/'citations.csv')
        cls.records=m.read(m.D/'sources.csv')
    def test_output(self):
        for file,data in self.out.items():self.assertEqual(data,(m.D/file).read_bytes())
    def test_all_versions(self):
        keys={r['key'] for r in self.records}
        text=(m.R/'registry/library.bib').read_text()
        self.assertEqual(keys,set(re.findall(r'^@\w+[{]([^,]+),',text,re.M)))
        self.assertEqual(len(keys),55)
        self.assertEqual(keys,{r['registry_key'] for r in self.links})
    def test_assessments(self):
        for r in self.records:
            self.assertIn(r['key'],(m.D/r['review']).read_text())
            self.assertEqual(r['decision'],'open')
    def test_sharing(self):
        self.assertEqual(len(set(x['link'].rstrip('/') for x in self.records)),52)
        self.assertEqual(sum(bool(r['same_url_keys']) for r in self.records),6)
        self.assertEqual({x['draft'] for x in self.links if x['registry_key']=='PH01Gaz2024'},{'D01','D02','G09'})
    def test_locations(self):
        self.assertEqual(len({(x['draft'],z) for x in self.links for z in x['cited_lines'].split()}),30)
        self.assertEqual(len({(x['draft'],x['bibliography_line']) for x in self.links}),56)
        for r in self.links:
            self.assertTrue(all(0<int(k)<int(r['bibliography_line']) for k in r['cited_lines'].split()))
    def test_split_reference(self):
        self.assertEqual({x['registry_key'] for x in self.links if x['draft']=='D02' and x['reference']=='3'},{'PH01Summary','PH01B08201'})
    def test_external_version(self):
        pending=[(x['draft'],x['reference']) for x in self.links if 'landing' in x['match']]
        self.assertEqual(pending,[('D02','4')])
    def test_prior_categories(self):
        self.assertEqual({int(r['bibliography_line']) for r in self.links if r['original_category']!='references'},set(range(76,81)))
