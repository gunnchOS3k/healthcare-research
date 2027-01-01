"""Independent endpoint derivations without importing any inherited analysis program."""
from collections import Counter
import csv
from itertools import combinations, permutations, product
import io
from pathlib import Path
import unittest
from zipfile import ZipFile

import preflight as p


def read(name):
    with (p.C/name).open(newline="") as f:
        return list(csv.DictReader(f))


def first():
    raw = read("permissions/HG-02/inputs/motion.csv")
    # A boundary inside a nonempty minute needs local detail.
    cuts = {n for n in range(16) if n % 4 and
            any(raw[t]["gyro"] != "" for t in range(n//4*4, n//4*4+4))}
    for a, b in combinations(range(17), 2):
        yield f"{a}:{b}", str(b-a), not bool({a,b} & cuts)


def second():
    reports = [set(map(int, r["packets"].split())) for r in read("transport/HC-01/inputs/report.csv")]
    for i, j in product(range(12), repeat=2):
        lost = {t for t in range(12) if (t-i) % 12 < 4}
        unknown = {t for t in range(12) if (t-j) % 12 < 4}
        # With the second slot failed, only one-gap reports can be rescued.
        singles = [g for g in reports if len(g & lost) == 1]
        certified = any(g.isdisjoint(unknown) for g in singles)
        oldest = any(min(lost-unknown, default=-1) in g for g in singles)
        yield f"{i}:{j}", str(i), certified and not oldest


def third():
    slots = [r["site"]+r["slot"] for r in read("transport/HC-03/inputs/changes.csv")
             if r["action"] == "R" and r["revision"] == "1"]
    with ZipFile(p.C/"labs/HI-01/practice.zip") as archive:
        names = [r["visit"] for r in csv.DictReader(io.StringIO(archive.read("visits.csv").decode()))]
    for left, right in product(combinations(sorted(slots), 2), repeat=2):
        for a, b in product(permutations(names, 2), repeat=2):
            table = list(zip(left+right, a+b))
            # Mark conflicting slot or shared visit on every pair of proposals.
            held = set()
            for (s, u), (t, v) in combinations(table, 2):
                if (s == t) != (u == v):
                    held.update([s, t])
            ids = [s+v for s, v in table]
            full = " ".join(ids[:2]) + "/" + " ".join(ids[2:])
            yield full, " ".join(left)+"/"+" ".join(right), len(held) > 2


def fourth():
    demand = read("continuity/HC-04/inputs/demand.csv")
    episodes = list(product(("flat", "surge"), (1, 3, 6)))
    for order in permutations(range(1, 7)):
        score = 0
        early = hits = 0
        for (profile, hours), loss in zip(episodes, order):
            hits += loss <= hours
            early += loss < hours
            score -= 15 + 20*hours
            # Old arrivals are already late. The terminal batch is timely in both arms.
            for t in range(1, hours):
                if loss != t:
                    values = [9 if pos % 3 == 1 else 3 for pos in range(1, int(demand[t-1][profile])+1)]
                    score += sum(sorted(values, reverse=True)[:8])
        yield "".join(map(str, order)), f"{hits}:{early}", score > 0


def fifth():
    restored = {r["slot"]: r for r in read("continuity/HG-03/inputs/restored.csv")}
    raw = read("continuity/HG-03/inputs/paper.csv")
    slots = sorted({r["slot"] for r in raw})
    for side, order, ret, edit in product(("East","West"), ("alphabetic","eligible_first","exception_first"),
                                           ("immediate","late"), ("0","6")):
        eligible = []
        for s in slots:
            claims = {(r["base"], r["request"]) for r in raw if r["slot"] == s}
            live = restored.get(s, {}).get(side)
            if s == "B" and ret == "late":
                live = None
            if len(claims) == 1 and next(iter(claims))[0] == live:
                eligible.append(s)
        other = [s for s in slots if s not in eligible]
        sequence = {"alphabetic":slots, "eligible_first":eligible+other, "exception_first":other+eligible}[order]
        # At two desks only the first round ends strictly before either edit.
        # Delaying four minutes moves it to minute eight, after both edits apply.
        win = ("B" in sequence[:2] and ret == "late") or ("C" in sequence[:2] and edit == "6")
        yield ":".join([side, order, ret, edit]), side+":"+order, win


class TestRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = p.build()

    def test_complete_rebuild(self):
        p.verify(self.tables)
        self.assertEqual([r["output_files"] for r in self.tables["rebuild"]], [7,7,5,7,4])
        self.assertEqual([r["external_files"] for r in self.tables["rebuild"]], [8,8,8,8,11])
        self.assertEqual(len(self.tables["outputs"]), 30)
        for row in self.tables["dependencies"]:
            self.assertFalse(row["path"].startswith("review/reading_") and "/results/" in row["path"])

    def test_supplementary_venue(self):
        slots = {(r["candidate"], r["position"], r["venue"]) for r in self.tables["routes"]}
        old = {(r["id"], r["venue"]) for r in read("review/policy_devices/routes.csv")}
        self.assertEqual({(k, v) for k, _, v in slots} - old, {("E05", p.ACCESS)})
        self.assertEqual(sum(v == p.ACCESS for k, _, v in slots), 5)
        self.assertEqual({k for k, r, v in slots if r == "primary"}, {"E01","E02","E03","E04"})
        self.assertEqual({r["status"] for r in self.tables["routes"]}, {"hold"})

    def test_raw_to_label(self):
        for i, func in enumerate((first, second, third, fourth, fifth), 1):
            with self.subTest(candidate=i):
                self.assertCountEqual(func(), p.slice_cases(f"E0{i}"))

    def test_independent_set_bound_and_witness(self):
        # Two positive sets of size m in n rows overlap in at least 2m-n.
        for row in self.tables["decisions"]:
            k = row["candidate"]
            cases = {i:(g,y) for i,g,y in p.slice_cases(k)}
            before = Counter(cases.values())
            after = {}
            for part in self.tables["groups"]:
                if part["candidate"] != k:
                    continue
                g = part["group"]
                items = sorted((y,i) for i,(tag,y) in cases.items() if tag == g)
                n = len(items)
                m = sum(y for y, _ in items)
                expected = 2 * (m-max(0,2*m-n))
                self.assertEqual(part["max_wrong"], expected)
                if expected:
                    self.assertEqual(cases[part["first_negative"]], (g, False))
                    self.assertEqual(cases[part["first_positive"]], (g, True))
                for rank, (_, ident) in enumerate(items):
                    after[ident] = (g, rank < m)
            self.assertEqual(before, Counter(after.values()))
            self.assertEqual(row["max_wrong"], sum(cases[i] != after[i] for i in cases))
            self.assertEqual(row["full_key_max_wrong"], 0)

    def test_exhaust_small_groups(self):
        for n in range(1,9):
            for m in range(n+1):
                true = {i for i in range(m)}
                worst = max(len(true.symmetric_difference(group)) for group in combinations(range(n), m))
                out = p.group_audit("small", [(str(i), "single", i in true) for i in range(n)])
                self.assertEqual(out[0]["max_wrong"], worst)

    def test_bad_keys(self):
        for rows in ([], [("a","q",True),("a","r",False)], [("a","z",None)], [("a","",True)]):
            with self.assertRaises(ValueError):
                p.group_audit("fault",rows)
        with self.assertRaises(ValueError):
            p.keyed([{"r":"duplicate"}]*2, "r")


if __name__ == "__main__":
    unittest.main()
