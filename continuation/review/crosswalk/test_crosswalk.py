import unittest,zipfile,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from itertools import permutations
from collections import defaultdict
import run as m,resources
def data(key):return m.read(m.D/'results'/(key+'.csv'))
class Checks(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'results';m.build(out)
            def files(d):return {p.name:p.read_bytes() for p in d.iterdir()}
            self.assertEqual(files(out),files(m.D/'results'))
        self.assertEqual([int(r['matched']) for r in data('controls')],[16,18,12])
    def test_sources(self):
        sites={'VA':({'route':{'V1','V2'},'fallback':{'V1'},'organizer':{'V3'}},{'review':{'V3'}},{'funding':{'V4'}}),
               'Helsinki':({'route':{'H1'},'fallback':{'H1'}},{},{'organizer':{'H2'},'review':{'H3'},'funding':{'H4'}})}
        rows=data('GH-01');detail=iter(data('support'))
        self.assertEqual(len(rows),33)
        for row in rows:
            n=1+['strict','process','broad'].index(row['gate'])
            supported=[]
            for field in m.SCOPE:
                r=next(detail);flags=[]
                for site,lists in sites.items():
                    ids=set().union(*(v.get(field,set()) for v in lists[:n]))
                    ids=ids-{row['omit']} if row['omit']!=site else set()
                    self.assertEqual(set(r[site].split()),ids);flags.append(bool(ids))
                supported.append(sum(flags))
                self.assertEqual(r['weaker'],str(int(all(flags) and field not in ['route','fallback'])))
            self.assertEqual([int(row[k]) for k in ('paired','one_side')],[supported.count(2),supported.count(1)])
        self.assertFalse(list(detail))
    def test_orders(self):
        orders=data('settlements');self.assertEqual(len(orders),5400)
        lookup=dict(a=40,b=-20,c=120,d=0,e=-35)
        table=defaultdict(dict)
        for r in orders:
            q=tuple(int(r[k]) for k in ['share','cap','size'])
            share,cap,size=q
            held=0;payer=0
            for i,v in enumerate(r['order'],1):
                held+=lookup[v]
                if i%size==0 or i==5:
                    payer+=max(0,min(cap,held*share/100));held=0
            self.assertEqual([float(r[k]) for k in ['extra','net_cost']],[payer,105-payer])
            table[q][r['order']]=payer
        self.assertEqual(len(table),45)
        for r in data('GH-02'):
            group=table[tuple(int(r[k]) for k in ['share','cap','size'])]
            self.assertEqual(set(group),{''.join(x) for x in permutations('abcde')})
            lo,hi=min(group.values()),max(group.values())
            self.assertEqual([float(r[k]) for k in ['min_extra','max_extra','spread','distinct']],[lo,hi,hi-lo,len(set(group.values()))])
            self.assertEqual((group[r['low_example']],group[r['high_example']]),(lo,hi))
    def test_hold_masks(self):
        rows=data('GH-03');trace=iter(data('indicators'))
        self.assertEqual(len(rows),80)
        for r in rows:
            checks=set(r['checks'].split('+'))
            expected={f'test-{letter}' for letter,field in zip('abcd',['year','action','frame','pass']) if field not in checks}
            if r['unknown'] in checks:expected=set()
            self.assertEqual(int(r['admitted']),len(expected))
            self.assertEqual(int(r['mismatch']),len(expected-{'test-d'}))
            self.assertEqual(int(r['documented']),int('test-d' in expected and r['unknown']=='none'))
            entries=[next(trace) for _ in range(6)]
            self.assertEqual({x['id'] for x in entries if x['admitted']=='1'},expected)
            self.assertEqual({x['id'] for x in entries if x['missing']=='1'},{'CA-public','test-e'})
        self.assertFalse(list(trace))
    def test_counterexample(self):
        source=m.source(3)
        source.append(dict(source[-2],id='challenge',boundary='outside-practice'))
        _,tests=m.screens(source)
        hits={r['checks']:r['admitted'] for r in tests if r['id']=='challenge' and r['unknown']=='none'}
        self.assertEqual((hits['year+action+frame'],hits['year+action+frame+boundary']),(1,0))
    def test_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            z=Path(tmp)/'blind.zip';resources.kit(z)
            self.assertEqual(z.read_bytes(),(m.D/'Practice.zip').read_bytes())
            with zipfile.ZipFile(z) as a:
                self.assertEqual(set(a.namelist()),set('scope.csv routes.csv claims.csv indicators.csv learn.md design.md'.split()))
                self.assertTrue(all(b'](' not in a.read(n) for n in a.namelist()))
        chart=resources.chart();ET.fromstring(chart)
        self.assertEqual(chart,(m.D/'comparison.svg').read_text())
    def test_invalid(self):
        for arg in [('ac',1,50,0),('ab',0,50,0),('ab',1,150,10),('ab',1,10,-2)]:
            with self.assertRaises(ValueError):m.payment(dict(a=2,b=3),*arg)
