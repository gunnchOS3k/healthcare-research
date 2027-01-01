"""Alternative minute walk and calendar partition checks, no source downloads."""
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
from itertools import product
import json
from math import comb
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

import run

D = Path(__file__).resolve().parent
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")


def load(name):
    with (D / "results" / (name + ".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def walk(day, minutes, include=False):
    """Independent calendar with explicit minutes and no division into model weeks."""
    visit = datetime(2026, 2, 2, 10, 0) + timedelta(days=DAYS.index(day))
    t = first = visit - timedelta(minutes=minutes)
    for i in range(10081):
        close_hour = 15 if t.weekday() == 4 else 16
        close = t.replace(hour=close_hour, minute=0)
        if t.weekday() < 5 and t.hour >= 8 and (t < close or (include and t == close)):
            return (t - first) // timedelta(minutes=1)
        t += timedelta(minutes=1)
    raise AssertionError("Unreachable desk")


def key(row):
    return row["notice_min"], row["route"], row["lag_min"], row["va_hours"]


class Alignment(unittest.TestCase):
    def test_frozen_and_baseline(self):
        run.verify()
        observed = run.controls()
        self.assertEqual([r["matched_rows"] for r in observed], [16, 16, 33, 165])
        for c in load("controls"):
            with (D.parents[1] / c["control"]).open() as f:
                source = list(csv.DictReader(f))
            self.assertEqual(len(source), int(c["matched_rows"]))
        with (D.parent / "crosswalk/results/GH-01.csv").open() as f:
            baseline = {(r["gate"], r["omit"]): r for r in csv.DictReader(f)}
        self.assertEqual([baseline[g, "none"]["paired"] for g in ("strict", "process", "broad")], ["2", "2", "5"])
        self.assertEqual(baseline["strict", "H1"]["paired"], "0")
        self.assertEqual(baseline["broad", "none"]["weaker"], "3")

    def test_full_design(self):
        block = load("F03")
        keys = set()
        for n, lag in product((1439, 1440, 1500, 2880, 4020, 4021, 4320, 5760), (0, 60, 180)):
            for voice in ("matched", "continuous", "unknown"):
                keys.add((str(n), "phone", str(lag), voice))
            for action in ("online", "assisted"):
                keys.add((str(n), action, str(lag), "na"))
        self.assertEqual(len(block), len(keys))
        self.assertEqual({key(r) for r in block}, keys)
        self.assertEqual(len(load("week")), 600)
        self.assertEqual({(r["weekday"], key(r)) for r in load("week")}, set(product(DAYS, keys)))

    def test_clocks_independently(self):
        for r in load("week"):
            notice, route, lag, va = key(r)
            day = r["weekday"]
            for site in ("hel", "va"):
                cols = [r[site + "_" + col] for col in ("wait", "lead", "after", "start_ok", "after_ok")]
                if route == "assisted" or (site == "va" and va == "unknown"):
                    self.assertEqual(cols, [""] * 5)
                    continue
                now = route == "online" or (site == "va" and va == "continuous")
                delay = 0 if now else walk(day, int(notice))
                lead = int(notice) - delay
                after = lead - int(lag)
                self.assertEqual(list(map(int, cols)), [delay, lead, after, int(lead >= 1440), int(after >= 1440)])
            pair = bool(r["hel_wait"] and r["va_wait"])
            self.assertEqual(int(r["paired"]), int(pair))
            self.assertEqual(r["discordant"], str(int(r["hel_after_ok"] != r["va_after_ok"])) if pair else "")

    def test_exact_closing(self):
        changes = load("closing")
        self.assertEqual(len(changes), 360)
        self.assertEqual({(r["weekday"], key(r)) for r in changes},
                         {(r["weekday"], key(r)) for r in load("week") if r["route"] == "phone"})
        for r in changes:
            n, _, lag, va = key(r)
            day = r["weekday"]
            before, after = [walk(day, int(n), inc) for inc in (False, True)]
            gain = before - after
            self.assertEqual(gain, 3900 if (day, n) == ("Mon", "4020") else 0)
            for metric, expected in {
                "gain_min": gain,
                "start_flip": int(int(n)-before < 1440 <= int(n)-after),
                "after_flip": int(int(n)-before-int(lag) < 1440 <= int(n)-after-int(lag)),
            }.items():
                self.assertEqual(r["hel_" + metric], str(expected))
                self.assertEqual(r["va_" + metric], {"unknown": "", "continuous": "0", "matched": str(expected)}[va])

    def test_summary_counts_and_assumption_changes(self):
        detail = load("week")
        summary = {key(r): r for r in load("F03")}
        for k, row in summary.items():
            block = [r for r in detail if key(r) == k]
            self.assertEqual(int(row["weekdays"]), 5)
            self.assertEqual(int(row["paired_days"]), sum(r["paired"] == "1" for r in block))
            for metric in ("hel_start_ok", "va_start_ok", "hel_after_ok", "va_after_ok", "discordant"):
                values = [r[metric] for r in block]
                self.assertEqual(row[metric], "" if values == [""] * 5 else str(values.count("1")))
        self.assertEqual(summary["2880", "phone", "0", "continuous"]["discordant"], "1")
        self.assertEqual(summary["2880", "phone", "180", "continuous"]["discordant"], "2")
        self.assertEqual(summary["2880", "phone", "180", "matched"]["discordant"], "0")
        self.assertEqual(summary["2880", "phone", "180", "unknown"]["discordant"], "")

    def test_effective_index_and_boundaries(self):
        amount = (Decimal("60.60") * Decimal("1.0271")).quantize(Decimal("0.1"))
        self.assertEqual(amount, Decimal("62.2"))
        actual = {(r["index_day"], r["source"]): r for r in load("displays")}
        self.assertEqual(len(actual), 6)
        for day, expected in [("2026-12-31", 6060), ("2027-01-01", 6220)]:
            for label, fixed in [("route", 6060), ("fees", 6220), ("schedule", expected)]:
                r = actual[day, label]
                self.assertEqual([int(r[c]) for c in ("tagged_cents", "effective_cents", "difference_cents")],
                                 [fixed, expected, fixed-expected])
        versions = run.read(D / "inputs/editions.csv")
        with self.assertRaises(ValueError):
            run.schedule(versions, date(2026, 2, 28))
        self.assertEqual(run.schedule(versions[::-1], date(2026, 3, 1)), 6060)

    def test_crossing_partition(self):
        fields = ("booking", "attempt", "visit", "invoice")
        events = load("events")
        dates = [x["hypothetical_day"] for x in run.read(D / "inputs/dates.csv")]
        expected = {(a,b,c,d) for a,b,c,d in product(dates, repeat=4) if a < b < c < d}
        self.assertEqual(len(events), comb(10, 4))
        self.assertEqual(expected, {tuple(r[f] for f in fields) for r in events})
        for r in events:
            tags = [6060 if r[f][:4] == "2026" else 6220 for f in fields]
            self.assertEqual([int(r[f + "_cents"]) for f in fields], tags)
            self.assertEqual([int(r[x]) for x in ("low", "high", "distinct", "sensitive")],
                             [tags[0], tags[-1], len(set(tags)), int(tags[0] != tags[-1])])
            for f, g in zip(fields, fields[1:]):
                self.assertEqual(int(r[f + "_to_" + g]), int(r[f][:4] != r[g][:4]))
        for j, col in enumerate(("booking_to_attempt", "attempt_to_visit", "visit_to_invoice"), 1):
            self.assertEqual(sum(int(r[col]) for r in events), comb(5, j)*comb(5, 4-j))
        self.assertEqual(sum(int(r["sensitive"]) for r in events), comb(10, 4) - 2*comb(5, 4))

    def test_kit_exact_inputs(self):
        paths = {"START.md": D/"learn.md", "decision.md": D/"decision.md",
                 "design.md": D/"design.md", "cards.md": D/"cards.md",
                 "controls/routes.csv": D.parents[1]/"comparison/GH-01/inputs/routes.csv",
                 "controls/scope.csv": D.parent/"crosswalk/scope.csv"}
        for name in ["plan.json", "dates.csv", "desk.csv", "displays.csv", "editions.csv", "sources.csv"]:
            paths["inputs/" + name] = D/"inputs"/name
        with zipfile.ZipFile(D / "Practice.zip") as kit:
            self.assertIsNone(kit.testzip())
            self.assertEqual(kit.namelist(), sorted(paths))
            for name, source in paths.items():
                self.assertEqual(kit.read(name), source.read_bytes())

    def test_rebuild_and_no_overwrite(self):
        with TemporaryDirectory(dir=D) as folder:
            out, kit = Path(folder) / "new", Path(folder) / "kit.zip"
            subprocess.run([sys.executable, "-B", str(D/"run.py"), str(out), "--kit", str(kit)],
                           cwd=folder, check=True)
            self.assertEqual(kit.read_bytes(), (D / "Practice.zip").read_bytes())
            self.assertEqual({f.name for f in out.iterdir()}, {f.name for f in (D/"results").iterdir()})
            for f in out.iterdir():
                self.assertEqual(f.read_bytes(), (D/"results"/f.name).read_bytes())
            with self.assertRaises(FileExistsError):
                run.build(out)
            with self.assertRaises(FileExistsError):
                run.practice(kit)


if __name__ == "__main__":
    unittest.main()
