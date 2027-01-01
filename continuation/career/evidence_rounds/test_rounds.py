import unittest,zipfile
import build
class TestCommittee(unittest.TestCase):
    def test_key(self):
        items=build.data()
        self.assertEqual([r['id'] for r in items],['A02','D02','E05','G05'])
        self.assertEqual([[q[1] for q in r['questions']] for r in items],
            [[15.8,1024],[34.7,34.69],[96.1,32],[3.13,82]])
        self.assertEqual([r['choice'] for r in items],[1,0,2,1])
        for r in items:self.assertTrue((build.R/r['source']).is_file())
        self.assertLess(100*1416.5/4083,34.75)
    def test_rebuild(self):
        for name,data in build.build().items():self.assertEqual((build.D/name).read_bytes(),data)
        with zipfile.ZipFile(build.D/'First-attempt.zip') as f:
            self.assertIsNone(f.testzip())
            self.assertEqual(f.namelist(),['START.md','attempt.csv'])
            self.assertEqual(len(f.read('attempt.csv').splitlines()),1)
            a=f.read('START.md').decode()
            for r in build.data():
                self.assertIn(r['extension'],a)
                self.assertNotIn(r['reason'],a)
                for q in r['questions']:self.assertNotIn(q[3],a)
