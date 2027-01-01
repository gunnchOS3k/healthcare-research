"""Five numerical reconstructions from zipped inputs and published exercise rules.

No answer scripts, intermediate ledgers or output tables are read. The constants
at the bottom are independent checks against the previously displayed anchors.
"""
import csv
from fractions import Fraction
from functools import lru_cache
from io import StringIO
from itertools import combinations_with_replacement, product
import json
from pathlib import Path
from random import Random
from unittest import TestCase, main
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent


def read(kit, filename):
    with ZipFile(ROOT / (kit + ".zip")) as archive:
        text = archive.read("inputs/" + filename).decode("utf-8-sig")
    if filename.endswith(".json"):
        return json.loads(text)
    return list(csv.DictReader(StringIO(text)))


def timing(endpoints, phase, restart):
    """Fixed 2-minute reviews and 4 fragments per competing task."""
    # The original twelve windows are illustrative. The hour is a new design.
    holds = {(int(point["minute"]) - 1 + phase) % 60 + 1 for point in endpoints
             if int(point["received"] or 0) < 57}
    reviews = [(m * 60, [s * 60 for s in (m-1, m) if s in holds])
               for m in range(2, 61, 2)]
    work = [(360 * k, part) for k in range(1, 11) for part in range(4)]
    clock = active = 0
    interrupted = False
    tasks, held = [], []
    while reviews or work:
        clock = max(clock, min(q[0][0] for q in (reviews, work) if q))
        if reviews and reviews[0][0] <= clock:
            _, endpoints = reviews.pop(0)
            span = 15 + 5*2 + 25*len(endpoints)
            # A nonzero next fragment number identifies a partially served job.
            interrupted = bool(work and work[0][1] != 0)
            held.extend(clock + span - point for point in endpoints)
        else:
            release, part = work.pop(0)
            span = 30 + restart * interrupted
            interrupted = False
            if part == 3:
                tasks.append(clock + span - release)
        clock += span
        active += span
    if (len(tasks), len(held)) != (10, 12):
        raise ValueError("Dropped obligation")
    passed = active <= 3600 and clock <= 3960 and max(held) <= 180 and max(tasks) <= 360
    return passed, sum(t > 360 for t in tasks), max(tasks), max(held), active


def rosters():
    """Search by cached position calendars, using day-local task service lists."""
    rows = read("relief_roster", "arrivals.csv")
    counts = {(x["department"], int(x["day"]), int(x["hour"]), role): int(x[role])
              for x in rows for role in ("RN", "PCT")}

    @lru_cache(None)
    def workload(dept, role, first, late):
        work = []
        for day in range(first, first + 7):
            id_today = 0
            for hour in range(1, 13):
                n = counts[dept, day, hour, role] + (2 if late and hour >= 11 else 0)
                work.append([2 + (id_today+j) % 3 for j in range(n)])
                id_today += n
        return work

    @lru_cache(None)
    def position(dept, role, first, late, starts, pause):
        waiting, arrived, crossed = [], 0, 0
        for i, fresh in enumerate(workload(dept, role, first, late)):
            h = i % 12 + 1
            arrived += len(fresh)
            waiting.extend(fresh)
            full = 1 + sum(s <= h < s+4 for s in starts)
            for slot in range(12):
                if not waiting:
                    break
                staff = full - int(h == pause and slot < 6)
                # Each worker serves a different task in this five-minute slot.
                waiting[:staff] = [n-1 for n in waiting[:staff] if n > 1]
            crossed += len(waiting)
        return arrived, crossed, sum(waiting) * 5

    def score(template, first, late):
        rn, p1, p2, rb, pb = template
        return [position(dept, role, first, late, starts, pause)
                for dept in ("West", "East")
                for role, starts, pause in (("RN", (rn,), rb), ("PCT", (p1,p2), pb))]

    ranked = []
    for rn, pair, rb, pb in product(range(1,10), combinations_with_replacement(range(1,10),2),
                                    range(5,9), range(5,9)):
        if rb == pb or not rn <= rb < rn+4 or not any(s <= pb < s+4 for s in pair):
            continue
        plan = (rn, *pair, rb, pb)
        training = [score(plan, 1, late) for late in (False, True)]
        pooled = max(Fraction(sum(t for n,t,m in s), sum(n for n,t,m in s)) for s in training)
        worst = max(Fraction(t,n) for s in training for n,t,m in s)
        terminal = sum(m for s in training for n,t,m in s)
        ranked.append((pooled, worst, terminal, plan))
    winners = [min(ranked)[3], min((w,p,m,t) for p,w,m,t in ranked)[3]]
    out = []
    for winner in winners:
        held = score(winner, 8, True)
        out.append((winner, sum(n for n,t,m in held), sum(t for n,t,m in held),
                    sum(m for n,t,m in held), sum(t for n,t,m in held[:2]),
                    sum(t for n,t,m in held[2:])))
    return out


