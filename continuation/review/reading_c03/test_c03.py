"""Independent window oracle uses indexed sets and local extrema, no bitmasks."""
import csv
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import tempfile
import unittest
import audit_c03 as model

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
MOV = ROOT.parent.parent / "movement"
WIDTHS = dict(fast=(12,) * 10, slow=(30,) * 10, usual=(20,) * 10, vary=(12, 28) * 5)
# Hand-checked integer insets on both edges, respectively for core and possible region.
INSETS = {12: (3, 2), 20: (5, 3), 28: (7, 4), 30: (7, 4)}


def sheet(f):
    with f.open() as handle:
        return list(csv.DictReader(handle))


@lru_cache(None)
def intervals(pace):
    slots, start = [], 0
    for w in WIDTHS[pace]:
        a, b = INSETS[w]
        slots.append((set(range(start, start + w)), frozenset(range(start + a, start + w - a)),
                      set(range(start + b, start + w - b))))
        start += w
    return slots


@lru_cache(None)
def shortest(cores):
    # Enumerate feasible starts and stops, explicitly requiring contact with each set.
    if not cores:
        return set()
    lo = min(cores[0])
    hi = max(cores[-1])
    for cost in range(1, hi - lo + 2):
        for x in range(lo, hi - cost + 2):
            candidate = set(range(x, x + cost))
            if all(c & candidate for c in cores):
                return candidate
    raise AssertionError("no block found")


def decode(slots, available, lost, guarded):
    found = []
    incomplete = []
    for j, (slot, core, possible) in enumerate(slots):
        high = slot & available
        if high:
            if guarded and (high - possible or core - lost - high):
                return None, ()
            found.append(j)
        elif core.issubset(lost):
            incomplete.append(core)
    return found, tuple(incomplete)


def count_starts(high):
    return sum(j - 1 not in high for j in high)


