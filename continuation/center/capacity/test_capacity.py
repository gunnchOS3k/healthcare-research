"""Independent ledger, resource, priority, inheritance and replay controls."""
import csv
import itertools
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import run


def table(name, directory=run.HERE / "results"):
    with (directory / (name + ".csv")).open(newline="") as f:
        return [{k: int(v) if v.lstrip("-").isdigit() else v for k, v in r.items()}
                for r in csv.DictReader(f)]


def which(data, key):
    return [r for r in data if r["setting"] == key]


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run.verify()
        cls.metrics = {s["setting"]: s for s in table("scenarios")}
        cls.logs = {name: table(name) for name in ("episodes", "office", "daily", "groups")}
        cls.fixed = table("discharges", run.OPS / "HA-04")
        cls.requests = table("requests", run.OPS / "HA-03")

    def cases(self):
        for key, summary in self.metrics.items():
            n, hour, order, burden, outage = key.split("-")
            params = int(n), int(hour), order, int(burden), int(outage)
            yield params, summary, *(which(data, key) for data in self.logs.values())

    def test_grid_and_feedback_projection(self):
        keys = {f"{a}-{b}-{c}-{d}-{e}" for a, b, c, d, e in itertools.product(
            (9, 16), (16, 19), ("first", "last"), (0, 30, 60), (0, 120))}
        self.assertEqual(keys, set(self.metrics))
        previous = run.HERE.parent / "feedback" / "results"
        for name in ("scenarios", "episodes", "office"):
            old, new = table(name, previous), table(name)
            for n, outage in itertools.product((9, 16), (0, 120)):
                inherited = which(old, f"{n}-posted-1-2-{outage}")
                self.assertTrue(inherited)
                current = which(new, f"{n}-16-first-0-{outage}")
                projection = [{k: r[k] for k in inherited[0] if k != "setting"} for r in current]
                self.assertEqual(projection, [{k: v for k, v in r.items() if k != "setting"}
                                              for r in inherited])
        for name in ("scenarios", *self.logs):
            data = table(name)
            for key in keys:
                if "-first-0-" in key:
                    left, right = which(data, key), which(data, key.replace("first", "last"))
                    self.assertEqual([dict(r, setting="") for r in left],
                                     [dict(r, setting="") for r in right])

    def test_flow_and_first_feasible_placement(self):
        for (n, *_), s, episodes, jobs, daily, groups in self.cases():
            by_id = {e["visit"]: e for e in episodes}
            people = self.fixed + self.requests[:n] + self.requests[16:]
            self.assertEqual(len(episodes), n + 12)
            self.assertEqual(set(by_id), {p["visit"] for p in people})
            releases = {i: 0 for i in range(1, 9)}
            for p in people:
                e = by_id[p["visit"]]
                if "room" in p:
                    self.assertEqual((e["arrival"], e["placed"], e["room"], e["clear"]),
                                     (0, 0, p["room"], p["clear"]))
                else:
                    t = max(p["arrival"], min(releases.values()))
                    room = min(i for i in releases if releases[i] <= t)
                    self.assertEqual((e["arrival"], e["placed"], e["room"], e["clear"]),
                                     (p["arrival"], t, room, t + p["stay"]))
                self.assertEqual(e["depart"], e["clear"] + max(p["forms"], p["transport"]))
                self.assertEqual(e["post"], e["release"])
                self.assertLessEqual(e["clean"], e["post"] - 15)
                releases[e["room"]] = e["post"]
            # Compute cleaning starts by fitting each departure into sorted shift windows.
            available = 0
            windows = [(1440*d + h*60, 1440*d + (h+8)*60) for d in range(len(daily))
                       for h in (7, 15)]
            for e in sorted(episodes, key=lambda r: (r["depart"], r["visit"])):
                ready = max(available, e["depart"])
                start = next(max(ready, a) for a, b in windows if max(ready, a) + 45 <= b)
                available = start + 45
                self.assertEqual((e["start"], e["clean"]), (start, available))
            self.assertEqual(s["boarders"], sum(e["placed"] > 1440 for e in episodes))
            self.assertEqual(s["days"], max(2, (max(releases.values()) + 1439)//1440))

    def test_priority_deadline_conflicts_and_time(self):
        for (_, hour, order, burden, outage), s, episodes, jobs, daily, groups in self.cases():
            ready = {e["visit"]: e["clean"] for e in episodes}
            posted, taught, checked = {}, set(), set()
            self.assertEqual(len(daily), s["days"])
            terminal = 0
            for d, day in enumerate(daily):
                base = d * 1440
                first = base + 60 * hour
                capacity = set(range(base + 480, base + 960, 15)) | set(range(first, first + 120, 15))
                capacity -= {base + 720, base + 735}
                unavailable = outage if d == 1 else 0
                capacity -= set(range(base + 540, base + 540 + unavailable, 15))
                reserved = first if order == "first" else first + 120 - burden
                desk = set(range(reserved, reserved + burden, 15))
                self.assertTrue(desk <= capacity)
                capacity -= desk
                queue = [j for j in jobs if j["day"] == d and j["job"] != "desk"]
                handoff = [j for j in jobs if j["day"] == d and j["job"] == "desk"]
                self.assertEqual([(r["start"], r["end"], r["visit"]) for r in handoff],
                                 [(reserved, reserved + burden, "")] if burden else [])
                if handoff:
                    self.assertTrue(base + 960 <= reserved < handoff[0]["end"] <= base + 1260)
                lesson, minutes = True, Counter()
                while capacity:
                    t = min(capacity)
                    can_teach = [v for v in posted if v not in taught]
                    can_post = sorted((time, v) for v, time in ready.items() if time <= t and v not in posted)
                    can_audit = [v for v in posted if v not in checked]
                    if (lesson and can_teach and base + 780 <= t <= base + 840
                            and set(range(t, t+60, 15)) <= capacity):
                        kind, v, length = "teach", can_teach[0], 60
                        taught.add(v)
                        lesson = False
                    elif can_post:
                        kind, v, length = "post", can_post[0][1], 15
                        posted[v] = t + length
                    elif can_audit and t+15 in capacity:
                        kind, v, length = "audit", can_audit[0], 30
                        checked.add(v)
                    else:
                        minutes["idle"] += 15
                        capacity.remove(t)
                        continue
                    job = queue.pop(0)
                    self.assertEqual((job["job"], job["visit"], job["start"], job["end"]),
                                     (kind, v, t, t + length))
                    minutes[kind] += length
                    capacity -= set(range(t, t+length, 15))
                self.assertFalse(queue)
                minutes.update({"desk": burden, "break": 30, "outage": unavailable})
                self.assertEqual(day["office_paid_min"], 600)
                self.assertEqual(sum(minutes.values()), 600)
                for k in ("idle", "teach", "audit", "post", "break", "desk", "outage"):
                    self.assertEqual(day[k + "_min"], minutes[k])
                terminal += sum(minutes[k] for k in ("teach", "audit", "post", "desk"))
                if d == 1:
                    self.assertEqual((s["unposted_at48"], s["academic_gap_at48"], s["classes48"]),
                                     (len(ready) - len(posted), len(ready) - len(checked), len(taught)))
            self.assertEqual(posted, {e["visit"]: e["post"] for e in episodes})
            self.assertEqual((s["terminal_min"], s["posts"], s["classes"], s["audits"], s["desk_min"]),
                             (terminal, len(posted), len(taught), len(checked), burden * len(daily)))

    def test_payroll_groups_and_cash(self):
        for _, s, episodes, jobs, daily, groups in self.cases():
            for j in jobs:
                self.assertEqual(j["fee_usd"], {"teach": 40, "audit": 8, "desk": 0, "post": 0}[j["job"]])
            self.assertEqual([g["group"] for g in groups], ["initial", "early", "late"])
            for prefix, g in zip("IEL", groups):
                people = [e for e in episodes if e["visit"].startswith(prefix)]
                work = [j for j in jobs if j["visit"].startswith(prefix)]
                costs = [len(people)*5, sum(40 for j in work if j["job"]=="teach"),
                         sum(8 for j in work if j["job"]=="audit")]
                self.assertEqual([g["kits_usd"], g["teaching_usd"], g["audit_usd"]], costs)
                self.assertEqual(g["direct_usd"], sum(costs))
                waits = [e["placed"] - e["arrival"] for e in people]
                self.assertEqual((g["visits"], g["wait_min"], g["max_wait_min"], g["receipts_usd"]),
                                 (len(people), sum(waits), max(waits), 100*len(people)))
                self.assertEqual(g["hold_min"], sum(e["release"]-e["clean"] for e in people))
            self.assertEqual(s["authorization_hold_min"], sum(g["hold_min"] for g in groups))
            self.assertEqual((s["early_min"], s["late_min"]), (groups[1]["wait_min"], groups[2]["wait_min"]))
            self.assertEqual(s["wait_min"], sum(g["wait_min"] for g in groups))
            self.assertEqual(s["direct_usd"], sum(g["direct_usd"] for g in groups))
            flows = Counter()
            for d, day in enumerate(daily):
                kits = sum(e["start"]//1440 == d for e in episodes)
                self.assertEqual((day["day"], day["clean_paid_min"], day["cleaning_min"]), (d, 960, 45*kits))
                pay = (16*30, 8*32, 2*48, 2*20, 25, 90 if d == 0 else 0)
                self.assertEqual(tuple(day[k+"_usd"] for k in ("clean_pay", "regular_pay", "relief_pay",
                                                                 "carts", "terminal", "launch")), pay)
                direct = kits * 5 + sum(j["fee_usd"] for j in jobs if j["day"] == d)
                self.assertEqual((day["shared_usd"], day["direct_usd"], day["spend_usd"]),
                                 (sum(pay), direct, sum(pay)+direct))
                receipt = sum(100 for e in episodes if e["post"]//1440 == d)
                self.assertEqual((day["receipt_day"], day["receipt_usd"]), (d+30, receipt))
                flows[d] -= day["spend_usd"]
                flows[d+30] += receipt
            balances = list(itertools.accumulate([1800] + [flows[d] for d in sorted(flows)]))
            self.assertEqual((s["bridge_usd"], s["settled_usd"]), (max(0, -min(balances)), balances[-1]))
            self.assertEqual(s["spend48_usd"], -flows[0] - flows[1])
            self.assertEqual(s["receipts_usd"], 100*len(episodes))
            self.assertEqual(s["shared_usd"], 897*len(daily)+90)
            self.assertEqual(s["spend_usd"], s["shared_usd"]+s["direct_usd"])
            self.assertEqual(s["spend_usd"], sum(d["spend_usd"] for d in daily))

    def test_paired_direction_and_identity(self):
        pairs = table("differences")
        self.assertEqual(Counter(p["contrast"] for p in pairs), {"later":24, "burden":32, "last":16})
        self.assertEqual(len({(p["setting"], p["comparator"]) for p in pairs}), len(pairs))
        for row in pairs:
            a, b = self.metrics[row["comparator"]], self.metrics[row["setting"]]
            axes = list(zip(a["setting"].split("-"), b["setting"].split("-")))
            self.assertEqual([i for i, pair in enumerate(axes) if pair[0] != pair[1]],
                             [{"later":1, "last":2, "burden":3}[row["contrast"]]])
            for k in set(row)-{"contrast", "comparator", "setting"}:
                self.assertEqual(row[k], b[k]-a[k])

    def test_rejections_and_reproduction(self):
        for i, invalid in enumerate((12, 18, "none", 90, 30)):
            trial = [9, 16, "first", 30, 0]
            trial[i] = invalid
            with self.assertRaises(ValueError):
                run.replay(*trial)
        with tempfile.TemporaryDirectory() as path:
            out = Path(path)
            run.main(out)
            self.assertEqual({p.name: p.read_bytes() for p in out.glob("*.csv")},
                             {p.name: p.read_bytes() for p in (run.HERE/"results").glob("*.csv")})
            with self.assertRaises(FileExistsError):
                run.main(out)
            (out / "drift").write_text("0"*64 + "  scenarios.csv\n")
            with self.assertRaisesRegex(ValueError, "Frozen file changed"):
                run.verify(out / "drift")


if __name__ == "__main__":
    unittest.main()
