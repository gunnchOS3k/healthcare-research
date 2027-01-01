from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import run
import generate


class Studies(unittest.TestCase):
    def test_rebuild(self):
        with TemporaryDirectory() as path:
            p=Path(path)
            generate.save(p)
            run.run(p/'results')
            files=[f for f in p.rglob('*') if f.is_file()]
            self.assertEqual(len(files),9)
            for f in files:
                self.assertEqual(f.read_bytes(),(run.ROOT/f.relative_to(p)).read_bytes())

    def test_capacity(self):
        for capacity in (12,15):
            rows=list(run.beds({i:[4]*7 for i in range(1,121)},capacity,6))
            self.assertEqual(rows[0][-2],15-capacity)
            self.assertEqual(rows[50][3],10)
            self.assertEqual(sum(r[1] for r in rows),8+sum(r[8] for r in rows))
            self.assertTrue(all(r[7]==r[8]+r[9] for r in rows))
        with self.assertRaises(ValueError):
            list(run.beds({1:[0]},15,0))

    def test_task(self):
        self.assertEqual(list(run.assign([60,45,30],1)),[1,0,1])
        self.assertEqual(list(run.assign([20],0)),[0])
        with self.assertRaises(ValueError):
            list(run.assign([-2],1))

    def test_route(self):
        rows=run.raw('results/zones.csv')
        priorities=[r for r in rows if r[0]=='Central-0-30' and r[5]=='1']
        self.assertEqual(max(int(r[6]) for r in priorities),50)
        self.assertEqual(sum(int(r[4]) for r in priorities if r[7]=='1'),10)