class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.series = defaultdict(list)
        for r in sheet(MOV / "WR-03/inputs/signals.csv"):
            cls.series[r["trace"]].append(float(r["value"]))

    def test_reference_without_seed_or_threshold(self):
        refs = sheet(OUT / "reference.csv")
        self.assertEqual(len(refs), 240)
        for r in refs:
            # Energy in the two middle samples separates quiet from filled under these bounds.
            y = self.series[r["trace"]]
            silent = [str(i) for i, (s, _, _) in enumerate(intervals(r["pace"]))
                      if sum(abs(y[min(s) + len(s) // 2 + t]) for t in (-1, 0)) < .2]
            self.assertLessEqual(len(silent), 1)
            self.assertEqual("".join(silent), r["omitted_index"])
            self.assertEqual(10 - len(silent), int(r["events"]))

    def test_all_centers_reference_decoder(self):
        """Rebuild every read outcome and width. Direct union of two clipped index sets."""
        observed = Counter()
        for name, y in self.series.items():
            pace = name.split("-")[0]
            total = len(y)
            truth = [j for j, (s, _, _) in enumerate(intervals(pace)) if max(y[i] for i in s) > .7]
            high = {i for i, v in enumerate(y) if v > .5}
            styles = [("trusted", pace, True)]
            if pace == "vary":
                styles.extend([("uniform_guarded", "usual", True), ("uniform_naive", "usual", False)])
            for sep in (0, 10, 20, 40):
                for center in range(40, total - 39):
                    a = center - 20 - sep // 2
                    b = center - 20 + sep // 2
                    lost_a = set(range(a, a + 40))
                    lost_b = set(range(b, b + 40))
                    available = (high - lost_a) | (high - lost_b)
                    missing = lost_a & lost_b
                    for kind, clock, guarded in styles:
                        slots = intervals(clock)
                        found, empty = decode(slots, available, missing, guarded)
                        query = shortest(empty)
                        if found is None:
                            status = "initial_veto"
                        else:
                            recovered = high & query
                            final, still_unknown = decode(slots, available | recovered, missing - query, guarded)
                            self.assertFalse(still_unknown)
                            if final is None:
                                status = "post_veto"
                            elif final == truth:
                                status = "exact"
                            elif len(final) == len(truth):
                                status = "displaced"
                            else:
                                status = "count_error"
                        observed[pace, sep, kind, len(truth), len(query), status] += 1
        expected = {(r["pace"], int(r["separation"]), r["policy"], int(r["events"]),
                     int(r["needed"]), r["after_full_read"]): int(r["cases"])
                    for r in sheet(OUT / "needs.csv")}
        self.assertEqual(dict(observed), expected)

    def test_agreement_independent(self):
        quantities = defaultdict(Counter)
        for name, y in self.series.items():
            pace = name.split("-")[0]
            h = {i for i, v in enumerate(y) if v > .5}
            truth = count_starts(h)
            windows = [h - set(range(j, j + 40)) for j in range(len(y) - 39)]
            counts = [count_starts(w) for w in windows]
            for sep in (0, 10, 20, 40):
                q = quantities[pace, sep]
                for j in range(20 - sep // 2, len(y) - 59 - sep // 2):
                    a, b = counts[j], counts[j + sep]
                    q["cases"] += 1
                    q["equal_wrong"] += a == b and b != truth
                    q["equal_nine_on_ten"] += a == b == 9 and truth == 10
                    q["equal_ten_on_nine"] += a == b == 10 and truth == 9
                    q["equal"] += a == b
                    q["pooled_count_exact"] += count_starts(windows[j] | windows[j + sep]) == truth
        for r in sheet(OUT / "agreement.csv"):
            measured = quantities.pop((r["pace"], int(r["separation"])))
            for field, n in measured.items():
                self.assertEqual(n, int(r[field]), (r, field))
            self.assertEqual(int(r["equal"]), int(r["equal_wrong"]) + int(r["equal_correct"]))
            self.assertEqual(r["pooled_count_exact"], r["pooled_slots_exact"])
            self.assertEqual(r["masked_error"], "0")
        self.assertFalse(quantities)

    def test_budgets(self):
        coverage = sheet(OUT / "coverage.csv")
        self.assertEqual(144, len(coverage))
        for r in coverage:
            budget, cases = int(r["budget"]), int(r["cases"])
            summed = sum(int(r[k]) for k in ("initial_veto", "post_veto", "over_budget",
                                             "exact9", "exact10", "count_error", "displaced"))
            self.assertEqual(summed, cases)
            self.assertLessEqual(int(r["samples_read"]), int(r["reads"]) * budget)
            if r["policy"] == "trusted":
                self.assertEqual(sum(int(r[k]) for k in ("initial_veto", "post_veto", "count_error",
                                                         "displaced")), 0)
                if budget >= 20:
                    self.assertEqual(int(r["exact9"]), cases // 2)
                    self.assertEqual(int(r["exact10"]), cases // 2)
            expected = [x for x in sheet(OUT / "needs.csv")
                        if all(x[k] == r[k] for k in ("pace", "separation", "policy"))]
            req = [(int(x["needed"]), int(x["cases"])) for x in expected
                   if x["after_full_read"] != "initial_veto"]
            self.assertEqual(int(r["reads"]), sum(k for w, k in req if 0 < w <= budget))
            self.assertEqual(int(r["over_budget"]), sum(k for w, k in req if w > budget))
            self.assertEqual(int(r["samples_read"]), sum(w * k for w, k in req if w <= budget))
            self.assertEqual(int(r["max_need"]), max((w for w, _ in req), default=-1))

    def test_learner_witnesses(self):
        by_id = {r["practice_id"]: r["trace"] for r in sheet(OUT / "reference.csv")}
        def highs(t):
            return {i for i, v in enumerate(self.series[by_id[t]]) if v > .5}
        y = highs("T150")
        self.assertEqual([count_starts(y - set(range(j, j + 40))) for j in (5, 45)], [9, 9])
        self.assertEqual(count_starts(y), 10)
        for t, pace, c, bounds in (("T150", "usual", 40, (34, 46)), ("T175", "fast", 40, (32, 52)),
                                   ("T206", "vary", 54, (48, 60)), ("T206", "usual", 54, (45, 46))):
            gap = set(range(c - 20, c + 20))
            present = highs(t) - gap
            _, unresolved = decode(intervals(pace), present, gap, False)
            self.assertEqual(shortest(unresolved), set(range(*bounds)))
            if t == "T206":
                self.assertIsNone(decode(intervals("usual"), present, gap, True)[0])
                read = shortest(unresolved)
                found, _ = decode(intervals(pace), present | (read & highs(t)), gap - read, False)
                self.assertEqual(set(range(10)) - set(found), {4} if pace == "vary" else {3})

    def test_drifts_outside_rule(self):
        # Dropping gain can erase all binary evidence. A guard is necessary but insufficient.
        y = self.series["usual-0"]
        self.assertGreater(max(y), .7)
        count, veto, lo, hi = model.assess(model.bits(.3 * v > .5 for v in y),
            model.span(0, len(y)), model.layout(WIDTHS["usual"]), True)
        self.assertEqual((count, veto, lo, hi), (0, False, 0, 0))

    def test_published_aggregate_denominators(self):
        # Post-design check. Balestra et al., Table 2, Fig. 3 and paired comparison text.
        # All displayed means expressed in tenths of percentage points.
        self.assertEqual(956 - 843, 113)
        self.assertEqual(4 * 962 + 4 * 950, 8 * 956)
        # For two subgroup means rounded to one decimal, test interval compatibility
        # with the separately rounded mean rather than demanding exact equality.
        lower, upper = (924 + 763 - 1) / 2, (924 + 763 + 1) / 2
        self.assertLess(max(lower, 843 - .5), min(upper, 843 + .5))
        # The all-participant accelerometer means do not reproduce the paired one.
        self.assertNotEqual(13 * (781 + 683), 26 * 843)

    def test_byte_regeneration(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            new = Path(temp)
            model.main(new)
            self.assertEqual({p.name: p.read_bytes() for p in new.iterdir()},
                             {p.name: p.read_bytes() for p in OUT.iterdir()})
        self.assertEqual([int(x["rows_checked"]) for x in sheet(OUT / "controls.csv")],
                         [720, 12, 4320, 72])


if __name__ == "__main__":
    unittest.main()
