import json
import tempfile
import unittest
from collections import Counter
from decimal import Decimal
from pathlib import Path

import reconcile as r
import run


def rows(name):
    return run.read(run.HERE / "results" / (name + ".csv"))


def key(row):
    return row["series"], row["stream"], row["trial"]


class Reconciliation(unittest.TestCase):
    def test_preexisting_inventory_and_denominators(self):
        cases = rows("cases")
        before = run.read(run.HERE.parent / "guard12" / "results" / "paired.csv")
        self.assertEqual(len(cases), len(set(map(key, cases))))
        self.assertEqual(list(map(key, cases)), list(map(key, before)))
        self.assertEqual(Counter(item["series"] for item in cases),
                         {"original":51, "extended":30, "additional":19, "lexical":2})
        self.assertEqual(Counter(item["status"] for item in cases),
                         {"held":78, "equivalent":15, "changed":9})
        self.assertEqual([item["prior"] for item in cases], [item["v12"] for item in before])
        self.assertTrue(all(item["disagreement"] == "0" for item in cases))
        raw = [x for x in cases if x["series"] == "lexical"]
        self.assertTrue(all(x["status"] == "held" and x["observed_rows"] == "" for x in raw))
        self.assertIn("duplicate key", next(x["note"] for x in raw if x["trial"] == "repeated field"))
        self.assertIn("decimal loss", next(x["note"] for x in raw if x["trial"] == "rounded decimal"))

    def test_evidence_linkage_and_totals(self):
        fields = rows("fields")
        self.assertEqual(len(fields), 732)
        changes = [f for f in fields if f["changed"] == "1"]
        self.assertEqual(changes, rows("changes"))
        self.assertEqual(len(changes), 12)
        self.assertEqual(len(set((key(f), f["row"], f["field"]) for f in fields)), len(fields))
        for c in rows("cases"):
            detail = [f for f in fields if key(f) == key(c)]
            width = 14 if c["stream"] == "visits" else 36
            self.assertEqual(len(detail), 0 if c["status"] == "held" else width)
            self.assertEqual(int(c["compared_fields"]), len(detail))
            self.assertEqual(int(c["changed_fields"]), sum(int(f["changed"]) for f in detail))
            self.assertEqual(c["status"] == "changed", int(c["changed_fields"]) > 0)
            if detail:
                self.assertEqual(len({f["row"] for f in detail}), int(c["observed_rows"]))
                self.assertEqual(c["source_rows"], c["observed_rows"])
        for summary in rows("totals"):
            subset = [c for c in rows("cases") if summary["stream"] in ("all", c["stream"])]
            self.assertEqual(len(subset), int(summary["requests"]))
            for name in ("equivalent", "changed", "held"):
                self.assertEqual(int(summary[name]), sum(c["status"] == name for c in subset))
            for name in ("compared_fields", "changed_fields"):
                self.assertEqual(int(summary[name]), sum(int(c[name]) for c in subset))

    def test_expected_source_evidence(self):
        altered = rows("changes")
        for stream in ("A", "B"):
            drop = [f for f in altered if f["stream"] == stream and f["trial"] == "paired drop"]
            self.assertEqual({(f["row"], f["field"], f["source"], f["observed"]) for f in drop},
                             {("2","speed",'"14.2"',"null"), ("2","received","59","0")})
        moved = [f for f in altered if f["trial"] == "shift both"]
        self.assertEqual({f["field"] for f in moved}, {"start", "end"})
        self.assertTrue(all(f["row"] == "Encounter/v2" and
                            int(f["observed"]) - int(f["source"]) == 60 for f in moved))
        self.assertEqual(r.seconds("2026-05-01T23:50:00-05:00"), r.seconds("2026-05-02T04:50:00Z"))
        self.assertFalse(r.equal(True, 1))
        self.assertFalse(r.equal(Decimal(1), True))
        self.assertFalse(r.equal(None, 0))
        self.assertTrue(r.equal(Decimal("14.20"), 14.2))
        self.assertFalse(r.equal(Decimal("14.20001"), 14.2))

    def test_prospective_exercises(self):
        spec = run.read(run.HERE / "probes.csv")
        probes = rows("probes")
        self.assertEqual(len(set(map(key, probes))), 21)
        self.assertEqual([key(p) for p in probes], [(s["stage"],s["stream"],s["probe"]) for s in spec])
        self.assertEqual([p["status"] for p in probes], [s["expected"] for s in spec])
        index = {p["trial"]:p for p in probes}
        self.assertEqual(index["omitted"]["missing_fields"], "7.speed")
        self.assertEqual(index["truncated"]["missing_rows"], "10")
        self.assertEqual(index["extra"]["extra_rows"], "13")
        self.assertEqual(index["rename"]["missing_rows"], "Encounter/v3")
        self.assertEqual(index["rename"]["extra_rows"], "Encounter/v4")
        self.assertIn("identical", index["same_key"]["note"])
        self.assertIn("conflicting", index["reused"]["note"])
        evidence = rows("probe_fields")
        for probe in probes:
            details = [e for e in evidence if key(e) == key(probe)]
            self.assertEqual(len(details), int(probe["compared_fields"]))
            if probe["status"] not in ("equivalent", "changed"):
                self.assertEqual(details, [])
        swaps = [e for e in evidence if e["trial"] == "swap" and e["changed"] == "1"]
        self.assertEqual({(e["row"], e["field"]) for e in swaps}, {("2","speed"), ("11","speed")})
        self.assertEqual(sorted(float(json.loads(e["source"])) for e in swaps),
                         sorted(float(e["observed"]) for e in swaps))
        self.assertEqual(index["recurring"]["recurring_rows"], "1")

    def test_incomplete_paths_are_never_scored(self):
        identity = ("boundary","A","unscored")
        for reply, status in (({"error":"hold"}, "held"), ({}, "unavailable"),
                              ({"rows":{}}, "unpaired"), (None, "unavailable")):
            summary, data = r.compare(identity, reply)
            self.assertEqual((summary["status"], data), (status, []))
        observed = r.source("A")
        observed["1"]["undocumented"] = "x"
        record, data = r.compare(identity, dict(rows=observed))
        self.assertEqual((record["status"], record["extra_fields"], data), ("unpaired", "1.undocumented", []))
        with tempfile.TemporaryDirectory(dir=run.HERE) as tmp:
            folder = Path(tmp)
            summary, data = r.compare(identity, dict(rows=observed), folder)
            self.assertEqual((summary["status"],data),("source_gap",[]))
            with self.assertRaises(r.Ambiguous):
                json.loads('{"minutes":12,"minutes":12}', object_pairs_hook=r.unique)
            path = folder/"source.csv"
            path.write_text("a,b\n1\n")
            with self.assertRaises(r.Gap):
                r.read_table(path, "a b")
            path.write_text("a,a\n1,2\n")
            with self.assertRaises(r.Ambiguous):
                r.read_table(path, "a b")

    def test_replay_byte_for_byte(self):
        run.verify()
        with tempfile.TemporaryDirectory(dir=run.HERE) as tmp:
            clean = Path(tmp)/"replay"
            run.main(clean)
            original = run.HERE/"results"
            self.assertEqual({p.name:p.read_bytes() for p in original.glob("*.csv")},
                             {p.name:p.read_bytes() for p in clean.glob("*.csv")})


if __name__ == "__main__":
    unittest.main()
