import unittest,tempfile,math
from pathlib import Path
import reserve as m
class Obligations(unittest.TestCase):
    def test_paid(self):
        cfg=m.e.load()[0]
        v=dict(desk=1,bay=1,worker=1,intake_end=610,ready=620)
        z=dict(v,ready=605)
        for data in ([v,z],[z,v]):
            self.assertEqual(m.money(data,cfg),37.5)
            self.assertEqual(m.money(data+[dict(v,bay=2)],cfg),57.5)
        self.assertEqual(m.money([dict(v,ready=600,intake_end=599)],cfg),0)
    def test_ties(self):
        a=[(11,300,4,'x'),(11,290,4,'y'),(11,290,4,'z'),(11,301,1,'v')]
        for arr in [a,a[::-1]]:
            self.assertEqual(m.decide(arr,11,300)[3],'y')
            self.assertIsNone(m.decide(arr,10,300))
        self.assertRaises(ValueError,m.threshold,[],0)
        self.assertRaises(ValueError,m.threshold,[1,2],2)
        self.assertRaises(ValueError,m.threshold,[float('nan')],0)
        self.assertEqual(m.threshold([0,0,1],1),0)
        self.assertEqual(m.threshold([0,1.02,4],1),2)
    def test_replay(self):
        with tempfile.TemporaryDirectory() as t:
            m.run(Path(t))
            compare=lambda p:{x.name:x.read_bytes() for x in p.glob('*.csv')}
            self.assertEqual(compare(Path(t)),compare(m.D/'results'))
    def test_eligibility(self):
        daily=m.read(m.D/'results/daily.csv')
        decisions=m.read(m.D/'results/decisions.csv')
        self.assertEqual(len(daily),960)
        chosen=0
        for x in decisions:
            a=int(x['allowed']);b=int(x['reserve'])
            rows=[v for v in daily if v['reset']==x['reset'] and v['demand']==x['demand']]
            ok=[]
            for p in ('base','intake','bay','reset'):
                early=[v for v in rows if v['plan']==p and int(v['day'])<=20]
                self.assertEqual(len(early),20)
                if sum(float(v['overtime'])>b for v in early)<=a:
                    ok.append((sum(float(v['wait']) for v in early),int(early[0]['scheduled']),p))
            self.assertEqual(x['plan'],min(ok)[2] if ok else 'none')
            if not ok:
                self.assertEqual(x['largest_gap'],'');continue
            chosen+=int(x['fixed'])
            gaps=[max(0,float(v['overtime'])-b) for v in rows if v['plan']==x['plan'] and int(v['day'])>20]
            self.assertAlmostEqual(max(gaps),float(x['largest_gap']),places=6)
            self.assertEqual(sum(z>0 for z in gaps),int(x['later_excess_days']))
        self.assertEqual(chosen,1)
    def test_switches(self):
        daily=m.read(m.D/'results/daily.csv')
        for x in m.read(m.D/'results/thresholds.csv'):
            b=int(x['required'])
            costs=[float(v['overtime']) for v in daily if all(x[k]==v[k] for k in ('demand','reset','plan')) and int(v['day'])<=20]
            self.assertLessEqual(sum(z>b for z in costs),int(x['allowed']))
            self.assertGreater(sum(z>b-1 for z in costs),int(x['allowed']))
