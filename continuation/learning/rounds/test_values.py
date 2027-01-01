import csv,hashlib,unittest
from pathlib import Path
D=Path(__file__).parent
def data(rel):return list(csv.DictReader((D.parents[1]/'review'/('reading_'+rel)).read_text().splitlines()))
class Workshop(unittest.TestCase):
    def test_material(self):
        for s in (D/'releases.sha256').read_text().splitlines():
            h,p=s.split()
            self.assertEqual(hashlib.sha256((D/p).read_bytes()).hexdigest(),h)
    def test_timing(self):
        r,=[r for r in data('g06/visits.csv') if (r['day'],r['id'],r['reentry'])==('2','38','1')]
        self.assertEqual([r[k] for k in ['wait','bin_approx','lower','upper']],['60','72','58','83'])
    def test_stock(self):
        r=data('g01/release_seasons.csv')[21]
        self.assertEqual([int(r[k]) for k in ['season','carry_AM','carry_PM','daily_AM','daily_PM','daily_pending','daily_returned']],[22,22,4,21,5,4,1])
        self.assertEqual((22+4-2,21+5-2),(24,24))
    def test_portal(self):
        w={r['ward']:r for r in data('g15/wards.csv')}
        self.assertEqual([w[k]['active' if 'active' in w[k] else 'activated'] for k in ('3','8')],['2285','1351'])
        self.assertEqual([round(100*(2285/2831-1351/d),2) for d in (2660,1650,1676)],[29.92,-1.17,.1])
    def test_correction(self):
        t=[list(r.values()) for r in data('g19/results/traces.csv')]
        rec=[r for r in t if r[:6]==['voice','either','both','either','protect','6']]
        self.assertEqual([r[10] for r in rec],['4','5','2','6'])
        self.assertEqual(rec[-1][9],'Inspect|Undo|Set Gold|Review|Save|Finish')
