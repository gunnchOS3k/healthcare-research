import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import generate
import run


class Study(unittest.TestCase):
    def test_rebuild(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)
            generate.save(p)
            run.run(p/'results')
            files=list(p.rglob('*.csv'))
            self.assertEqual(len(files),6)
            for f in files:
                self.assertEqual(f.read_bytes(),(run.ROOT/f.relative_to(p)).read_bytes())

    def test_rotation(self):
        work=run.raw('HW-05/inputs/work.csv')
        for n in (0,2,4,8):
            log=list(run.shift(work,n,2))
            self.assertEqual(sum(r[5] for r in log)+log[-1][-2],sum(r[2] for r in work))
            self.assertEqual(sum(r[6] for r in log)+log[-1][-1],sum(r[3] for r in work))
            self.assertEqual(sum(r[2] for r in log),27//n if n else 0)
        with self.assertRaises(ValueError):
            list(run.shift(work,2,20))

    def test_repair(self):
        rows=run.raw('EX-03/inputs/entries.csv')
        base,log=run.compare(rows,100,20,0,.5)
        self.assertEqual(log[0][-1],70)
        self.assertEqual(base[0]+base[-1],2400)
        at_limit,_=run.compare(rows,100,base[3],0,.5)
        self.assertAlmostEqual(at_limit[2],0)
        zero,_=run.compare(rows,0,180,300,0)
        self.assertEqual(zero,[0,0,0,-1,0,0,0,0])
        with self.assertRaises(ValueError):
            run.compare(rows,100,-1,0,0)
