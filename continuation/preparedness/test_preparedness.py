from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
from run import build,ROOT,district,dispatch,stations,schedule,hospitals
class Audit(TestCase):
    def test_district(self):
        main,trace=district()
        # Cost to hold every unmet count below seven is 22+41+28+13=104.
        self.assertEqual(main[3]["largest_gap"],7)
        self.assertEqual(main[4]["worst_fraction"],.6)
        self.assertEqual(main[5]["served"],24)
        self.assertEqual([r["kits"] for r in trace[12:16]],[5,8,3,3])
        for r in main:
            self.assertLessEqual(r["spent"],int(r["setting"].split()[3]))
    def test_dispatch(self):
        self.assertEqual(dispatch([8,4],[3,8],9),0)
        self.assertEqual(dispatch([8,4],[3,8],0),1)
        with self.assertRaises(ValueError):dispatch([0],[0],0)
        main,trace=stations()
        self.assertEqual(trace[2]["response"],24)
        self.assertEqual(main[0]["worst_mean_min"],round((24+26+47)/3,4))
        for row in main:self.assertEqual(row["peak"],row["p90"])
    def test_hospitals(self):
        main,trace=hospitals()
        self.assertEqual((main[0]["wait_h"],main[1]["saved_h"],main[7]["saved_h"]),(36,12,-6))
        self.assertEqual(main[1]["shifted_B_h"],8)
    def test_vehicle(self):
        jobs=[dict(site="A",hour=0,duration=d) for d in (10,1,1)]
        self.assertEqual(schedule(jobs,0,2,"single")[2]["start"],6)
        self.assertEqual(schedule(jobs,0,2,"simultaneous")[2]["start"],3)
        self.assertEqual(schedule(jobs,0,10,"single")[1]["destination"],"A")
    def test_clean(self):
        with TemporaryDirectory() as d:
            fresh=Path(d)/"out"
            build(fresh)
            snapshot=lambda p:{f.name:f.read_bytes() for f in p.iterdir()}
            self.assertEqual(snapshot(ROOT/"results"),snapshot(fresh))
            with self.assertRaises(FileExistsError):build(fresh)