def supplies():
    """Lost units equal the running maximum of cumulative demand minus receipts."""
    cfg = read("supply_joint", "inputs.json")
    horizon, lot = cfg["days"], cfg["lot"]
    normal = cfg["normal_days"]
    start = cfg["initial_units"]
    probability = cfg["delay_probability"]
    result = {h: [0, 0, 0, 0] for h in (0, 0.9)}
    for r in range(1200):
        demand, a, b, copy, persist = (Random(12100000 + 5*r + j) for j in range(5))
        draws, cumulative = [], []
        requested = 0
        for day in range(horizon):
            requested += demand.randint(cfg["demand_low"], cfg["demand_high"])
            cumulative.append(requested)
            plan = start + len(draws)*lot - requested
            if day < horizon-normal and plan <= 70 and (len(draws)+1)*lot*10 <= 12000:
                draws.append((day, a.random(), b.random(), copy.random(), persist.random()))
        for h, totals in result.items():
            # Copying is zero in both guided arms. Still consume the copy stream.
            due = [[0] * (horizon+cfg["extra_days"]+normal) for _ in range(2)]
            flags = None
            for day, u, v, _, keep in draws:
                if flags is None or keep >= h:
                    flags = u < probability, v < probability
                da, db = [day + normal + delayed * cfg["extra_days"] for delayed in flags]
                due[0][da] += lot
                due[1][da] += lot//2
                due[1][db] += lot//2
            for arm, incoming in enumerate(due):
                supply, deficit = start, 0
                for requests, units in zip(cumulative, incoming):
                    supply += units
                    if requests - supply > deficit:
                        totals[arm] += 1
                        deficit = requests - supply
                if arm == 1:
                    totals[2] += 100*deficit > 2*requested
                    totals[3] += deficit
    return result


def overflow(allow_once):
    days = {i: [] for i in range(1,401)}
    for item in read("overflow", "blocks.csv"):
        day, pos, procedure, recovery = (int(item[k]) for k in
                                        ("day", "position", "procedure_min", "recovery_min"))
        days[day].append((pos, procedure, recovery))
    unresolved = extra = deferrals = completed = 0
    carry = []
    for day, new in days.items():
        if not new or sorted(x[0] for x in new) != list(range(1,len(new)+1)):
            raise ValueError("Missing original booking position")
        room = bed = 0
        spare = allow_once
        tasks, carry = carry + sorted(new), []
        for offset, record in enumerate(tasks):
            _, span, recovery = record
            target = offset * 95
            start = max(room, target)
            if start > 410 or start - target > 45:
                carry.append(record)
                deferrals += 1
                continue
            completed += 1
            finish = start + span
            if spare and finish < bed:
                spare = False
                room = finish + 10
            else:
                transfer = max(finish, bed)
                room = transfer + 10
                bed = transfer + recovery
        extra += max(0, room-480)
        if day % 2 == 0:
            unresolved += len(carry)
            carry = []
    if completed + unresolved != sum(map(len, days.values())):
        raise ValueError("Lost booking")
    return completed + unresolved, unresolved, extra, deferrals


