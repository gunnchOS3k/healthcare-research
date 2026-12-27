"""Check interfaces where an advanced case reuses an earlier input."""
from pathlib import Path
import csv
import runpy
from tempfile import TemporaryDirectory
import unittest

BASE = Path(__file__).resolve().parents[1] / "projects"


class Connections(unittest.TestCase):
    def test_motion_and_tract_copies(self):
        for a,b,name in [("HI-05","DH-01","windows.csv"),("CP-02","PH-01","tracts.csv")]:
            self.assertEqual((BASE/a/name).read_bytes(),(BASE/b/name).read_bytes())

    def test_digital_access_census_footprint(self):
        def observations(k, table):
            with (BASE/k/"tracts.csv").open(encoding="utf8") as source:
                return [(r["GEO_ID"],r["lat"],r["lon"],r[table+"_E001"])
                        for r in csv.DictReader(source)]
        self.assertEqual(observations("PH-01","B08201"),observations("PH-02","B28001"))

    def test_original_arrival_streams(self):
        generate = runpy.run_path(str(BASE / "EX-01" / "generate.py"))["generate"]
        with TemporaryDirectory() as folder:
            out = Path(folder) / "check.csv"
            generate(out)
            self.assertEqual(out.read_bytes(), (BASE / "EX-01" / "arrivals.csv").read_bytes())

    def test_original_queue_replayed_before_linkage(self):
        flow = runpy.run_path(str(BASE / "HA-01" / "run.py"))
        twin = runpy.run_path(str(BASE / "EX-01" / "run.py"))
        cfg, days = twin["load"]()
        for (demand, day), rows in days.items():
            visits = flow["requests"](day, 271828, demand, 1)
            for policy, original in [("base","current"), ("intake","intake"), ("bay","bay")]:
                expected = flow["simulate"](visits, *flow["POLICIES"][original])
                actual = twin["simulate"](rows, twin["roster"](cfg, policy), 10, "split")
                self.assertEqual([(v.visit, v.bay_start, v.bay_ready) for v in expected],
                                 [(v["visit"], v["bay_start"], v["ready"]) for v in actual])
