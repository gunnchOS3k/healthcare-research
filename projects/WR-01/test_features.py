"""Independent geometry checks, notebook smoke test and byte reproduction."""
from contextlib import redirect_stdout
import io
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import generate
import run


class MotionTests(unittest.TestCase):
    def test_geometry(self):
        m=run.rotation((0,-1,0,1,0,0,0,0,1))
        self.assertEqual(run.transform({1:(3,4,0)},(0,m))[1],(-4,3,0))
        for bad in ((1,0,0,0,1,0,0,0,-1),(1,1,0,0,1,0,0,0,1),(1,)*8+(math.nan,)):
            with self.assertRaises(ValueError):
                run.rotation(bad)

    def test_ignore_nonconsecutive_pairs(self):
        x={0:(3,4,0),1:(0,0,0),2:(0,0,5)}
        self.assertEqual(run.measure(x,set())[2]["step_rms"],5)
        n,p,r=run.measure(x,{1})
        self.assertEqual((n,p,r["step_rms"],r["peak"],r["vector_rms"]),(2,0,None,5,5))
        self.assertAlmostEqual(r["x_rms"],math.sqrt(4.5))
        self.assertIsNone(run.change(3,0))
        with self.assertRaises(ValueError):
            run.measure(x,set(x))

    def test_frame_jump(self):
        x={i:(1,0,0) for i in range(4)}
        m=run.rotation((0,-1,0,1,0,0,0,0,1))
        changed=run.measure(run.transform(x,(2,m)),set())[2]
        self.assertEqual(changed["vector_rms"],1)
        self.assertAlmostEqual(changed["step_rms"],math.sqrt(2/3))

    def test_invariance(self):
        traces,frames,masks=run.load(run.ROOT)
        s={i:v["accel"] for i,v in traces["pulse"].items()}
        for frame in frames:
            r=run.transform(s,frames[frame])
            for missing in masks.values():
                a=run.measure(s,missing)[2]
                b=run.measure(r,missing)[2]
                for k in ("vector_rms","peak","step_rms"):
                    if frame!="remount" or k!="step_rms":
                        self.assertAlmostEqual(a[k],b[k],places=10)

    def test_mask_validation(self):
        with TemporaryDirectory() as d:
            folder=Path(d)
            generate.write(folder)
            f=folder/"masks.csv"
            f.write_text(f.read_text().replace("intact,0,","intact,0,15",1))
            with self.assertRaises(ValueError):
                run.load(folder)

    def test_notebook(self):
        env={}
        with redirect_stdout(io.StringIO()):
            for cell in json.loads((run.ROOT/"features.ipynb").read_text())["cells"]:
                if cell["cell_type"]=="code":
                    exec("".join(cell["source"]),env)
        self.assertEqual(len(env["results"]["stability"]),288)

    def test_reproducibility(self):
        with TemporaryDirectory() as d:
            dest=Path(d)
            generate.write(dest)
            for name in ("masks.csv","traces.csv","rotations.csv"):
                self.assertEqual((run.ROOT/name).read_bytes(),(dest/name).read_bytes())
            tables=run.analyze(run.load(dest))
            run.save(dest,tables)
            for name in tables:
                self.assertEqual((run.ROOT/"results"/(name+".csv")).read_bytes(),
                                 (dest/(name+".csv")).read_bytes())


if __name__=="__main__":
    unittest.main()
