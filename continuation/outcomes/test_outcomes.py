from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from xml.etree.ElementTree import parse
from itertools import product
import csv
import run as m


def table(name):
    with (m.HERE/'results'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class Audit(TestCase):
    def test_attrition(self):
        rows=table('attrition')
        for r in rows:
            n=lambda key:int(r[key])
            self.assertEqual(n('eligible'),n('events')+n('clear')+n('unresolved'))
        self.assertEqual([(r['events'],r['unresolved']) for r in rows if r['channel']=='Both'],
                         [('8','20'),('12','10'),('15','7'),('13','2')])

    def test_bad(self):
        with self.assertRaises(ValueError):
            m.collect([dict(invited=20,returned=2,favorable=3)])
        with self.assertRaises(ValueError):
            m.ascertain(dict(screened=3,repeat_rows=0,short_window=1,documented_event=1,confirmed_clear=0,
                             unknown=1,found_clear=1,found_event=1),True)

    def test_lattice(self):
        for phase,bounds in [('Initial',(-14,16)),('Reconciled',(0,9))]:
            gaps=[float(r['gap_pp']) for r in table('assignments') if r['phase']==phase and r['channel']=='Both']
            self.assertEqual((min(gaps),max(gaps)),bounds)
            self.assertIn(0,gaps)
        self.assertAlmostEqual(float(table('HQ-03')[0]['known_gap_pp']),-10/3,6)

    def test_site(self):
        rows={r['setting']:r for r in table('PE-01')}
        self.assertEqual(float(rows['Wave 1 Equal Returns']['gap_pp']),-5)
        self.assertEqual(float(rows['Wave 1 Pooled Returns']['gap_pp']),15)
        self.assertAlmostEqual(float(rows['Wave Both Pooled Returns']['gap_pp']),100*(144/180-170/250))
        # Enumerate each unit's missing answers independently at both endpoints.
        for mode in ('Equal','Pooled'):
            values=[]
            for a,b,c,d in product((0,1),repeat=4):
                x,y,z,w=128+20*a,16+240*b,108+110*c,62+80*d
                values.append(50*(x/160+y/280-z/260-w/180) if mode=='Equal' else 100*(x+y-z-w)/440)
            r=rows['Wave Both '+mode+' Returns']
            self.assertAlmostEqual(min(values),float(r['min_gap_pp']),6)
            self.assertAlmostEqual(max(values),float(r['max_gap_pp']),6)

    def test_recreate(self):
        with TemporaryDirectory() as root:
            out=Path(root)
            m.run(out)
            for p in (m.HERE/'results').iterdir():
                if p.suffix in ('.svg','.csv'):
                    self.assertEqual(p.read_bytes(),(out/p.name).read_bytes())
                if p.suffix=='.svg':
                    self.assertEqual(len(parse(p).findall('.//{*}rect')),51)
            for name,count in [('HQ-03',150),('PE-01',156)]:
                self.assertEqual(len({r['setting'] for r in table(name)}),count)
