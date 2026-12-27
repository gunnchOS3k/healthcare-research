"""Reconcile schedules, tie breaks and the supplied spreadsheet with source inputs."""
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree
import zipfile
import run


class Office(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projects, cls.limits = run.load()
        cls.by_id = {p["id"]: p for p in cls.projects}
        cls.tables = run.study(cls.projects, cls.limits)

    def test_indivisible_jobs_and_deadlines(self):
        pair = [self.by_id[k] for k in "BC"]
        self.assertEqual(run.schedule(pair, 0, 84), ((1, 2), [52, 56, 0]))
        self.assertIsNone(run.schedule(pair, 1, 107))
        self.assertEqual(run.schedule(pair, 1, 108), ((2, 2), [0, 108, 0]))
        self.assertIsNone(run.schedule([dict(pair[0], late_by=2)], 1, 500))

    def test_priority_count_and_rank(self):
        self.assertEqual(run.price([self.by_id[k] for k in "AC"])["priorities"], 3)
        rows = [dict(priorities=p, award_usd=a, internal_usd=c, plan=k)
                for p, a, c, k in [(2,400,5,"A"),(3,100,4,"B"),(3,110,6,"C"),(3,110,6,"D")]]
        self.assertEqual([r["plan"] for r in sorted(rows, key=run.rank)], list("CDBA"))
        self.assertEqual(run.price([])["award_usd"], 0)
        self.assertEqual(run.schedule([], 1, 0), ((), [0,0,0]))

    def test_independent_backtracking(self):
        # Traverse include/exclude and month choices together in reverse order.
        for limit in self.limits["monthly_hours"]:
            for delayed in (0,1):
                possible = set()
                def visit(i, picked, room):
                    if i < 0:
                        possible.add(picked or "none")
                        return
                    p = self.projects[i]
                    visit(i-1, picked, room)
                    for j in range(p["latest"]-1, p["ready"]-2+delayed*p["late_by"], -1):
                        if room[j] >= p["hours"]:
                            new = list(room)
                            new[j] -= p["hours"]
                            visit(i-1, p["id"]+picked, new)
                visit(7, "", [limit]*3)
                for budget in self.limits["budgets_usd"]:
                    eligible = {k for k in possible if k=="none" or
                                sum(self.by_id[c]["internal_usd"] for c in k)<=budget}
                    actual = {r["plan"] for r in self.tables["feasible"]
                              if (r["monthly_hours"],r["files"],r["budget_usd"]) ==
                              (limit, "delayed" if delayed else "timely", budget)}
                    self.assertEqual(actual, eligible)

    def test_every_assignment(self):
        self.assertEqual(len(self.tables["subsets"]), 256)
        self.assertEqual(len(self.tables["decisions"]), 72)
        for row in self.tables["feasible"] + self.tables["decisions"] + self.tables["stress"]:
            jobs = [] if row["schedule"]=="none" else row["schedule"].split()
            totals = [0]*3
            self.assertEqual("".join(k[0] for k in jobs) or "none", row.get("retained",row["plan"]))
            for k in jobs:
                p, month = self.by_id[k[0]], int(k[1])
                late = row.get("files")=="delayed" or k[0] in row.get("late","")
                self.assertLessEqual(p["ready"]+late*p["late_by"],month)
                self.assertLessEqual(month,p["latest"])
                totals[month-1] += p["hours"]
            self.assertEqual(totals, [row[f"m{i}"] for i in (1,2,3)])
            self.assertLessEqual(max(totals),row["monthly_hours"])

    def test_fixed_choice_exposure(self):
        rows=[r for r in self.tables["stress"] if r["monthly_hours"]==84 and
              r["budget_usd"]==130000 and r["policy"]=="calendar"]
        self.assertEqual(len(rows),8)
        self.assertEqual({r["plan"] for r in rows},{"BCEG"})
        self.assertEqual([r["late"] for r in rows if r["missed"]],["BC","BCE"])
        self.assertEqual(rows[-1]["retained_usd"],560000)

    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/"limits.json").write_bytes((run.ROOT/"limits.json").read_bytes())
            for old, bad in (("B,Bay","A,Bay"),("54,1,1","54,2,1"),("230000,54","230000,0")):
                (path/"proposals.csv").write_text((run.ROOT/"proposals.csv").read_text().replace(old,bad))
                with self.assertRaises(ValueError):
                    run.load(path)

    def test_workbook_snapshot_matches_schedule(self):
        with zipfile.ZipFile(run.ROOT/"Grant-budget.xlsx") as wb:
            tree = ElementTree.fromstring(wb.read("xl/worksheets/sheet1.xml"))
            cells = {v.get("r"): v for v in tree.findall(".//{*}c")}
            def val(key):
                return int(float(cells[key].findtext("{*}v")))
            self.assertEqual(sum(val(f"C{n}") for n in range(13,21)),253000)
            self.assertEqual(sum(val(f"D{n}") for n in range(13,21)),1455000)
            self.assertEqual([val(k) for k in ("C8","D8","E8","F8","H8")],[127000,770000,5,4,3000])
            self.assertEqual([val(k) for k in ("C25","C26","C27")],[78,56,50])
            self.assertIsNotNone(cells["B8"].find("{*}f"))

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            run.save(Path(tmp),self.tables)
            for key in self.tables:
                f=key+".csv"
                self.assertEqual((run.ROOT/"results"/f).read_bytes(), (Path(tmp)/f).read_bytes())


if __name__ == "__main__":
    unittest.main()
