"""Run from HI-03 with python3 -B -m unittest discover -v."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import generate
import run


def regular():
    return [(j,3000+6000*j,0.0,"deg/s") for j in range(10)]


class QualityTest(unittest.TestCase):
    def test_zero_time_and_units(self):
        rows=regular()
        rows[0]=(0,2750,0,"rad/s")
        rows[-1]=(9,57250,0,"deg/s")
        self.assertEqual(run.check(rows,"reconcile"),(set(),10))
        self.assertEqual(run.check(rows,"strict"),({"clock","unit"},8))
        rows[-1]=(9,57251,0,"deg/s")
        self.assertEqual(run.check(rows,"reconcile"),({"clock"},9))

    def test_repeat_can_mask_a_gap(self):
        rows=regular()[1:]
        rows.append(rows[0])
        self.assertEqual(run.check(rows,"rows"),(set(),10))
        self.assertEqual(run.check(rows,"reconcile"),({"copy","gap"},9))
        self.assertEqual(run.check(rows,"strict"),({"copy","gap"},8))
        rows[-1]=(1,9000,1,"deg/s")
        self.assertEqual(run.check(rows[::-1],"reconcile"),({"copy","gap"},8))

    def test_valid_code_wrong_meaning(self):
        rows=regular()
        rows[8]=(8,51000,45,"deg/s")
        plan=(0,0,"none","flip")
        edited=run.inject(rows,plan,["unit"])
        self.assertEqual(run.truth(rows,plan,["unit"]),({"unit"},9))
        self.assertEqual(run.check(edited,"reconcile"),(set(),10))
        self.assertEqual(rows[8][-1],"deg/s")

    def test_empty_and_colliding_faults(self):
        self.assertEqual(run.check([],"reconcile"),({"gap"},0))
        self.assertEqual(run.truth(regular(),(200,10,"same","unknown"),run.EDITS),({"gap"},0))
        # Slots 2..9 fail timing. A conflicting copy and unknown unit are already among those.
        self.assertEqual(run.truth(regular(),(200,0,"conflict","unknown"),run.EDITS),
                         ({"copy","clock","unit"},2))

    def test_direction_and_denominators(self):
        d=run.confusion([(1,1),(0,1),(0,0),(1,0)],lambda r:r[0],lambda r:r[1])
        self.assertEqual((d["sensitivity_pct"],d["false_alarm_pct"]),(50,50))
        self.assertEqual(run.confusion([0],bool,bool)["sensitivity_pct"],"")

    def test_all_faults(self):
        result=run.analyze(run.load(run.ROOT))
        self.assertEqual([len(result[k]) for k in ("audit","quality","detection")],[2304,144,176])
        main=[r for r in result["quality"] if r["scenario"]=="clock+gap+copy+unit" and r["minimum"]==8]
        self.assertEqual([(r["usable"],r["false_release"],r["false_hold"]) for r in main],
                         [(18,18,0),(18,0,11),(18,3,0)])
        for r in result["quality"]:
            self.assertEqual(r["false_hold"]+r["correct_hold"]+r["released"],48)

    def test_corrupt_source(self):
        with TemporaryDirectory() as d:
            path=Path(d)
            generate.write(path)
            f=path/"clean.csv"
            f.write_text(f.read_text().replace("0.000000000","nan",1))
            with self.assertRaises(ValueError):
                run.load(path)

    def test_bytes(self):
        with TemporaryDirectory() as d:
            dest=Path(d)
            generate.write(dest)
            for name in ("clean.csv","faults.csv"):
                self.assertEqual((run.ROOT/name).read_bytes(),(dest/name).read_bytes())
            tables=run.analyze(run.load(dest))
            run.save(dest,tables)
            for name in tables:
                self.assertEqual((run.ROOT/"results"/(name+".csv")).read_bytes(),
                                 (dest/(name+".csv")).read_bytes())


if __name__=="__main__":
    unittest.main()
