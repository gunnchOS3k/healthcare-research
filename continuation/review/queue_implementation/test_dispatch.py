"""Independent event clock, policy replay, mixtures and reproduction tests."""
from collections import deque
from heapq import heapify, heappop, heappush
from math import fsum
from pathlib import Path
from statistics import mean, stdev
import csv
import tempfile
import unittest
import audit_queue as calc

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def calendar(requests, used, kind, delay):
    """Add one activation event. Keep old occupants separate from new jobs."""
    # Sorting by event type and original index implements the deterministic tie rules.
    feed = [(a, 0, i) for i, (a, d, b) in enumerate(requests)]
    feed.extend((60, 3, -i - 1) for i in range(used))
    feed.append((delay, 2 if kind == "desk" else 3, -100))
    heapify(feed)
    desk_q, bay_q = deque(), deque()
    desks, bays = 2, 6 - used
    started, finished, completed = {}, {}, {}
    while feed:
        tick, stage, j = heappop(feed)
        if stage == 0:
            desk_q.append(j)
        elif stage == 1:
            desks += 1
            bay_q.append(j)
            finished[j] = tick
        elif stage == 2:
            desks += 1
        else:
            bays += 1
        while desk_q and desks > 0:
            i = desk_q.popleft()
            started[i] = tick
            heappush(feed, (tick + requests[i][1], 1, i))
            desks -= 1
        while bay_q and bays > 0:
            i = bay_q.popleft()
            reset = tick + requests[i][2] + 10
            completed[i] = (started[i] - requests[i][0], finished[i], tick, reset)
            heappush(feed, (reset, 3, i))
            bays -= 1
    if len(completed) != len(requests) or desk_q or bay_q:
        raise AssertionError("undrained queue")
    return completed


def scores(clocks):
    front = [x[0] for x in clocks.values()]
    post = [x[2] - x[1] for x in clocks.values()]
    totals = [a + b for a, b in zip(front, post)]
    return (fsum(totals) / len(totals), fsum(front) / len(front), fsum(post) / len(post),
            sum(t > 60 for t in totals) * 100 / len(totals),
            max(0, max(x[3] for x in clocks.values()) - 600))


def rush(regime, day):
    return [(0 if i < 6 else a, d, b) for i, (a, d, b) in enumerate(calc.requests(regime, day))]


class Dispatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = {(r["regime"], int(r["handoff_min"]), int(r["verify_min"]), int(r["stale_pct"])): r
                    for r in read(OUT / "decisions.csv")}
        cls.cutoffs = {(r["regime"], int(r["handoff_min"]), int(r["verify_min"])): r
                       for r in read(OUT / "thresholds.csv")}

    def test_primary_full_event_replay(self):
        # Give accurate and stale reports equal weight. Only three of the six states can switch.
        logs = read(OUT / "primary.csv")
        avg = {"direct": [], "verify": [], "vs_direct": []}
        for draw in range(1, 1025):
            incoming = rush("usual_short", draw)
            change = {"direct": [], "verify": []}
            for occ in (0, 3, 6):
                ref = scores(calendar(incoming, occ, "bay", 0))
                direct = scores(calendar(incoming, occ, "desk", 10))
                checked = scores(calendar(incoming, occ, "bay" if occ else "desk", 15 if occ else 25))
                for read_stale in (False, True):
                    for key, result in (("direct", direct), ("verify", checked)):
                        if occ and not read_stale:
                            change[key].append((0.,) * 5)
                        else:
                            change[key].append(tuple(a - b for a, b in zip(result, ref)))
            for key, values in change.items():
                mix = tuple(fsum(metric) / 12 for metric in zip(*values))
                avg[key].append(mix)
                stored = logs[draw - 1]
                self.assertEqual(int(stored["draw"]), draw)
                self.assertAlmostEqual(float(stored[key + "_p0"]), values[0][0] / 6, places=10)
                self.assertAlmostEqual(float(stored[key + "_p1"]),
                                       sum(x[0] for x in values[1::2]) / 6, places=10)
            avg["vs_direct"].append(tuple(a - b for a, b in zip(avg["verify"][-1], avg["direct"][-1])))
        selected = self.grid["usual_short", 10, 15, 50]
        for key, series in avg.items():
            for metric, values in zip(("mean_min", "desk_min", "bay_min", "over60_pp", "overrun_min"),
                                      zip(*series)):
                self.assertAlmostEqual(mean(values), float(selected[key + "_" + metric]), places=10)
            se = stdev(x[0] for x in series) / 32
            self.assertAlmostEqual(se, float(selected[key + "_mcse"]), places=10)
            if key == "vs_direct":
                center = mean(x[0] for x in series)
                for field, sign in (("primary_low", -1), ("primary_high", 1)):
                    self.assertAlmostEqual(float(selected[field]), center + sign * 1.96 * se, places=10)

    def test_every_activation_time_trace_checks(self):
        for regime in calc.REGIMES:
            for d in (1, 77, 1024):
                rows = rush(regime, d)
                for occ in (0, 3, 6):
                    for kind in ("desk", "bay"):
                        for t in sorted({h + v for h in calc.HANDOFF for v in calc.CHECK}):
                            if kind == "bay" and t > 30:
                                continue
                            expected = calendar(rows, occ, kind, t)
                            due = calc.prepare(rows, t if kind == "desk" else None)
                            _, actual = calc.solve(due, occ, t if kind == "bay" else None, True)
                            self.assertEqual(expected, actual, (regime, d, occ, kind, t))

    def test_grid_signed_changes_and_paid_delay(self):
        self.assertEqual((len(self.grid), len(self.cutoffs)), (480, 96))
        for (k, h, v, stale), row in self.grid.items():
            p = stale / 100
            self.assertAlmostEqual(float(row["direct_unavailable_min"]), h * (1 + 2 * p) / 6)
            self.assertAlmostEqual(float(row["verify_unavailable_min"]), (v * (1 + 2 * p) + h) / 6)
            for outcome in ("mean_min", "desk_min", "bay_min", "over60_pp", "overrun_min", "unavailable_min"):
                pair = float(row["verify_" + outcome]) - float(row["direct_" + outcome])
                self.assertAlmostEqual(pair, float(row["vs_direct_" + outcome]), places=9)
            limits = self.cutoffs[k, h, v]
            for label in ("direct", "verify", "vs_direct"):
                x = float(row[label + "_mean_min"])
                self.assertAlmostEqual(x, float(row[label + "_desk_min"]) + float(row[label + "_bay_min"]))
                self.assertAlmostEqual(x, float(limits[label + "_at_0"]) + p * float(limits[label + "_slope"]))
                upper = x + 1.96 * float(row[label + "_mcse"])
                self.assertEqual(upper < 0, str(stale) in limits[label + "_grid_pct"].split())

    def test_endpoints_and_no_audit_crossing(self):
        self.assertEqual(calc.strict_region((0., -1.), (-1., 0.)), "(0.00000000,1.00000000)")
        self.assertEqual(calc.strict_region((1., -1.), (-1., 1.)), "empty")
        self.assertEqual(calc.strict_region((0., 0.)), "empty")
        for k, limit in self.cutoffs.items():
            interval = limit["verify_beats_both_p"]
            for pct in range(101):
                p = pct / 100
                # Interpolate stored endpoint decisions independently.
                check, release = (sum(w * float(self.grid[k + (ix,)][field + "_mean_min"])
                                       for w, ix in ((p, 100), (1 - p, 0))) for field in ("verify", "direct"))
                supported = check < min(0, release)
                if interval == "empty":
                    self.assertFalse(supported)
                else:
                    l, r = map(float, interval[1:-1].split(","))
                    belongs = (l < p or l == p and interval[0] == "[") and (p < r or p == r and interval[-1] == "]")
                    self.assertEqual(supported, belongs, (k, pct, interval))
        self.assertEqual(self.cutoffs["usual_short", 10, 30]["verify_beats_both_p"], "empty")
        self.assertAlmostEqual(float(self.cutoffs["usual_short", 10, 15]["vs_direct_zero_p"]), .246158789)

    def test_learner_case(self):
        rows = read(OUT / "exercise.csv")
        self.assertEqual(len(rows), 36)
        q = [(0 if int(r["position"]) < 6 else float(r["arrival"]),
              float(r["intake"]), float(r["duration"])) for r in rows]
        y = calendar(q, 6, "bay", 15)
        self.assertAlmostEqual(y[0][2], 15)
        self.assertAlmostEqual(y[1][2], 54.52589604213)
        self.assertAlmostEqual(scores(y)[0], 14.664526, places=6)
        self.assertAlmostEqual(scores(calendar(q, 6, "bay", 0))[0], 14.652913, places=6)
        self.assertAlmostEqual(scores(calendar(q, 6, "desk", 10))[0], 13.369513, places=6)
        with self.assertRaises(ValueError):
            calc.prepare(q, -1)
        with self.assertRaises(ValueError):
            calc.solve(calc.prepare(q, 0), 8, None)

    def test_public_denominator(self):
        # Postdesign check of published fractions in the source note.
        self.assertEqual([round(100 * n / d) for n, d in ((62, 462), (107, 864), (686, 901))],
                         [13, 12, 76])
        self.assertEqual(round(60 * 100 / 901, 1), 6.7)

    def test_exact_regeneration(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            fresh = Path(tmp)
            calc.main(fresh)
            self.assertEqual({p.name: p.read_bytes() for p in OUT.iterdir()},
                             {p.name: p.read_bytes() for p in fresh.iterdir()})
        validations = read(OUT / "controls.csv")
        self.assertEqual(sum(int(x["paths"]) for x in validations), 24576)
        self.assertEqual(sum(int(x["days"]) for x in validations), 4096)


if __name__ == "__main__":
    unittest.main()
