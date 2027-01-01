from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
from run import build,ROOT,outage,shock,meals,lighting,active,allocate
class Audit(TestCase):
    def test_limits(self):
        main,trace=outage()
        # Six one-unit loads and at most three more two-unit loads with twelve.
        self.assertEqual(main[0]["service_hours"],9)
        # At heat caps, feasible simultaneous counts are 2 2 1 2 3 3.
        self.assertEqual(main[10]["service_hours"],13)
        self.assertTrue(all(x["ceiling"]>=x["kW"] for x in trace))
        for r in main:
            used=sum(x["kW"] for x in trace if x["setting"]==r["setting"])
            self.assertEqual(used,r["kWh"])
            self.assertLessEqual(used,int(r["setting"].split()[1][:-3]))
    def test_kit_balance(self):
        main,trace=shock()
        self.assertEqual(allocate((14,8),(9,8),12,"gap"),[9,3])
        self.assertEqual([main[i]["peak_gap"] for i in (0,6)],[16,18])
        for r in main:
            total=sum(x["to_A"]+x["to_B"] for x in trace if x["setting"]==r["setting"])
            self.assertEqual(total+r["unused"],72+int(r["setting"].split()[1]))
            self.assertEqual(total+r["final_A"]+r["final_B"],97)
        with self.assertRaises(ValueError):allocate((1,-1),(1,1),1,"gap")
    def test_noon(self):
        self.assertFalse(active(dict(ordered="10",canceled="30"),30))
        main,trace=meals()
        self.assertTrue(all(r["prepared"]-r["discarded"]==216 for r in main))
        self.assertEqual([main[j]["late"] for j in (2,5)],[88,12])
    def test_lights(self):
        main,trace=lighting()
        self.assertEqual(len(trace),12*32)
        self.assertEqual(main[4]["kWh_saved"],12600+5100)
        self.assertEqual(main[4]["mask"],10)
        self.assertEqual(main[8]["capital"],9500)
    def test_clean(self):
        with TemporaryDirectory() as d:
            fresh=Path(d)/"out"
            build(fresh)
            snapshot=lambda p:{f.name:f.read_bytes() for f in p.iterdir()}
            self.assertEqual(snapshot(ROOT/"results"),snapshot(fresh))
            with self.assertRaises(FileExistsError):build(fresh)
