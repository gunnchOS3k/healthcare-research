import unittest
import inspect_inputs as s
class Test(unittest.TestCase):
    def test_original(self):
        for name,rows in s.build().items():self.assertEqual(s.output(rows),(s.D/name).read_bytes())
    def test_holds(self):
        names=s.build()['routes.csv'][1:]
        self.assertEqual((6,3,3,60,13,12,62),(len(names),sum(a[1]=='primary' for a in names),sum(a[3]!='none' for a in names),*(sum(x[i] for x in names) for i in [5,6,7,8])))
        self.assertTrue(all(a[-1]=='hold' for a in names))
    def test_ambiguous(self):
        d=s.read(s.C/'ergonomics/EX-03/inputs/entries.csv')
        for f in ['entry','draw']:
            with self.assertRaisesRegex(ValueError,'repeat'):s.index(d,lambda r:r[f])
        with self.assertRaisesRegex(ValueError,'repeat'):s.index(d,lambda r:(r['month'],r['draw']))
    def test_ledgers(self):
        a=s.month(s.read(s.C.parent/'projects/VC-01/months.csv'))
        b=s.month(s.read(s.C/'revenue/VC-02/inputs/network.csv'))
        self.assertFalse(set((i,int(r['members'])) for i,r in a.items())&set((i,int(r['members'])) for i,r in b.items()))
        with self.assertRaisesRegex(ValueError,'repeat'):s.month(list(a.values())[:-1]+[a[1]])
    def test_frame(self):
        a=s.read(s.C.parent/'projects/CP-02/tracts.csv')
        r=s.read(s.C/'review/reading_g09/b25044.csv')
        self.assertEqual(s.area(a,r[::-1]),[206,5,0,0])
        with self.assertRaises(ValueError):s.area([row for row in a if int(row['B08201_E001'])],r)
        with self.assertRaises(ValueError):s.area(a,r[1:]+r[-1:])
    def test_checklist(self):
        d=s.C/'transfers/DH-02/inputs'
        a,b=[s.read(d/(x+'.csv')) for x in ['bids','evidence']]
        self.assertEqual(s.procurement(a,b[::-1]),[3,2,2,1])
        with self.assertRaises(ValueError):s.procurement(a,b[1:])
    def test_changed_duplicate(self):
        with self.assertRaisesRegex(ValueError,'budget changed'):s.inspect('A05',{'inputs.json':{},'earlier':{'capital_limit':None}})
