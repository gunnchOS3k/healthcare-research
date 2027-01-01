"""Run in this directory. A fresh folder is required to avoid replacing prior work."""
import unittest, tempfile, math
from pathlib import Path
import run

class Evidence(unittest.TestCase):
    def test_activity(self):
        # 15 setup + 5 review + 25 documentation on first hold; competing work wins tie at 6.
        cost,lag,held=run.flow(1,120,0)
        self.assertEqual((cost,len(held),lag[1],lag[6]),(1500,12,45,165))
    def test_transfer(self):
        p=run.predict(list(range(63)))
        self.assertEqual(p["lag7"],56)
        self.assertEqual(p["neighbors3"],49)
        self.assertEqual(p["weekday4"],45.5)
        with self.assertRaises(ValueError): run.predict(list(range(62)))
    def test_mount(self):
        record=run.rotation(2,"90","intact")
        self.assertAlmostEqual(record["x_rms_dps"],0)
        self.assertAlmostEqual(record["vector_rms_dps"],math.sqrt(11800))
        self.assertAlmostEqual(run.rotation(1,"0","phase")["peak_dps"],100+60*math.cos(math.pi/5))
    def test_units(self):
        packet=[(1,9000,math.pi,"rad/s")]
        self.assertEqual(run.edits(packet,"converted")[0][2],10800)
        self.assertEqual(run.edits(packet,"mis_scaled")[0][2],180)
        out={r['setting']:r for r in run.alarms()}
        self.assertEqual(out["expanded mis_scaled"]["missed"],48)
        self.assertEqual(out["reconcile converted"]["false_alarms"],48)
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as td:
            target=Path(td)/"new"
            run.build(target)
            for key in ["DH-01","HI-03","WR-01","AI-01"]:
                name=key+".csv"
                self.assertEqual((target/name).read_bytes(),(run.HERE/"results"/name).read_bytes())

if __name__=="__main__": unittest.main()
