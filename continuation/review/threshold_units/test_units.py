import unittest,itertools,json
from fractions import Fraction
import audit as a
class TestUnits(unittest.TestCase):
    def test_rebuild(self):
        for path,data in a.build().items():self.assertEqual((a.D/path).read_bytes(),data)
    def test_pair_count(self):
        for raw,r in zip(a.load('times.csv'),a.load('weekly.csv')):
            v=[0]+list(map(int,list(raw.values())[1:]))
            grid={t:sum(abs(x-y)>t for x in v for y in v)//2 for t in [420,560]}
            self.assertEqual([grid[420],grid[560]],[int(r['offset_above_420']),int(r['offset_above_560'])])
            self.assertEqual(len(list(itertools.combinations(v,2))),21)
        self.assertEqual(sum(int(x['additional']) for x in a.load('weekly.csv')),11)
        self.assertEqual(sum(int(x['above_560']) for x in a.load('weekly.csv')),12)
        self.assertEqual(len(a.load('sensitive.csv')),12)
    def test_closure(self):
        only,=a.load('cycles.csv')
        self.assertEqual((only['row'],only['column']),('CR','RN'))
        self.assertEqual(int(only['residual']),353-(479+56))
        self.assertEqual(a.flags(-535),(1,0));self.assertEqual(a.flags(353),(0,0))
    def test_boundary(self):
        self.assertEqual(a.flags(-420),(0,0));self.assertEqual(a.flags(560),(1,0))
        self.assertEqual(a.flags(561),(1,1))
    def test_change_does_not_pass(self):
        table=json.loads((a.D/'table_check.json').read_text())
        table[2]['exception'][0][3]=353
        with self.assertRaises(ValueError):a.work(a.load('times.csv'),table)
        inputs=a.load('sites.csv')
        next(x for x in inputs if x['measure']=='low_closed')['value']='59'
        with self.assertRaises(ValueError):a.sites(inputs)
    def test_site_limits(self):
        for r in a.load('facilities.csv'):
            n=int(r['selected'])
            self.assertEqual(int(r['minimum_new']),min(new for new in range(90) if 0<=n-new<=188))
            self.assertEqual(int(r['remaining_at_stated_limit']),277-n)
            self.assertEqual(int(r['remaining_at_published_total']),279-n)
        self.assertEqual(188+44-9,223)
        self.assertEqual(188+38-58,168)
        self.assertEqual(188+50,238)
    def test_rounded_times(self):
        a1,b,c=a.load('travel.csv')
        self.assertEqual((a1['facilities'],a1['distance_km']),(b['facilities'],b['distance_km']))
        self.assertNotEqual(c['facilities'],a1['facilities'])
        self.assertEqual([r['within_desirable_time'] for r in (a1,b,c)],['1','0','1'])
        self.assertEqual(Fraction(b['median_minutes'])-Fraction(a1['median_minutes']),Fraction('17.4'))
    def test_demand(self):
        for r in a.load('scenarios.csv'):
            self.assertEqual(Fraction(r['daily_if_proportional'])/60294,1+Fraction(r['percent'])/100)
if __name__=='__main__':unittest.main()
