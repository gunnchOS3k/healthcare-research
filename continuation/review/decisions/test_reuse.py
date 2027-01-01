import csv,io,itertools,hashlib,unittest,zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import map as m
from review.decisions import reuse
D=Path(__file__).resolve().parent
class Checks(unittest.TestCase):
    def test_transport(self):
        u=lambda s:reuse.content(s.encode(),'.csv')
        a=u('id,amt\n01,3\n01,3\n02,\n')
        self.assertEqual(a,u('\ufeff"id",amt\r\n01,"3"\r\n01,3\r\n02,\r\n'))
        for s in ['id,amt\n01,3\n02,\n','id,amt\n01,3\n01,3\n02,0\n','amt,id\n3,01\n3,01\n,02\n','id,amt\n02,\n01,3\n01,3\n','id,amt\n1,3\n01,3\n02,\n','id,amt\n01,3\n01,3 \n02,\n']:
            self.assertNotEqual(a,u(s))
        self.assertNotEqual(u('k\n"a\nb"\n'),u('k\na\nb\n'))
        self.assertNotEqual(reuse.content(b'{"x":1}','.json'),reuse.content(b'{"x": 1}','.json'))
        with self.assertRaises(AssertionError):u('id,amt\n1')
    def test_joins(self):
        owned=defaultdict(set)
        for x in m.rows(D/'edges.csv'):owned[x['project']].add(x['candidate'])
        groups=defaultdict(list)
        assets=m.rows(D/'assets.csv')
        self.assertEqual(len(assets),len(set(v['ref'] for v in assets)))
        self.assertEqual(len({v['project'] for v in assets}),120)
        self.assertEqual(sum(v['kind']=='assignment' for v in assets),170)
        self.assertEqual(sum(v['kind']=='primary' for v in assets),120)
        for row in assets:
            path=m.C/row['file']
            if row['member']:
                with zipfile.ZipFile(path) as z:b=z.read(row['member'])
            else:b=path.read_bytes()
            self.assertEqual(hashlib.sha256(b).hexdigest(),row['bytes_sha'])
            canon=tuple(tuple(r) for r in csv.reader(io.StringIO(b.decode('utf-8-sig'),newline=''))) if (row['member'] or row['file']).endswith('.csv') else b
            groups[bool(row['member']),canon].append(row)
        pairs=m.rows(D/'reuse.csv')
        self.assertEqual(len(pairs),1225)
        queue={(r['a'],r['b']):r for r in pairs}
        evidence=set()
        for same in groups.values():
            for l,r in itertools.permutations(same,2):
                x,y=owned[l['project']],owned[r['project']]
                for a,b in itertools.product(x-y,y-x):
                    if (a,b) in queue:evidence.add((a,b,l['ref'],r['ref']))
        matches=m.rows(D/'matches.csv')
        self.assertEqual(evidence,{(r['a'],r['b'],r['ref_a'],r['ref_b']) for r in matches})
        self.assertEqual(len(evidence),len(matches))
        refs={v['ref']:v for v in assets}
        sets=defaultdict(set)
        for r in matches:
            u,v=[refs[r[k]] for k in ('ref_a','ref_b')]
            self.assertEqual(r['content_sha'],u['content_sha'])
            self.assertEqual(r['content_sha'],v['content_sha'])
            kinds=[r['kind']]
            if u['kind']==v['kind']=='assignment':kinds.append('assignment_only')
            if u['bytes_sha']==v['bytes_sha']:kinds.append('byte_identical')
            for k in kinds:sets[r['a'],r['b'],k].add(r['content_sha'])
        for (a,b),r in queue.items():
            for k in ('input','result','assignment_only','byte_identical'):
                self.assertEqual(len(sets[a,b,k]),int(r[k]))
    def test_followups(self):
        linked={(r['candidate'],r['project']) for r in m.rows(D/'edges.csv')}
        seen=set()
        for r in m.rows(D/'followups.csv'):
            self.assertIn((r['candidate'],r['project']),linked)
            self.assertNotIn(r['lab'],seen);seen.add(r['lab'])
            path=m.C/r['file'];self.assertEqual(r['sha256'],hashlib.sha256(path.read_bytes()).hexdigest())
            items=m.rows(path)
            x,y=[Decimal(items[int(r['row_'+k])-2][r['field']]) for k in ('a','b')]
            self.assertEqual(y-x,Decimal(r['change']))
            for key in ('policy','sources','packet','guide','answers'):self.assertTrue((m.C/r['source']/r[key]).exists())
        self.assertEqual(len(seen),9)
