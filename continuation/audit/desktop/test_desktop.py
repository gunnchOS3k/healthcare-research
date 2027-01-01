import json,unittest
from reconcile import D,verify
def load():return json.loads((D/'receipt.json').read_text())
class Desktop(unittest.TestCase):
    def test_proof(self):
        d=load()
        self.assertEqual(verify(d),json.loads((D/'results.json').read_text()))
        self.assertEqual(d['RA-02'][0][-16:],[0,0,0,1,0,2,0,0,0,3,0,0,0,1,0,0])
        self.assertEqual(d['VC-01'][0][-5:],[3,50,100,30000,110])
    def test_preserve_warning_and_zero(self):
        r=load();g=r['RA-02'];v=r['VC-01']
        self.assertEqual(g[-7][0],'Input needed')
        self.assertGreater(g[-7][1],g[0][1])
        self.assertEqual(g[-7][10:13],g[0][10:13])
        self.assertEqual(v[-4][0],'Complete')
        for i in range(16):
            for j in (0,1):
                a=23+5*i+j
                self.assertAlmostEqual(v[0][a]-v[-4][a],30000,places=7)
        self.assertEqual(v[-10][0],'Review terms')
        self.assertIsInstance(v[-10][6],float)
    def test_reject_altered_input(self):
        data=load()
        data['RA-02'][1][-2]=1
        with self.assertRaises(AssertionError):verify(data)
    def test_reject_altered_outcome(self):
        data=load()
        data['VC-01'][2][37]+=1.
        with self.assertRaises(AssertionError):verify(data)
    def test_same_status_incorrect_driver(self):
        data=load()
        data['VC-01'][-7],data['VC-01'][-8]=data['VC-01'][-8],data['VC-01'][-7]
        with self.assertRaises(AssertionError):verify(data)
