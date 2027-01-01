import csv
from datetime import datetime,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from compare import build,HERE
from decoder import instant,point

class Differential(TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as folder:
            cls.rows=build(Path(folder)/"replay")
    def test_historical(self):
        old=[r for r in self.rows if r["series"]=="original"]
        self.assertEqual(len(old),51)
        self.assertTrue(all(r["d1"]==r["wrapper"]==r["target"] for r in old))
        self.assertEqual(sum(r["rows_equal"]=="True" for r in old),14)
        self.assertEqual(sum(r["wrapper"]=="mismatch" for r in old),6)
    def test_inventory(self):
        new=[r for r in self.rows if r["series"]=="extended"]
        self.assertEqual(len(new),30)
        self.assertTrue(all(r["d1"]==r["target"] for r in new))
        self.assertEqual(sum(r["wrapper"]=="match" and r["d1"]=="reject" for r in new),9)
        self.assertEqual(sum(r["wrapper"]=="reject" and r["d1"]=="match" for r in new),4)
    def test_comparators(self):
        probes=[r for r in self.rows if r["trial"] in ("<",">","<=",">=","metadata","duration bound")]
        self.assertEqual(len(probes),11)
        self.assertTrue(all(r["d1"]==r["wrapper"]=="reject" for r in probes))
    def test_time_and_scalar(self):
        epoch=instant("2026-01-01T18:56:00-06:00")
        self.assertEqual(epoch,int(datetime(2026,1,2,0,56,tzinfo=timezone.utc).timestamp()))
        with self.assertRaises(ValueError):instant("2026-04-31T23:50:00-05:00")
        with self.assertRaises(ValueError):instant("2026-01-02T00:56:00.0000001Z")
        with self.assertRaises(ValueError):point(dict(value=True,unit="min",code="min",system="http://unitsofmeasure.org"),"min")
    def test_clean_replay(self):
        # Compare all evidence fields except Python or Node wording, which may change by release.
        with (HERE/"results"/"paired.csv").open() as f:
            saved=list(csv.DictReader(f))
        select=lambda rows:[{k:v for k,v in r.items() if not k.endswith("_note")} for r in rows]
        self.assertEqual(select(saved),select(self.rows))
