"""Independent checks of shipped CSVs without invoking either earlier calculator."""
from collections import Counter, defaultdict
import csv
from html.parser import HTMLParser
from itertools import combinations, permutations, product
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
OUT = BASE / "results"
ORIGINAL = BASE / "../../energy"
FEES = BASE / "../continuity_costs/results"
DATA = ORIGINAL / "FS-04/inputs/lighting.csv"
PATHS = list(product((1, 2), repeat=2))
GRID = list(product((3500, 6500, 9500), (0, 500, 1000), (0, 1, 2)))
NAMES = {1: "entry", 2: "garage", 4: "office", 8: "records", 16: "hall"}
# Independently reduced at full hours from the five lamp rows, in kWh and dollars.
BEFORE = {1: 16000, 2: 27000, 4: 10500, 8: 8160, 16: 15000}
GAIN = {1: 8000, 2: 12600, 4: 6000, 8: 5100, 16: 9000}
COST = {1: 3100, 2: 4600, 4: 2500, 8: 1800, 16: 3350}
SETS = {sum(s): s for n in range(6) for s in combinations(NAMES, n)}
WEIGHTS = [(4, 4, 4, 4, 4), (4, 3, 2, 1, 0), (4, 2, 0, 0, 0)]


def read(path):
    with path.open() as stream:
        return [{k: (int(v.removesuffix(".0")) if k != "sequence" and
                     v.removesuffix(".0").lstrip("-").isdigit() else v)
                 for k, v in record.items()} for record in csv.DictReader(stream)]


def buckets(rows, fields):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[f] for f in fields.split())].append(r)
    return groups


def sequence(r):
    return tuple(map(int, r["sequence"].split()))


def value(area, path, amounts=GAIN):
    return amounts[area] // {1: path[1], 2: path[0]}.get(area, 1)


def gain(order, spacing, path):
    return sum(value(x, path)*w for x, w in zip(order, WEIGHTS[spacing])) / 4


def cost(mask, fee):
    return sum(COST[x] for x in SETS[mask]) + (fee if len(SETS[mask]) > 1 else 0)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.body_rows = [], [], []
        self.details = 0
        self.body = False
        self.cells = []
        self.cell = False

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag in ("script", "iframe", "img", "link", "form") or "src" in attr:
            raise ValueError(tag)
        if "id" in attr:
            self.ids.append(attr["id"])
        if tag == "a":
            self.links.append(attr["href"])
        if tag == "details":
            self.details += 1
        if tag == "tbody":
            self.body = True
            self.body_rows.append([])
        if tag == "tr" and self.body:
            self.cells = []
        if tag == "td":
            self.cell = True

    def handle_data(self, data):
        if self.cell:
            self.cells.append(data)

    def handle_endtag(self, tag):
        if tag == "td":
            self.cell = False
        if tag == "tr" and self.body:
            self.body_rows[-1].append(self.cells)
        if tag == "tbody":
            self.body = False


