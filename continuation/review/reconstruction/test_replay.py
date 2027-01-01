from pathlib import Path
import unittest,control,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from learning.guide import supplement
class Controls(unittest.TestCase):
    def test_hand(self):
        r=[['red','18'],['blue','12'],['yellow','0']]
        v={a[1]:a[6:12] for a in control.test('case',1,0,0,1,r)}
        self.assertEqual(v['swap'],['fall','rise',0,1,0,0])
        self.assertEqual(v['reorder'],['fall','fall',0,1,1,1])
        self.assertEqual(v['duplicate'],['fall','undefined',0,0,0,0])
        self.assertEqual(v['drop other'],['fall','fall',0,0,1,0])
        self.assertEqual(r[1],['blue','12'])
    def test_label(self):
        r=[['a','hold'],['b','match']]
        a=list(control.test('case',1,0,0,1,r))
        self.assertEqual(len(a),4)
        self.assertEqual(a[2][7],'match to hold')
    def test_equal_numbers(self):
        r=[['a','105'],['b','105.0'],['c','55.0']]
        with self.assertRaises(ValueError):list(control.test('case',1,0,0,1,r))
        with self.assertRaises(ValueError):
            supplement('GH-02',['setting'],['provider_net_cost'],r,{})
        r=[['case share 50 cap 0','105'],['case share 50 cap 30','105.0'],['case share 50 cap 150','55.0']]
        with self.assertRaises(ValueError):
            supplement('GH-02',['setting'],['provider_net_cost'],r,{})
        r=[['case share 50 cap 0','105'],['case share 50 cap 150','25.0'],['case share 50 cap 30','55.0']]
        *_,demo=supplement('GH-02',['setting'],['provider_net_cost'],r,{})
        self.assertEqual((demo['finish'],demo['answer']),(2,'-50.0'))
    def test_receipts(self):
        for name,data in control.build().items():
            self.assertEqual((control.D/name).read_bytes(),data)
