"""Offline controls for this dated directory and its linked practice examples."""
import datetime as dt
from decimal import Decimal
import re
import unittest

import guide


class CycleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.program, cls.packet, cls.samples, cls.service = guide.validate()

    def test_site_dates_are_not_central_dates(self):
        stamp = dt.datetime(2027, 1, 1, 16, tzinfo=dt.timezone.utc)
        actual = {k: guide.relative(v, stamp) for k, v in self.program.items()}
        self.assertEqual(actual, {"IU": "prior opening only", "BE": "season only", "RU": "past date",
                                  "CC": "past date", "CW": "closed by program", "FM": "past date",
                                  "CH": "date ahead", "LH": "date ahead"})
        self.assertEqual({k: r["deadline"] for k, r in self.program.items() if r["deadline"]},
                         dict(RU="2026-09-04", FM="2026-09-10", CC="2026-09-11", LH="2027-01-29", CH="2027-01-29"))
        self.assertEqual(self.program["IU"]["opens"], "2026-06-05")
        self.assertEqual(self.program["RU"]["start"], "2027-06-14")
        self.assertEqual(self.program["CC"]["start"], "2027-07")
        self.assertEqual(self.program["LH"]["start"], "2027-08-02")
        self.assertFalse(self.program["BE"]["opens"])

    def test_avoid_false_clock_precision(self):
        # 04:59 UTC on 30 January still falls on 29 January in Eastern time.
        last = dt.datetime(2027, 1, 30, 4, 59, tzinfo=dt.timezone.utc)
        self.assertEqual(guide.relative(self.program["CH"], last), "posted minute")
        self.assertEqual(guide.relative(self.program["LH"], last), "listed day, cutoff unknown")
        for code in ("CH", "LH"):
            self.assertEqual(guide.relative(self.program[code], last + dt.timedelta(minutes=1)), "past date")
        with self.assertRaises(ValueError):
            guide.relative(self.program["CH"], dt.datetime(2027, 1, 29))
        with self.assertRaises(ValueError):
            guide.relative(dict(self.program["IU"], time_et="23:59"), last)
        with self.assertRaises(ValueError):
            guide.parse_date("2027-02-29")

    def test_service_processing_is_separate(self):
        events = self.service
        def t(k):
            return guide.at_et(events[k]["date"], events[k]["time_et"])
        stop = t("phase_two_close")
        self.assertEqual(stop.date(), dt.date(2027, 1, 29))
        self.assertEqual(events["phase_two_open"]["date"], "2026-11-09")
        self.assertEqual(t("phase_one_close"), t("completion_help"))
        self.assertLess(t("phase_one_close"), stop)
        self.assertEqual(t("transcript_match") - stop, dt.timedelta(days=3, hours=17, minutes=1))
        self.assertEqual(t("recommendation_submit") - stop, dt.timedelta(days=4))
        self.assertLess(t("recommendation_submit"), t("undelivered_resubmit"))
        self.assertLess(t("undelivered_resubmit"), t("verification_end"))
        self.assertEqual(t("verification_end").date(), dt.date(2027, 2, 11))
        self.assertEqual(events["opt_in_end"]["owner"], "NCAF")
        self.assertFalse(events["opt_in_end"]["time_et"])

    def test_no_guessed_materials(self):
        self.assertEqual({k for k, packet in self.packet.items() if not packet["letter_count"]}, {"FM", "BE"})
        self.assertEqual({p["letter_count"] for p in self.packet.values()}, {"", "3"})
        self.assertIn("conferral", self.packet["CH"]["transcript"])
        self.assertIn("separate one-page single-spaced", self.packet["CH"]["writing_or_other"])
        self.assertIn("up to 500", self.packet["CH"]["writing_or_other"])
        self.assertIn("strictly below 800", self.packet["LH"]["writing_or_other"])
        self.assertIn("18 months", self.packet["LH"]["degree_or_coursework"])
        self.assertIn("five years", self.packet["IU"]["preference_only"])
        self.assertNotIn("five years", self.packet["IU"]["degree_or_coursework"])
        self.assertIn("CAHME", self.packet["RU"]["preference_only"])
        self.assertIn("CAHME", self.packet["FM"]["preference_only"])
        with self.assertRaises(ValueError):
            guide.keyed([self.packet["IU"]] * 2)

    def match(self, code, **key):
        rows = guide.table(self.samples[code]["source"])
        matches = [r for r in rows if all(r[k] == str(v) for k, v in key.items())]
        self.assertEqual(len(matches), 1, (code, key))
        return matches[0]

    def test_indiana_cases(self):
        def screen(n):
            return self.match("IU", setting=f"10 sites, device central, broadband central, floor {n}")
        first, second = screen(1), screen(500)
        self.assertEqual((first["eligible"], second["eligible"]), ("201", "189"))
        self.assertEqual(len(set(first["detail"].split()) & set(second["detail"].split())), 6)
        def queue(delay):
            return self.match("BE", regime="usual_short", handoff_min=10, verify_min=delay, stale_pct=50)
        self.assertEqual([round(float(queue(t)["verify_mean_min"]), 5) for t in (15, 30)],
                         [-.07550, .01885])
        self.assertAlmostEqual(float(queue(15)["verify_over60_pp"]), .218050594)
        self.assertEqual(queue(15)["direct_mean_min"], queue(30)["direct_mean_min"])

    def test_midwest_cases(self):
        def saved(f, t):
            return int(self.match("RU", forms_cut_pct=f, transport_cut_pct=t)["saved_min"])
        self.assertEqual(saved(50, 50) - saved(0, 50) - saved(50, 0), 41)
        motion = self.match("CC", family="motion", budget=2, rule="locations")
        self.assertEqual([motion[k] for k in ("development_changed", "development_found",
                                              "challenge_changed", "challenge_found")], ["6", "6", "2", "1"])
        rows = [self.match("CW", receipt_usd=80, fixed_usd=4200, refill_cap=1, switch_cap=k)
                for k in (2, 4)]
        self.assertEqual([(r["day_lost"], r["worst_added_visits"]) for r in rows],
                         [("52", "1051"), ("156", "1025")])
        self.assertEqual([self.match("FM", age_days=90, term_years=5, maintenance="1.0",
                                     annual_tasks=400, fallback_cap=300, fallback_usd=25, start_day=k)["choice"]
                          for k in (0, 1, 46)], ["A", "B", "hold"])

    def test_january_cases(self):
        self.assertEqual([self.match("CH", setting=s)["missed"]
                          for s in ("all numbers", "all plus scope", "all full")], ["5", "2", "0"])
        minima = []
        for way in ("lower", "upper"):
            closes = [Decimal(self.match("LH", order="any", disclosure="quarters", endpoint=way, month=m)["close_usd"])
                      for m in range(1, 17)]
            minima.append(min(closes))
            self.assertEqual(closes[-1], Decimal("40131.20"))
        self.assertEqual(minima, [Decimal("-9164.40"), Decimal("4710.60")])

    def test_links_and_regeneration(self):
        self.assertEqual((guide.HERE / "directory.md").read_bytes(), guide.render().encode("utf-8"))
        for p in guide.HERE.glob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", p.read_text()):
                if not link.startswith("https://"):
                    self.assertTrue((guide.HERE / link).is_file(), (p.name, link))


if __name__ == "__main__":
    unittest.main()