class Energy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for f in ("ranked", "strategies", "outcomes", "areas", "decisions"):
            setattr(cls, f, read(OUT / (f + ".csv")))
        cls.rank_groups = buckets(cls.ranked, "cap fee spacing garage entry")
        cls.winners = {k: group[0] for k, group in cls.rank_groups.items()}

    def compare(self, path, rows, n, rename=None, setting=False):
        old = read(path)
        self.assertEqual((len(old), len(rows)), (n, n))
        keys = list(old[0])
        converted = []
        for r in rows:
            new = dict(r)
            if setting:
                new["setting"] = f"{r['cap']} garage/{r['garage']} entry/{r['entry']}"
            converted.append(tuple(new[(rename or {}).get(k, k)] for k in keys))
        self.assertCountEqual(converted, [tuple(r[k] for k in keys) for r in old])

    def test_original_12_winners_and_384_candidates(self):
        rows = [r for r in self.ranked if not r["spacing"] and not r["fee"]]
        self.compare(ORIGINAL / "results/FS-04-trace.csv", rows, 384, {"kWh": "saved_kWh"}, True)
        winners = [r for r in rows if r["rank"] == 1]
        for path in (ORIGINAL / "results/FS-04.csv", BASE / "../../labs/FS-04/comparison.csv"):
            self.compare(path, winners, 12, {"kWh_saved": "saved_kWh"}, True)

    def test_prior_fee_study_1152_masks_27_choices_108_paths(self):
        for path, table, n in (("projects", self.ranked, 1152), ("FS-04", self.decisions, 27),
                               ("paths", self.outcomes, 108)):
            self.compare(FEES / (path + ".csv"), [r for r in table if r["spacing"] == 0],
                         n, {"kWh": "saved_kWh"})

    def test_every_area_and_budget_including_nonselected_load(self):
        ledgers = buckets(self.areas, "budget")
        self.assertEqual(len(ledgers), 395)
        self.assertEqual({r["budget"] for r in self.ranked + self.outcomes}, {k[0] for k in ledgers})
        for r in self.ranked + self.outcomes:
            lines = ledgers[r["budget"],]
            self.assertCountEqual([a["id"] for a in lines], list(NAMES))
            seq = sequence(r)
            path = r["garage"], r["entry"]
            self.assertEqual(sorted(seq), list(SETS[r["mask"]]))
            for a in lines:
                for k in ("spacing", "garage", "entry", "mask", "sequence"):
                    self.assertEqual(r[k], a[k])
                i = a["id"]
                self.assertEqual(a["area"], NAMES[i])
                self.assertEqual(a["job_capital"], COST[i] if i in seq else 0)
                pos = seq.index(i) + 1 if i in seq else 0
                self.assertEqual(a["position"], pos)
                q = WEIGHTS[r["spacing"]][pos-1] if pos else 0
                self.assertEqual(a["active_quarters"], q)
                self.assertEqual(a["before_kWh"], value(i, path, BEFORE))
                self.assertEqual(a["before_kWh"]*1000, a["hours"]*a["lamps"]*a["old_W"])
                self.assertEqual(a["saved_kWh"]*4, value(i, path)*q)
                self.assertEqual(a["after_kWh"] + a["saved_kWh"], a["before_kWh"])
                self.assertEqual(a["all_live_saved_kWh"], value(i, path) if pos else 0)
                self.assertEqual(a["deferred_kWh"] + a["saved_kWh"], a["all_live_saved_kWh"])
                for x, y in (("before", "before"), ("after", "after"), ("avoided", "saved")):
                    self.assertEqual(a[x+"_cents"], 15*a[y+"_kWh"])
            for k in ("before_kWh", "after_kWh", "saved_kWh", "before_cents", "after_cents",
                      "avoided_cents", "all_live_saved_kWh", "deferred_kWh"):
                self.assertEqual(r[k], sum(a[k] for a in lines))
            self.assertEqual(r["base_capital"], sum(a["job_capital"] for a in lines))
            self.assertEqual(r["capital"], cost(r["mask"], r["fee"]))
            self.assertEqual(r["charged_fee"] + r["base_capital"], r["capital"])
            self.assertEqual(r["capital"] + r["headroom"], r["cap"])

    def test_all_rankings_by_descending_marginal_savings(self):
        # Exchange argument. Larger reductions take earlier starts. Equal-weight
        # positions, including all inactive positions, use ascending IDs.
        self.assertEqual(len(self.rank_groups), 108)
        self.assertEqual(sum(r["feasible"] for r in self.ranked), 1320)
        for cap, fee, spacing in GRID:
            for path in PATHS:
                rows = self.rank_groups[(cap, fee, spacing) + path]
                self.assertCountEqual([r["mask"] for r in rows], range(32))
                expected = []
                for r in rows:
                    m = r["mask"]
                    seq = sorted(SETS[m], key=lambda x: (-value(x, path), x))
                    cut = [0, 4, 2][spacing]
                    seq[cut:] = sorted(seq[cut:])
                    self.assertEqual(sequence(r), tuple(seq))
                    score = gain(seq, spacing, path)
                    self.assertEqual(r["saved_kWh"], score)
                    allowed = cost(m, fee) <= cap
                    self.assertEqual(r["feasible"], int(allowed))
                    if allowed:
                        expected.append((-score, cost(m, fee), m))
                    else:
                        self.assertEqual((r["rank"], r["ties"]), ("", ""))
                scores = Counter(-x[0] for x in expected)
                for rank, (loss, _, m) in enumerate(sorted(expected), 1):
                    row = rows[rank-1]
                    self.assertEqual((row["mask"], row["rank"], row["ties"]), (m, rank, scores[-loss]))

    def test_all_fixed_order_scores_and_realizations(self):
        groups = buckets(self.strategies, "cap fee spacing rule")
        realized = buckets(self.outcomes, "cap fee spacing rule")
        self.assertEqual((len(groups), len(self.strategies), len(self.decisions)), (81, 990, 81))
        self.assertCountEqual(self.decisions, [g[0] for g in groups.values()])
        for cap, fee, spacing in GRID:
            best = [self.winners[(cap, fee, spacing) + p] for p in PATHS]
            for rule in ("nominal", "floor", "regret"):
                key = cap, fee, spacing, rule
                rows = groups[key]
                priority = []
                for m, ids in SETS.items():
                    if cost(m, fee) > cap:
                        continue
                    candidates = []
                    for seq in permutations(ids):
                        saved = [gain(seq, spacing, path) for path in PATHS]
                        gap = max(b["saved_kWh"]-x for b, x in zip(best, saved))
                        goal = {"nominal": saved[0], "floor": min(saved), "regret": -gap}[rule]
                        candidates.append((-goal, cost(m, fee), m, seq, saved[0], min(saved), gap))
                    priority.append(min(candidates))
                self.assertEqual(len(priority), len(rows))
                counts = Counter(v[0] for v in priority)
                for rank, expected in enumerate(sorted(priority), 1):
                    row = rows[rank-1]
                    self.assertEqual((rank, counts[expected[0]]), (row["rank"], row["ties"]))
                    self.assertEqual(expected[1:], (row["capital"], row["mask"], sequence(row),
                                                    row["nominal_kWh"], row["min_kWh"], row["worst_regret"]))
                    self.assertEqual(row["min_cents"], 15*row["min_kWh"])
                self.assertEqual(len(realized[key]), 4)
                for path, r, b in zip(PATHS, realized[key], best):
                    self.assertEqual((r["garage"], r["entry"]), path)
                    self.assertEqual(sequence(r), sequence(rows[0]))
                    self.assertEqual(r["path_best"], b["mask"])
                    self.assertEqual(r["regret"], b["saved_kWh"]-gain(sequence(r), spacing, path))

    def test_switches_and_same_bundle_order_reversal(self):
        for source, keys, expected in [
            (self.winners.values(), "cap fee garage entry", [(1, 17), (15, 6)]),
            (self.decisions, "cap fee rule", [(2, 14), (11, 6)])]:
            groups = buckets(source, keys)
            for i in (1, 2):
                changed = sum(rows[i]["mask"] != rows[0]["mask"] for rows in groups.values())
                reordered = sum(rows[i]["mask"] == rows[0]["mask"] and
                                sequence(rows[i]) != sequence(rows[0]) for rows in groups.values())
                self.assertEqual((changed, reordered), expected[i-1])
        strict = 0
        for (cap, fee, spacing, garage, entry), row in self.winners.items():
            if spacing != 2:
                continue
            prior = self.winners[cap, fee, 0, garage, entry]["mask"]
            candidate = next(r for r in self.rank_groups[cap, fee, spacing, garage, entry]
                             if r["mask"] == prior)
            strict += candidate["saved_kWh"] < row["saved_kWh"]
        self.assertEqual(strict, 12)
        fixed = buckets(self.decisions, "cap fee spacing")
        self.assertEqual([sequence(r) for r in fixed[9500, 0, 2]], [(2,16), (16,2), (16,2)])
        self.assertEqual([r["worst_regret"] for r in fixed[9500, 0, 2]], [2200, 1800, 1800])

    def test_offline_report_has_all_links_ledgers_and_feasible_rankings(self):
        page = Page()
        page.feed((OUT / "comparison.html").read_text())
        self.assertEqual(set(page.links), {"#"+s for s in page.ids})
        self.assertEqual((len(page.ids), page.details, len(page.body_rows)), (10, 108, 225))
        self.assertEqual(sum(map(len, page.body_rows)), 81 + 108*6 + 1320)
        summaries = Counter(tuple(row[2:5]) for table in page.body_rows for row in table if row[0] == "Total")
        self.assertEqual(summaries, Counter(tuple(f"{w[k]:,}" for k in ("before_kWh","after_kWh","saved_kWh"))
                                            for w in self.winners.values()))

    def test_answer_free_practice_and_byte_rebuild(self):
        with ZipFile(OUT / "practice.zip") as kit:
            self.assertEqual(kit.namelist(), ["learn.md", "lighting.csv"])
            self.assertEqual(kit.read("lighting.csv"), DATA.read_bytes())
            self.assertEqual(kit.read("learn.md"), (BASE / "learn.md").read_bytes())
        with TemporaryDirectory(dir=BASE) as tmp:
            dest = Path(tmp) / "replay"
            subprocess.run([sys.executable, "-B", str(BASE / "solve.py"), str(dest)], check=True)
            self.assertCountEqual([f.name for f in dest.iterdir()], [f.name for f in OUT.iterdir()])
            for f in dest.iterdir():
                self.assertEqual(f.read_bytes(), (OUT / f.name).read_bytes(), f.name)


if __name__ == "__main__":
    unittest.main()
