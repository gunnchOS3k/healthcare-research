from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
from run import build,ROOT,claims,notice,consent,latest,read
class Audit(TestCase):
    def test_evidence(self):
        main,trace=claims()
        missing={r["id"] for r in trace if r["setting"]=="full lost none" and r["missing"]}
        self.assertEqual(missing,set("235689"))
        self.assertEqual(main[3]["gaps"],10)
    def test_notice(self):
        main,trace=notice()
        self.assertEqual([main[0][k] for k in ("deficient","bad_reasons","unreachable")],[6,4,4])
        self.assertEqual(main[10]["phone_only_unreachable"],4)
        self.assertEqual({r["id"] for r in trace if r["setting"]==main[9]["setting"] and r["either"]},set("efh"))
    def test_boundary(self):
        self.assertEqual(latest({("A",5):"withdraw",("A",2):"allow"},"A",5),"withdraw")
        self.assertEqual(latest({("A",5):"withdraw"},"B",8),"unknown")
        main,trace=consent()
        self.assertEqual([main[j]["wrong_use"] for j in (0,3,6)],[2,1,0])
        self.assertEqual([r["job"] for r in trace if r["use"] and r["setting"]==main[6]["setting"]],["1","7"])
    def test_nonunique_key(self):
        with self.assertRaises(ValueError):read("HP-02","copy","screen")
    def test_clean(self):
        with TemporaryDirectory() as d:
            fresh=Path(d)/"out"
            build(fresh)
            snapshot=lambda p:{f.name:f.read_bytes() for f in p.iterdir()}
            self.assertEqual(snapshot(ROOT/"results"),snapshot(fresh))
            with self.assertRaises(FileExistsError):build(fresh)
