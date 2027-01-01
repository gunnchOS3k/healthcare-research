from pathlib import Path
import csv,io,unittest
import join
class TestIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated=join.make()
        def table(n):return list(csv.DictReader(io.StringIO(cls.generated[n+'.csv'].decode())))
        cls.lines=table('lines');cls.anchors=table('abstracts');cls.matches=table('tables')
    def test_bytes(self):
        for k,x in self.generated.items():self.assertEqual(x,(join.D/k).read_bytes())
    def test_frozen(self):
        self.assertEqual(len(self.lines),490)
        self.assertEqual(len({(r['document'],r['line']) for r in self.lines}),490)
        for r in self.lines:self.assertEqual(join.digest(join.D/r['original']),r['sha256'])
        self.assertEqual({r['human'] for r in self.lines},{'open'})
    def test_grid(self):
        self.assertEqual(len(self.matches),554)
        self.assertEqual(len({(r['document'],r['line']) for r in self.matches}),131)
        self.assertEqual([int(x['prior_line']) for x in self.matches],list(range(2,556)))
        self.assertTrue(all((join.D/r['review']).exists() and (join.R/r['original']).exists() for r in self.matches))
    def test_routing(self):
        self.assertEqual(len({r['project'] for r in self.lines}),18)
        self.assertEqual(sum(r['detail_entries']==r['earlier_checks']=='0' for r in self.lines),88)
        self.assertEqual(sum(bool(x['flag']) for x in self.lines),4)
    def test_reference_headers(self):
        self.assertEqual(sum(x['category']=='references' for x in self.lines),56)
        self.assertEqual([(x['document'],int(x['line'])) for x in self.lines if x['original_category']!=x['category']],[('D02',i) for i in range(76,81)])
    def test_abstract(self):
        self.assertEqual(len(self.anchors),18)
        for r in self.anchors:
            n=int(r['character'])-1
            s=(join.R/'projects'/r['project']/(r['draft']+'.md')).read_text().splitlines()[int(r['result_line'])-1]
            self.assertEqual(s[n:n+len(r['token'])],r['token'])
            self.assertEqual(r['prior_line']==r['result_line'],r['draft']!='QI01')
            self.assertTrue((join.D/r['linked_review']).exists())
    def test_target_and_outcome(self):
        q,=[a for a in self.anchors if a['draft']=='QI01']
        self.assertEqual((q['prior_line'],q['result_line'],q['character']),('11','13','47'))
        self.assertEqual({r['candidate'] for r in self.lines if r['document']=='QI01'},{'G20'})
    def test_rounding(self):
        p=join.read('ledger_finance/results/precision.csv')
        self.assertEqual([v['cents'] for v in p],['12248.48','12248.49'])
        self.assertEqual({x['inventory_line'] for x in p},{'111'})
    def test_version_and_line(self):
        for x in join.read('tables/numeric.csv'):
            self.assertEqual(x['source_sha256'],join.digest(join.R/x['source']))
            self.assertEqual(x['md_sha256'],join.digest(join.R/'projects'/x['project']/(x['document']+'.md')))

class SupplementLinks(unittest.TestCase):
    def test_frozen_bridge(self):
        a=join.read('numeric_review/lines.csv')
        follow=join.read('numeric_review/added.csv')
        missing=[q for q in a if q['earlier_checks']==q['detail_entries']=='0']
        self.assertEqual([r['inventory'] for r in missing],[r['inventory'] for r in follow])
        self.assertEqual(len(follow),88)
        for x in follow:
            self.assertEqual(x['human'],'open')
            self.assertGreater(int(x['spans']),0)
            self.assertTrue((join.D/x['source']).is_file())
    def test_scoped_notes(self):
        import json
        page=(join.D/'index.html').read_text()
        data=json.JSONDecoder().raw_decode(page.split('const data=',1)[1])[0]
        self.assertEqual(len(data),490)
        self.assertTrue(all(x['detail'] or x['prior'] or x['extra'] for x in data))
        notes={x['r']['inventory']:x['extra'] for x in data if x['extra']}
        self.assertEqual(len(notes),133)
        self.assertEqual(sum(len(x['spans']) for x in notes.values()),488)
        self.assertIn('device second',notes[126]['finding'])
        self.assertEqual([(a['role'],a['text']) for a in notes[193]['spans'] if a['result'] in ('disagrees','event needs review')],[('proceedings','2025'),('published','February 2026')])
