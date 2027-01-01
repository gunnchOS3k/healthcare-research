from pathlib import Path
import tempfile,unittest,csv
import xml.etree.ElementTree as ET
import run as m


class Drills(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(m.satellite([10]*3,8,0,20,6),[21,16,75,1,2,1.2,26])
        self.assertEqual(m.satellite([10],10,0,5,9)[1],0)
        self.assertEqual(m.satellite([5,1],5,0,5,5)[3],0)
        self.assertEqual(m.satellite([2,4,19],8,1,20,6)[1],4)
        with self.assertRaises(ValueError):
            m.satellite([],1,1,20,6)

    def test_skip(self):
        reports=m.load('HC-05','reports')
        self.assertEqual(m.drain(reports,'raw','aggregate',1200,120),[2400,900,2,2,2,7.5,126.25])
        self.assertEqual(m.drain(reports,'summary','trace',240,120)[4],0)
        self.assertEqual(m.drain(reports,'raw','trace',240,60)[-1],-1)
        with self.assertRaises(ValueError):
            m.drain(reports,'raw','trace',240,0)

    def test_reversal(self):
        logs=m.load('HG-03','paper')
        site={'A':2,'B':1,'C':1,'D':1,'E':1}
        a,detail=m.reconcile(logs,site)
        self.assertEqual(a,[4,2,1,0])
        self.assertEqual([r[2] for r in detail],['version','eligible','eligible','conflict','version','absent'])
        self.assertEqual(m.reconcile(logs[::-1],site),(a,detail))

    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            m.run(out)
            ET.parse(out/'drain.svg')
            for file in (m.ROOT/'results').iterdir():
                self.assertEqual(file.read_bytes(),(out/file.name).read_bytes())
            for code,n in zip(['HC-04','HC-05','HG-03'],[324,48,16]):
                with (out/(code+'.csv')).open() as f:
                    rows=list(csv.DictReader(f))
                self.assertEqual(len(rows),n)
                self.assertEqual(len({r['setting'] for r in rows}),n)
