"""Offline controls. One fresh run per distinct historical case."""
import csv
import hashlib
import json
from pathlib import Path
import re
import unittest

import preflight as p

HERE = Path(__file__).resolve().parent


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t" if path.suffix == ".tsv" else ","))


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = p.build()
        cls.docs = {r["candidate"]: r for r in cls.tables["documents.tsv"]}

    def test_fresh_outputs_match_saved_bytes(self):
        p.verify(self.tables)
        self.assertEqual(set(self.tables), {"routes.tsv", "documents.tsv", "replay.tsv", "projects.tsv"})

    def test_both_title_directions(self):
        independent = rows(p.C/"review/papers.csv")
        routes = self.tables["routes.tsv"]
        for code, title, n, alt in (("thss20", "Health Systems", 12, 8),
                                     ("tjsm20", "Journal of Simulation", 3, 5)):
            for field, role, total in (("outlet", "primary", n), ("alternate", "alternate", alt)):
                expected = [r["id"] for r in independent if r[field] == title]
                observed = [r["candidate"] for r in routes if r["code"] == code and r["position"] == role]
                self.assertCountEqual(expected, observed)
                self.assertEqual(len(observed), total)
        prior = {r["paper"] for r in rows(HERE.parent/"policy_systems/compatibility.csv")}
        self.assertEqual({r["candidate"] for r in routes} - prior,
                         {"A06", "B05", "F02", "G16", "G18", "G20"})
        self.assertEqual({r["decision_status"] for r in routes}, {"hold"})

    def test_abstract_span_independent_line_count(self):
        high = []
        for k, doc in self.docs.items():
            md = (p.ROOT/doc["path"]).read_text()
            lines = md.splitlines()
            start = lines.index("## Abstract") + 1
            stop = next(i for i in range(start, len(lines)) if lines[i].startswith("#"))
            n = sum(len(re.findall(r"\S+", line)) for line in lines[start:stop])
            self.assertEqual(n, doc["abstract_tokens"])
            if k == "G20":
                self.assertEqual(doc["hs_ordered_set"], "n/a")
                self.assertEqual(doc["role"], "component")
                continue
            self.assertEqual(doc["hs_ordered_set"], "no")
            self.assertEqual(doc["keyword_marker"], "no")
            if n > 200:
                high.append((k, n, doc["excluding_bold_labels"]))
        self.assertEqual(high, [("G13", 211, 207)])

    def test_direct_only_and_repair(self):
        self.assertEqual(len(self.docs), 8)
        gaps = {k: d["missing_from_direct"] for k, d in self.docs.items() if d["stage"] != "direct"}
        self.assertEqual(gaps, {"G05": "cases.csv|run.py"})
        self.assertEqual(self.docs["A02"]["required"], "run.py")
        self.assertEqual(self.docs["A02"]["generated_input"], "results/visits.csv")
        self.assertEqual(sum(d["local_links"] for d in self.docs.values()), 54)
        self.assertEqual({d["named_lines"] for d in self.docs.values()}, {"3"})

    def test_original_result_provenance(self):
        replay = self.tables["replay.tsv"]
        self.assertEqual(len(replay), 37)
        self.assertEqual(sum(r["stage"] == "direct" for r in replay), 34)
        self.assertEqual(sum(r["direct_link"] == "yes" for r in replay), 25)
        snap = json.loads((p.C/"audit/initial/snapshot.json").read_text())
        seen = set()
        for row in replay:
            path = p.ROOT/row["path"]
            self.assertEqual(row["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual(row["sha256"], snap[row["path"]])
            self.assertNotIn(path, seen)
            seen.add(path)
        self.assertEqual(seen, {f for d in self.docs.values()
                               for f in (p.ROOT/d["path"]).parent.glob("results/*.csv")})

    def test_shared_tables_separate_denominators(self):
        projects = self.tables["projects.tsv"]
        self.assertEqual(len(projects), 62)
        self.assertEqual(sum(len(r["candidates"].split("|")) for r in projects), 78)
        self.assertEqual(sum(r["selected_rows"] for r in projects), 2536)
        self.assertEqual({r["project"]: (r["selected_rows"], r["file_rows"]) for r in projects
                          if r["selected_rows"] != r["file_rows"]}, {"HI-02": (11, 51), "HI-04": (16, 21)})
        self.assertEqual([r["project"] for r in projects if r["basis"] != "Synthetic exercise"], ["PH-03"])

    def test_omission_and_wrong_evidence_fail_closed(self):
        code = {"run.py": b"", "requests.csv": b""}
        for name in code:
            self.assertEqual(p.packet(code, set(code), [name, "results/summary.csv"]), set(code) - {name})
        with self.assertRaises(ValueError):
            p.packet(code, {"run.py"}, [])
        for d in ({}, {"a": "changed"}, {"a": "x", "b": "y"}):
            with self.assertRaises(ValueError):
                p.compare_results({"a": "x"}, d)
        with self.assertRaises(ValueError):
            p.index([{"id": "A"}, {"id": "A"}], "id")
        with self.assertRaises(ValueError):
            p.verified(HERE/"design.md", "0"*64)
        with self.assertRaises(ValueError):
            p.local_links("[](../outside.csv)")


if __name__ == "__main__":
    unittest.main()
