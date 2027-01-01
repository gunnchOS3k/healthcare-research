from pathlib import Path
import unittest,hashlib,csv,itertools
from decimal import Decimal
import importlib.util
spec=importlib.util.spec_from_file_location('local_map',Path(__file__).with_name('map.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Trace(unittest.TestCase):
    def test_byte_copy(self):
        for file,content in m.render().items():
            self.assertEqual((m.D/file).read_bytes(),content.encode())
    def test_links(self):
        papers=m.rows(m.C/'inputs/handoff/control/papers_50.csv')
        linked={(r['id'],p) for r in papers for p in r['project_links'].split('|')}
        edges=m.rows(m.D/'edges.csv')
        self.assertEqual(len(edges),174)
        self.assertEqual({(e['candidate'],e['project']) for e in edges},linked)
        cases=m.rows(m.D/'cases.csv')
        self.assertEqual([r['project'] for r in cases],[q['id'] for q in m.rows(m.C/'inputs/handoff/control/projects_120.csv')])
        self.assertEqual(sum(r['uses']=='0' for r in cases),6)
        for e in cases:
            source=m.C/e['file']
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),e['sha256'])
            with source.open(encoding='utf-8-sig') as f:
                table=list(csv.DictReader(f))
            a,b=[table[int(e[k])-2][e['field']] for k in ('row_a','row_b')]
            self.assertEqual((a,b),(e['value_a'],e['value_b']))
            self.assertEqual(Decimal(b)-Decimal(a),Decimal(e['change']))
            self.assertEqual(sum(pid==e['project'] for key,pid in linked),int(e['uses']))
    def test_pairs(self):
        v=m.rows(m.D/'questions.csv')
        self.assertEqual(len(v),50)
        self.assertTrue(all(x['status']=='hold' for x in v))
        self.assertEqual(len({x['distinct_question'] for x in v}),50)
        self.assertEqual(len({x['stop_or_merge'] for x in v}),50)
        pairs=m.rows(m.D/'pairs.csv')
        self.assertEqual(len(pairs),1225)
        for (a,b),r in zip(itertools.combinations(v,2),pairs):
            self.assertEqual((a['candidate'],b['candidate']),(r['a'],r['b']))
            shared=set(a['projects'].split('|'))&set(b['projects'].split('|'))
            self.assertEqual(len(shared),int(r['projects']))
            self.assertEqual(bool(shared),r['a'] in b['overlaps'].split('|'))
