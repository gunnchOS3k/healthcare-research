"""Second implementation, using direct dated cash flows and individual-document screening."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from itertools import product
from pathlib import Path
import tempfile
import unittest
import audit_g12 as model

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent.parent / "transfers"
OUT = ROOT / "results"
CENT = D(".01")
GROWTH = D("1.05")


def records(path):
    with path.open() as handle:
        return list(csv.DictReader(handle))


def pennies(n):
    return str(n.quantize(CENT, rounding=ROUND_HALF_UP))


def case(r):
    return tuple(r[k] for k in ("age_days", "term_years", "maintenance",
                               "annual_tasks", "fallback_cap", "fallback_usd"))


class IndependentChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bids = records(SRC / "DH-02/inputs/bids.csv")
        cls.docs = records(SRC / "DH-02/inputs/evidence.csv")
        cls.terms = {r["bid"]: r for r in cls.bids}
        cls.cases = records(ROOT.parent / "service_commitment/results/DH-02.csv")

    def direct(self, name, r, successor=None):
        """Add explicit charges to 11 time buckets, then discount each bucket to year zero."""
        term = int(r["term_years"])
        bills = [D(0)] * 11
        for t in range(10):
            bid = self.terms[successor if successor and t >= term else name]
            if t % term == 0:
                bills[t] += D(bid["start_usd"])
            if (t + 1) % term == 0:
                bills[t + 1] += D(bid["exit_usd"])
            failed = D(r["annual_tasks"]) * (1 - D(bid["scripted_successes"]) / D(bid["attempts"]))
            bills[t + 1] += failed * D(r["fallback_usd"]) + D(bid["annual_usd"])
            bills[t + 1] += D(r["maintenance"]) * D(bid["maintenance_usd"])
        return sum(v / GROWTH ** t for t, v in enumerate(bills))

    def test_all_adjudication_days(self):
        windows = defaultdict(list)
        for row in records(OUT / "windows.csv"):
            windows[case(row)].append(row)
        self.assertEqual(len(windows), 216)
        changes = Counter()
        for historical in self.cases:
            parts = windows[case(historical)]
            prices = {k: self.direct(k, historical) for k in self.terms}
            self.assertEqual(parts[-1]["last_day"], "")
            self.assertEqual(parts[-1]["choice"], "hold")
            feasible = {k for k, b in self.terms.items()
                        if int(historical["annual_tasks"]) * (20 - int(b["scripted_successes"]))
                        <= 20 * int(historical["fallback_cap"])}
            for day in range(92):
                remaining = feasible.copy()
                for proof in self.docs:
                    if (proof["promise"] != "yes" or proof["review"] != "verified"
                            or not proof["artifact"] or int(proof["age_days"]) + day > int(historical["age_days"])):
                        remaining.discard(proof["bid"])
                current = min(remaining, key=prices.get, default="hold")
                occupied = [x for x in parts if int(x["start_day"]) <= day
                            and (not x["last_day"] or day <= int(x["last_day"]))]
                self.assertEqual(len(occupied), 1)
                row = occupied[0]
                self.assertEqual(row["eligible"].split(), sorted(remaining))
                self.assertEqual(row["choice"], current)
                self.assertEqual(int(row["changed"]), int(current != historical["choice"]))
                self.assertEqual(row["conditional_pv"], pennies(prices[current]) if remaining else "")
                if day == 1:
                    changes[historical["choice"], current] += 1
        self.assertEqual(changes, {("hold", "hold"): 96, ("A", "B"): 18, ("B", "B"): 102})

    def test_switch_charges_without_geometric_series(self):
        pairs = records(OUT / "renewal.csv")
        eligible = {case(x) for x in self.cases if x["qualified"] == "2"}
        self.assertEqual({case(r) for r in pairs}, eligible)
        self.assertEqual(len(pairs), 48)
        for row in pairs:
            t = int(row["term_years"])
            a = self.direct("A", row)
            b = self.direct("B", row)
            mixed = self.direct("A", row, successor="B")
            self.assertEqual((row["earlier"], row["survivor"]), ("A", "B"))
            self.assertEqual(row["choice"], "A" if a <= b else "B")
            self.assertEqual((row["earlier_pv"], row["survivor_pv"], row["earlier_then_survivor_pv"]),
                             tuple(pennies(x) for x in (a, b, mixed)))
            self.assertEqual(row["ten_year_difference_pv"], pennies(b - a))
            self.assertEqual(row["first_difference_pv"], pennies(b - mixed))
            self.assertEqual(row["renewal_difference"], pennies((b - mixed) * GROWTH ** t))
            for key, at in (("initial_ceiling", 0), ("switch_ceiling", t)):
                if mixed > b:
                    self.assertEqual(row[key], "")
                else:
                    charge = D(row[key])
                    self.assertLessEqual(mixed + charge / GROWTH ** at, b)
                    self.assertGreater(mixed + (charge + CENT) / GROWTH ** at, b)

    def test_first_expiry_inclusive(self):
        evidence = {p["bid"]: p for p in records(OUT / "proof.csv") if p["age_days"] == "90"}
        self.assertEqual(evidence["A"]["last_day"], "0")
        self.assertEqual(evidence["A"]["expiring_first"], "privacy")
        self.assertEqual(evidence["B"]["last_day"], "45")
        self.assertEqual(evidence["B"]["expiring_first"], "support")
        self.assertEqual(evidence["C"]["failed_today"], "privacy")
        self.assertEqual(evidence["D"]["failed_today"], "support exit")

    def test_invalid_proof_cannot_improve_shortlist(self):
        for bad in [self.docs[:-1], self.docs + self.docs[:1]]:
            with self.assertRaises(ValueError):
                model.validate(self.bids, bad)
        for override in (dict(age_days="-1"), dict(artifact=self.docs[1]["artifact"])):
            with self.assertRaises(ValueError):
                model.validate(self.bids, [{**self.docs[0], **override}] + self.docs[1:])
        with self.assertRaises(ValueError):
            model.validate([dict(self.bids[0], scripted_successes="21")] + self.bids[1:], self.docs)

    def test_learner_values_and_memo_rounding(self):
        offers = {r["bid"]: D(r["cost_usd"]) for r in records(SRC / "results/bid-audit.csv")
                  if r["setting"] == "90d 5y maint 1x price 0%"}
        self.assertEqual(offers["B"] - offers["A"], D("11193.34"))
        pairs = {case(r): r for r in records(OUT / "renewal.csv")}
        for m, p, savings, ceiling in (
                ("1.0", "0", "11193.33", "14285.84"), ("1.0", "25", "2534.38", "3234.58"),
                ("1.5", "25", "3616.75", "4615.99"), ("1.0", "100", "-23442.48", "")):
            r = pairs["90", "5", m, "400", "300", p]
            self.assertEqual((r["first_difference_pv"], r["switch_ceiling"]), (savings, ceiling))

    def test_public_horizons(self):
        r = {s["kind"]: s for s in records(OUT / "public.csv")}
        self.assertEqual((r["bid_plus_contingency"]["horizon_years"],
                          r["bid_plus_contingency"]["result"]), ("7", "214"))
        self.assertEqual(int(r["bid_plus_contingency"]["result"]) - 32, 182)
        self.assertEqual(int(r["forecast_change"]["result"]) + 163, 570)
        self.assertEqual(r["forecast_ratio"]["horizon_years"], "5")
        self.assertLess(abs(D(r["forecast_ratio"]["result"]) * 163 - 570), D(".000082"))

    def test_regeneration_and_replay(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            path = Path(tmp)
            model.main(path)
            self.assertEqual({p.name: p.read_bytes() for p in path.iterdir()},
                             {p.name: p.read_bytes() for p in OUT.iterdir()})
            r = records(path / "controls.csv")
            self.assertEqual([int(x["rows"]) for x in r], [60, 240, 216, 864])
            self.assertFalse(any(int(x["mismatches"]) for x in r))


if __name__ == "__main__":
    unittest.main()
