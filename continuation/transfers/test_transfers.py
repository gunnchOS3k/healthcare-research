from pathlib import Path
import tempfile, unittest
from decimal import Decimal as D
import run

class Pilot(unittest.TestCase):
    def test_chains(self):
        rows,trace=run.handoffs()
        self.assertEqual([x['false_clears'] for x in rows],[7,3,0,0,0])
        self.assertEqual([x['case'] for x in trace if x['setting']=='required +0 min' and x['to']=='C' and x['chain_clear']],['T1','T3','T4','T7'])
        self.assertEqual(rows[-1]['review_min'],240)
    def test_extra_boundary_after_run(self):
        reg=run.load("HQ-04","register")[0]
        event=run.load("HQ-04","events")[0]
        self.assertEqual(run.leg(reg,event,48,18),([],[]))
        self.assertEqual(run.leg(reg,event,48,19),([],["late"]))
    def test_evidence(self):
        proofs=run.load("DH-02","evidence")
        self.assertEqual(run.documentary(proofs,'ABCD',90),{'A':[],'B':[],'C':['privacy'],'D':['support','exit']})
        with self.assertRaises(ValueError):run.documentary(proofs[:-1],'ABCD',90)
        proofs[1]['artifact']=proofs[0]['artifact']
        with self.assertRaises(ValueError):run.documentary(proofs,'ABCD',90)
    def test_cost(self):
        bid=run.load("DH-02","bids")[1]
        expected=10000+13000/1.05+16000/(1.05**2)
        self.assertAlmostEqual(float(run.pv(bid,2,1)),expected)
        self.assertEqual(run.selection({'D':(1,30),'B':(1,30),'A':(1,40)}),'B')
        cases=run.offers()[0]
        self.assertEqual([x['choice'] for x in cases[10:15]],list('BBBAA'))
        self.assertEqual(sum(x['choice']=='hold' for x in cases),20)
    def test_clean(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"new"
            run.build(out)
            for name in ("DH-02","HQ-04","bid-audit","handoff-audit"):
                self.assertEqual((out/(name+".csv")).read_bytes(),(run.ROOT/"results"/(name+".csv")).read_bytes())
if __name__=='__main__': unittest.main()
