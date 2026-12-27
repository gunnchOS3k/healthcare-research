"""Offline local agreement tests. No external FHIR validation is implied."""
import json
from pathlib import Path
import tempfile
import unittest

import run

READERS = (run.reader_a,run.reader_b)
WRITERS = (run.writer_a,run.writer_b)


class ExchangeTests(unittest.TestCase):
    def setUp(self):
        self.s,self.rows = run.source()

    def test_cross_matrix(self):
        for writer in WRITERS:
            message = run.serialize(writer(self.s,self.rows))
            for reader in READERS:
                actual = run.receive(self.s,message,reader)
                self.assertEqual(actual,self.rows)
                self.assertEqual([i for i,_,_,v in actual if v==0],[1,10])
                self.assertEqual([i for i,_,_,v in actual if v is None],[7])
                self.assertEqual(sum(row[2] for row in actual),625)
                self.assertEqual(actual[3], (4,60,40,11.7))

    def test_independent_literal_fixture(self):
        # This slot is hand-authored, not built by either writer.
        session = dict(self.s,minutes=1,session_id="toy",device_id="demo",
                       start_utc="2025-12-31T23:59:30Z", recorded_utc="2026-01-01T00:00:30Z")
        obs_url = "https://example.org/fhir/Observation/toy-001"
        dev_url = "https://example.org/fhir/Device/demo"
        prov_url = "https://example.org/fhir/Provenance/toy"
        codes = "https://example.org/fhir/CodeSystem/lab-motion"
        obs = dict(resourceType="Observation",id="toy-001",status="final",
                   device={"reference":dev_url},
                   code={"coding":[{"system":codes,"code":"mean-absolute-gyro-x"}]},
                   effectivePeriod={"start":"2026-01-01T05:29:30+05:30",
                                    "end":"2026-01-01T05:30:29+05:30"},
                   component=[
                       {"code":{"coding":[{"system":codes,"code":"expected-packets"}]},"valueInteger":60},
                       {"code":{"coding":[{"system":codes,"code":"received-packets"}]},"valueInteger":1}],
                   valueQuantity={"code":"deg/s","unit":"deg/s","system":"http://unitsofmeasure.org","value":0})
        bundle = {"resourceType":"Bundle","type":"collection","entry":[
            {"fullUrl":obs_url, "resource":obs},
            {"fullUrl":prov_url,"resource":dict(resourceType="Provenance",id="toy",
                target=[{"reference":obs_url}],agent=[{"who":{"reference":dev_url}}],
                recorded="2026-01-01T00:00:30Z")},
            {"fullUrl":dev_url,"resource":dict(resourceType="Device",id="demo",status="active")}]}
        for reader in READERS:
            self.assertEqual(run.receive(session,json.dumps(bundle),reader),[(1,60,1,0)])

    def test_midnight_and_offsets(self):
        a = run.writer_a(self.s,self.rows)
        b = run.writer_b(self.s,self.rows)
        self.assertNotEqual(a,b)
        self.assertEqual(a["entry"][6]["resource"]["effectivePeriod"],
                         {"start":"2026-01-02T00:00:00Z","end":"2026-01-02T00:00:59Z"})
        self.assertEqual(b["entry"][8]["resource"]["effectivePeriod"],
                         {"start":"2026-01-01T18:00:00-06:00","end":"2026-01-01T18:00:59-06:00"})
        for bad in ("2026-01-01","2025-02-29T00:00:00Z","2026-01-01T11:22:33+14:01",
                    "2026-01-01T11:22:33","2026-01-01T24:00:00Z"):
            with self.assertRaises(ValueError):
                run.instant(bad)

    def test_ambiguous_quantities_and_bad_counts(self):
        for value in (-1,True,None,"0",float("nan"),float("inf")):
            b = run.writer_a(self.s,self.rows)
            b["entry"][1]["resource"]["valueQuantity"]["value"] = value
            for read in READERS:
                with self.assertRaises(ValueError):
                    run.receive(self.s,json.dumps(b),read)
        for value in (-1,0,True,60.0,61):
            b = run.writer_a(self.s,self.rows)
            b["entry"][1]["resource"]["component"][1]["valueInteger"] = value
            for read in READERS:
                with self.assertRaises(ValueError):
                    run.receive(self.s,json.dumps(b),read)

    def test_mutations(self):
        for writer in WRITERS:
            trials=list(run.trials(writer(self.s,self.rows)))
            self.assertEqual(len({k for k,_,_ in trials}),19)
            for name,expected,message in trials:
                for reader in READERS:
                    with self.subTest(trial=name,reader=reader.__name__,writer=writer.__name__):
                        payload = run.serialize(message)
                        if expected=="reject":
                            with self.assertRaises(ValueError):
                                run.receive(self.s,payload,reader)
                        else:
                            decoded = run.receive(self.s,payload,reader)
                            self.assertEqual(decoded==self.rows,expected=="match")

    def test_parse_boundaries(self):
        bundle = run.serialize(run.writer_a(self.s,self.rows))
        for read in READERS:
            for text in [bundle[:-5],bundle.replace('"type": "collection"',
                         '"type":"collection", "type":"collection"'),"null","[]"]:
                with self.assertRaises(ValueError):
                    run.receive(self.s,text,read)

    def test_source_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/"session.json").write_text(json.dumps(self.s))
            original=(run.HERE/"windows.csv").read_text(encoding="utf8")
            for corrupt in ("7,60,0,0","7,60,1,","8,60,0,","7,60,60,-2","7,60,60,NaN"):
                (path/"windows.csv").write_text(original.replace("7,60,0,\n",corrupt+"\n"))
                with self.assertRaises(ValueError):
                    run.source(path)

    def test_reproduction(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            table,changes = run.build(path)
            self.assertEqual((len(table),len(changes)),(48,76))
            self.assertEqual(sum(row["outcome"]=="reject" for row in changes),60)
            self.assertEqual(sum(row["outcome"]=="mismatch" for row in changes),8)
            for name in ("roundtrip.csv","mutations.csv","bundle-A.json","bundle-B.json"):
                self.assertEqual((path/name).read_bytes(),(run.HERE/"results"/name).read_bytes())


if __name__ == "__main__":
    unittest.main()
