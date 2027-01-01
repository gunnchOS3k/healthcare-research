import csv, json, subprocess, sys, tempfile
from pathlib import Path
from unittest import TestCase
import audit12 as audit
import receiver12 as guard

class Differential(TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"fresh"
            cls.records=audit.build(path)
            cls.replay={p.name:p.read_bytes() for p in path.iterdir()}
    def test_exact_reproduction(self):
        self.assertEqual(self.replay,{p.name:p.read_bytes() for p in (audit.HERE/"results").iterdir()})
    def test_frozen_81(self):
        with (audit.HERE.parent/"independent"/"results"/"paired.csv").open() as f:
            before=list(csv.DictReader(f))
        now=[r for r in self.records if r["series"] in ("original","extended")]
        self.assertEqual(len(before),len(now))
        self.assertEqual(len(now),81)
        for old,current in zip(before,now):
            for field in ("series","stream","trial","target","d1"):self.assertEqual(old[field],current[field])
            self.assertEqual(old["wrapper"],current["v11"])
            self.assertEqual(old["target"],current["v12"])
        self.assertEqual(sum(r["prior_gap"] for r in now),13)
    def test_new_equivalences(self):
        new=[r for r in self.records if r["series"]=="additional"]
        self.assertEqual(len(new),19)
        self.assertEqual({r["trial"] for r in new if r["v12"]=="match"},{"+14:00","zero fractions"})
        self.assertEqual({r["trial"] for r in new if r["v12"]=="mismatch"},{"shift both","paired drop"})
        self.assertEqual(sum(r["v12"]=="reject" for r in new),13)
        self.assertFalse(any(r["guard_gap"] for r in self.records))
        self.assertFalse(any(r["decoded_agree"]=="False" for r in self.records))
    def test_calendar(self):
        self.assertEqual(guard.date("2024-02-29T23:10:00.0000-01:00"),"2024-03-01T00:10:00Z")
        for t in ("2025-02-29T00:00:00Z","2026-01-01T23:00:00+01:60",
                  "2026-01-01T00:00:00.0000001Z","2026-01-01T23:00:00-14:01"):
            with self.assertRaises(ValueError):guard.date(t)
    def test_lexical_cli(self):
        a=next(msg for key,msg in audit.get() if key[1:3]==("A","clean"))
        for label,raw in audit.lexical(a):
            cmd=[sys.executable,"-B",str(audit.HERE/"receiver12.py")]
            reply=subprocess.run(cmd,input=raw,text=True,capture_output=True)
            if label=="repeated field":
                self.assertNotEqual(reply.returncode,0)
                self.assertIn("duplicate key in batch",reply.stderr)
                self.assertEqual(reply.stdout,"")
            else:
                self.assertEqual(reply.returncode,0)
                self.assertEqual(json.loads(reply.stdout),[{"error":"decimal loss"}])
    def test_mixed_batch_and_source_boundary(self):
        messages={k[2]:m for k,m in audit.get() if k[1]=="B"}
        requests=[messages[t] for t in ("clean","modifier","paired drop","zero fraction","metadata")]
        result=guard.receive(json.dumps(requests))
        self.assertEqual(["rows" in r for r in result],[True,False,True,True,False])
        self.assertEqual(result[0],result[3])
        self.assertEqual(result[0]["rows"]["2"]["received"],59)
        self.assertEqual(result[2]["rows"]["2"],dict(received=0,expected=60,speed=None))
