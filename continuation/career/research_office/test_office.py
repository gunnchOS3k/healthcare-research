"""The independent calculations use only the learner archive and standard Python."""

import csv
from importlib.util import spec_from_file_location, module_from_spec
from io import StringIO
from itertools import product
from pathlib import Path
import sqlite3
import tempfile
import unittest
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
spec = spec_from_file_location("research_office_simulation", HERE/"run.py")
engine = module_from_spec(spec)
spec.loader.exec_module(engine)


def result(name):
    return list(csv.DictReader(StringIO((RESULTS/(name+".csv")).read_text())))


def packet(name):
    with ZipFile(RESULTS/"Practice.zip") as z:
        return list(csv.DictReader(StringIO(z.read(name+".csv").decode())))


def updates(n):
    return [x for number in range(1,n+1) for x in packet("%02d/activity" % number)]


class Office(unittest.TestCase):
    def setUp(self):
        self.settings = {k:int(v) for k,v in packet("settings")[0].items()}
        self.opening = {"B":35000,"C":33000,"E":39000,"G":20000}

    def test_packet_and_blank_responses(self):
        with ZipFile(RESULTS/"Practice.zip") as z:
            expected = {"START.md","practice-log.md","board.md","proposals.csv","limits.json",
                        "opening.csv","settings.csv","worksheet.csv","recommendation.csv"}
            expected.update(f"0{i}/{t}.csv" for i in range(1,5) for t in ("activity","statement"))
            self.assertEqual(sorted(z.namelist()), sorted(expected))
            self.assertEqual(z.comment, b"")
            for name in z.namelist():
                self.assertFalse(z.getinfo(name).comment)
                self.assertNotIn(b"://",z.read(name))
        for sheet,n,start in (("worksheet",16,2),("recommendation",4,1)):
            self.assertEqual(len(packet(sheet)),n)
            self.assertTrue(all(not any(list(r.values())[start:]) for r in packet(sheet)))

    def test_calendar_universe_from_learner_inputs(self):
        p = packet("proposals")
        windows = [[0]+list(range(int(x["ready"]),int(x["latest"])+1)) for x in p]
        plans = {}
        for dates in product(*windows):
            portfolio = [r for r,d in zip(p,dates) if d]
            cost = sum(int(r["internal_usd"]) for r in portfolio)
            loads = [sum(int(x["hours"]) for x,d in zip(p,dates) if d == m) for m in (1,2,3)]
            if cost > 130000 or max(loads) > 84:
                continue
            award = sum(int(r["award_usd"]) for r in portfolio)
            areas = sum(any(x[k]=="1" for x in portfolio) for k in
                        ("access","operations","workforce","informatics","methods"))
            name = "".join(x["id"] for x in portfolio)
            plans[name] = -areas, -award, cost, name
        self.assertEqual(len(plans),136)
        self.assertEqual(min(plans.values()),(-5,-770000,127000,"BCEG"))
        months = {r["id"]:int(r["start_month"]) for r in packet("opening")}
        self.assertEqual([sum(int(r["hours"]) for r in p if months.get(r["id"]) == m)
                          for m in (1,2,3)], [78,56,50])
        self.assertEqual({r["id"]:int(r["internal_usd"]) for r in p if r["id"] in months},
                         self.opening)

    def test_secondary_control_keys(self):
        rows = result("controls")
        self.assertEqual(len(rows),27)
        def get(source,key):
            r, = [r for r in rows if (r["source"],r["setting"]) == (source,key)]
            return r["plan"],r["count"],r["schedule"]
        self.assertEqual(get("reviewers","joint"),("ACDF","112","A1 C2 D3 F3"))
        self.assertEqual(get("timing","common charge 0"),("BCEG","114",""))
        self.assertEqual(get("extension and lab","base-16-0")[:2],("ACDF","116"))
        self.assertEqual(get("extension and lab","base-16-1")[:2],("BCEG","136"))
        self.assertEqual(get("Calc archive","original and restored opening"),
                         ("BCEG","2246","B1 C2 E3 G1"))

    def test_independent_account_query_on_all_evidence(self):
        # Select eligible events by time before summing. A joined final event
        # displaces its referenced estimate. The engine instead posts in sequence.
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE data(event TEXT, grant_id TEXT, eff INTEGER, seen INTEGER, "
                   "kind TEXT, value INTEGER, ref TEXT)")
        db.executemany("INSERT INTO data VALUES(?,?,?,?,?,?,?)",
                       [(e["event"],e["id"],e["effective"],e["received"],e["kind"],e["dollars"],e["ref"])
                        for e in updates(4)])
        query = """
        WITH q AS (SELECT DISTINCT * FROM data WHERE eff<=? AND seen<=?)
        SELECT e.grant_id,
           SUM(CASE e.kind WHEN 'invoice' THEN e.value WHEN 'credit' THEN -e.value ELSE 0 END),
           SUM(CASE e.kind WHEN 'expand' THEN e.value WHEN 'release' THEN -e.value
                           WHEN 'credit' THEN -e.value ELSE 0 END),
           SUM(CASE WHEN e.kind='estimate_add' AND f.event IS NULL THEN e.value ELSE 0 END),
           SUM(CASE WHEN e.kind='estimate_release' AND f.event IS NULL THEN e.value ELSE 0 END)
        FROM q e LEFT JOIN q f ON e.event=f.ref GROUP BY e.grant_id"""
        for n,(through,asof) in enumerate(((71,71),(81,81),(90,90),(90,96)),1):
            statement = {r["id"]:int(r["posted_net_usd"]) for r in packet(f"0{n}/statement")}
            expected = {r["id"]:r for r in result("accounts") if int(r["round"]) == n}
            totals = {}
            for k,spent,change,extra,potential in db.execute(query,(through,asof)):
                amount = self.opening[k]+change
                totals[k] = amount+extra
                self.assertEqual((spent,amount-spent,amount,extra,potential,statement[k]-spent),
                                 tuple(int(expected[k][c]) for c in ("posted","open","exposure",
                                       "pending_add","pending_return","difference")))
            self.assertEqual(len(totals),4)
            self.assertEqual(130000-sum(totals.values()),int(result("decisions")[n-1]["headroom"]))

    def test_hand_totals_and_bridges(self):
        expected = [(70000,57000,1800,1200,-1300,0),(86300,39600,0,4100,1600,2800),
                    (100600,24400,2100,2900,400,0),(117000,11800,0,1200,-1300,0)]
        fields = ("posted","open","pending_add","headroom","quote_balance","absolute_difference")
        views = result("decisions")
        self.assertEqual([tuple(int(r[k]) for k in fields) for r in views],expected)
        self.assertEqual([r["action"].split()[0] for r in views],["hold","hold","forward","hold"])
        previous = 3000
        for r in views:
            self.assertEqual(int(r["net_difference"]),0)
            previous += sum(int(c["delta_headroom"]) for c in result("changes")
                            if r["round"] == c["round"])
            self.assertEqual(previous,int(r["headroom"]))

    def test_visibility_invariance_and_trace(self):
        for n,(through,known) in enumerate(((71,71),(81,81),(90,90),(90,96)),1):
            def simulate(data):
                return engine.close(self.opening,self.settings,data,packet(f"0{n}/statement"),n,through,known)
            self.assertEqual(simulate(updates(n)),simulate(updates(4)))
            self.assertEqual(simulate(updates(n))[:2],simulate(reversed(updates(n)))[:2])
            trace = simulate(updates(n))[2]
            self.assertEqual(len(trace),[6,11,15,18][n-1])
            self.assertEqual([r["feed"] for r in trace if r["treatment"] != "included"],
                             [[],["F11"],["F11"],["F11","F18"]][n-1])

    def test_conflicts_and_broken_controls_stop(self):
        data, statement = updates(4), packet("04/statement")
        def check(reason,records,ledger=statement):
            with self.assertRaisesRegex(ValueError,reason):
                engine.close(self.opening,self.settings,records,ledger,4,90,96)
        check("Missing or repeated",data,statement[:-1])
        check("Wrong statement",data,packet("03/statement"))
        check("Conflicting",data+[dict(data[0],feed="X",dollars="500")])
        check("Transmission identity",data+[data[0]])
        check("Unmatched change",data+[dict(data[6],feed="X",event="G93")])
        check("Overdrawn",data+[dict(data[0],feed="X",event="B99")])
        for ref in ("C01","bad"):
            check("mismatched",data+[dict(data[0],feed="X",event="B90",kind="credit",ref=ref)])
        check("Excess credit",data+[dict(data[0],feed="X",event="B90",kind="credit",ref="B01")])

    def test_alternative_prices_and_recording_errors(self):
        challenges = {r["scenario"]:r for r in result("challenges")}
        for amount,balance in [(2100,400),(2500,0),(2501,-1),(3800,-1300)]:
            r = challenges[f"alternative final E change {amount}"]
            self.assertEqual(int(r["after_quote"]),balance)
            self.assertEqual(r["decision"].startswith("forward"),balance >= 0)
        mistakes = [int(r["after_quote"]) for k,r in challenges.items() if k.startswith("incorrect")]
        self.assertEqual(mistakes,[1400,1600,500])

    def test_rebuild(self):
        with tempfile.TemporaryDirectory(dir=HERE) as temp:
            target = Path(temp)/"check"
            engine.build(target)
            self.assertEqual({f.name:f.read_bytes() for f in RESULTS.iterdir()},
                             {f.name:f.read_bytes() for f in target.iterdir()})
            with self.assertRaises(FileExistsError):
                engine.build(target)


if __name__ == "__main__":
    unittest.main()