def grants(conflict):
    """Construct a month from independent X and Y seats, then concatenate months."""
    files = {r["id"]:r for r in read("grant_calendar", "proposals.csv")}
    limits = read("grant_calendar", "limits.json")
    if 84 not in limits["monthly_hours"] or 130000 not in limits["budgets_usd"]:
        raise ValueError("Guided ceilings absent")
    specialties = {"X": ("access", "workforce"), "Y": ("operations", "informatics", "methods")}
    def cost(names, field):
        return sum(int(files[name][field]) for name in names)

    choices = []
    for month in range(1, limits["months"]+1):
        slots = {"X":[""], "Y":[""]}
        for name, f in files.items():
            if not int(f["ready"]) <= month <= int(f["latest"]):
                continue
            for who, topics in specialties.items():
                if (who == "X" and month == 1) or (who == "Y" and name == "B" and conflict):
                    continue
                if any(f[t] == "1" for t in topics):
                    slots[who].append(name)
        choices.append([x+y for x,y in product(slots["X"], slots["Y"])
                        if (not x or x != y) and cost(x+y, "hours") <= 84])
    feasible, calendars, assignments = set(), set(), 0
    for per_month in product(*choices):
        letters = "".join(per_month)
        if len(set(letters)) != len(letters) or cost(letters, "internal_usd") > 130000:
            continue
        feasible.add("".join(sorted(letters)))
        calendars.add(tuple("".join(sorted(m)) for m in per_month))
        assignments += 1
    def rank(plan):
        covered = {p for f in plan for topics in specialties.values() for p in topics if files[f][p] == "1"}
        return -len(covered), -cost(plan, "award_usd"), cost(plan, "internal_usd"), plan
    winner = min(feasible, key=rank)
    return len(feasible), len(calendars), assignments, winner, cost(winner, "internal_usd")


class ClockPackets(TestCase):
    def test_guided_pairs_identified_in_each_lesson(self):
        for kit, metric, first, second in (
            ("workflow_timing", "passing_phases", "2 120 review 30 5", "2 120 review 30 15"),
            ("relief_roster", "deferred", "second late cycle aggregate", "second late cycle group"),
            ("supply_joint", "days_mean", "0 0", "0 0.9"),
            ("overflow", "unresolved", "10 15 one", "10 15 once"),
            ("grant_calendar", "feasible_plans", "130000 84 none absence", "130000 84 none joint"),
        ):
            with self.subTest(kit=kit), ZipFile(ROOT / (kit + ".zip")) as archive:
                lesson = archive.read("lesson.md").decode("utf-8")
                self.assertIn(metric, lesson)
                lines = [x for x in lesson.splitlines() if x.startswith(("- A · ", "- B · "))]
                pairs = [" ".join(k.split(" = ")[-1] for k in x.split(" · ")[1:]) for x in lines]
                self.assertEqual(pairs, [first, second])

    def test_interruptions(self):
        rows = read("workflow_timing", "windows.csv")
        self.assertTrue({"expected_packets", "received_packets", "end_min"}.issubset(rows[0]))
        self.assertEqual(len(rows), 12)
        endpoints = read("workflow_timing", "endpoints.csv")
        self.assertEqual([(int(r["minute"]),int(r["expected"]),r["received"]) for r in endpoints],
                         [(m,60,"" if m<=6 else "55" if 31<=m<=36 else "60") for m in range(1,61)])
        for restart, expected in [(5,(60,0,355,160,2270)), (15,(50,18,375,160,2340))]:
            p, missed, tasks, reviews, work = zip(*(timing(endpoints,phase,restart) for phase in range(60)))
            self.assertEqual((sum(p),sum(missed),max(tasks),max(reviews),max(work)), expected)

    def test_rosters(self):
        self.assertEqual(len(read("relief_roster", "rosters.csv")), 6)
        first, second = rosters()
        self.assertEqual(first[:4], ((6,6,9,8,7),1756,2255,635))
        self.assertEqual(second[:4], ((5,6,9,8,7),1756,2207,655))
        self.assertEqual((second[4]-first[4], second[5]-first[5]), (-118,70))

    def test_suppliers(self):
        arms = supplies()
        self.assertEqual(arms, {0:[3670,2533,400,23315], 0.9:[3133,2561,227,20377]})
        mean = {h: Fraction(s - a, 1200) for h,(a,s,_,_) in arms.items()}
        self.assertEqual(mean[0.9]-mean[0], Fraction(113,240))

    def test_overflow(self):
        self.assertEqual(overflow(False), (1995,414,4324,645))
        self.assertEqual(overflow(True), (1995,191,5522,307))

    def test_grants(self):
        self.assertEqual(grants(False), (136,381,588,"BCEG",127000))
        self.assertEqual(grants(True), (112,287,419,"ACDF",128000))


if __name__ == "__main__":
    main()
