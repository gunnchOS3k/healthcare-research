import unittest
import run,verify as v
from unittest.mock import patch
class Replays(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.out=run.run()
    def test_regeneration(self):
        for name,table in self.out.items():self.assertEqual(run.serialize(table),(v.D/name).read_bytes())
    def test_recheck(self):
        t=self.out['prior.csv'][1:]
        self.assertEqual(len(t),211)
        self.assertEqual(len(set(r[0] for r in t)),211)
        self.assertEqual({r[-1] for r in t},{'match'})
    def test_fields(self):
        self.assertEqual({r[0]:r[3] for r in self.out['summary.csv'][1:]},
            dict(A04=1925,B02=240,B03=2208,B05=15785,C01=19152,F01=40518,QI01=924))
    def test_anchors(self):
        values=self.out['checks.csv'][1:]
        self.assertEqual({r[-1] for r in values},{'agrees'})
        self.assertEqual(len(values),196)
        self.assertEqual(len({(r[0],r[2],r[3]) for r in values}),196)
        for doc,p,l,k,t,*rest in values:
            line=(v.R/'projects'/p/(doc+'.md')).read_text().splitlines()[l-1]
            self.assertEqual(line[k-1:k-1+len(str(t))],str(t))
    def test_grouped_number(self):
        row,=[x for x in self.out['checks.csv'][1:] if x[0]=='F01' and x[2]==15 and x[4]==150]
        self.assertEqual(row[3],221)
        with patch.object(v,'doc',['3,150']),patch.object(v,'used',set()):
            with self.assertRaises(AssertionError):v.check(1,'windows.csv','check','seconds',[(150,150)])
    def test_missing_distinct_from_zero(self):
        with self.assertRaises(ValueError):v.same({'speed':''},speed=0.0)
    def test_frozen(self):
        for src,h in self.out['inputs.csv'][1:]:self.assertEqual(v.digest(v.R/src),h)
    def test_nonrepeat(self):
        with patch.object(v,'doc',['+25.00%']),patch.object(v,'used',set()),patch.object(v,'claims',[]),patch.object(v,'sources',set()):
            v.check(1,'audit.csv','check','percent',[('+25.00%',25)])
            with self.assertRaises(AssertionError):v.check(1,'audit.csv','check','percent',[('+25.00%',25)])
