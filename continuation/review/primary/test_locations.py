from pathlib import Path
from collections import Counter
import csv,re,unittest
import locations

D=Path(__file__).resolve().parent
class LocalSources(unittest.TestCase):
    def test_addresses(self):
        idx=locations.gather()
        self.assertEqual(locations.export(idx).encode(),(D/'locations.csv').read_bytes())
        counts=Counter()
        for key,refs in idx.items():
            folder=D.parent/('reading_'+key.lower())
            names=locations.files(key)
            for doc in names.values():self.assertTrue((folder/doc).is_file())
            for ref in refs:
                t=(folder/ref['note']).read_text().splitlines()[ref['line']-1]
                self.assertIn('['+ref['label']+']('+ref['url']+')',t)
                self.assertTrue(ref['url'].startswith(('https://','http://')))
                self.assertEqual(ref['url'].count('('),ref['url'].count(')'))
                counts[key]+=1
            self.assertEqual(counts[key],sum(len(re.findall(r'\]\(https?://',p.read_text())) for p in folder.glob('*.md')))
        self.assertTrue(any('(18)30342-8/fulltext' in r['url'] for refs in idx.values() for r in refs))
    def test_export_scope(self):
        rows=list(csv.DictReader((D/'locations.csv').read_text().splitlines()))
        keys={r['id'] for r in csv.DictReader((D/'updates.tsv').read_text().splitlines(),delimiter='\t')}
        self.assertEqual({r['candidate'] for r in rows},keys)
        for r in rows:
            self.assertTrue(r['file'].startswith('review/reading_'+r['candidate'].lower()+'/'))
            self.assertTrue((D.parents[1]/r['file']).is_file())
        for test in (['=1','-1','+1','@abc']):
            with self.assertRaises(ValueError):
                locations.export({'A01':[dict(note='sources.md',line=1,label=test,url='https://example.org/')]})
