"""Read-only replay of WR-03 and exploratory paired archive queries. Python 3.10+."""
import csv
import hashlib
import io
import math
import random
import statistics
import zipfile
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent.parent / "movement"
LATER = HERE.parent / "movement_tasks"
WIDTHS = {"usual": (20,) * 10, "slow": (30,) * 10, "fast": (12,) * 10,
          "vary": (12, 28) * 5}
OFFSETS = (0, 10, 20, 40)
BUDGETS = (0, 1, 5, 10, 20, 40)
ALL = (1 << 10) - 1


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def frozen():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        checksum, name = line.split("  ", 1)
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == checksum, name)


def rows(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f)


def save(path, data):
    data = list(data)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        for r in data:
            require(set(r) == set(data[0]), r)
            w.writerow(r)


def span(a, b):
    """Integer sample mask for [a, b)."""
    return (1 << b) - (1 << a)


def bits(values):
    return sum(1 << i for i, high in enumerate(values) if high)


@lru_cache(None)
def layout(widths):
    out, a = [], 0
    for w in widths:
        wave = [math.sin(math.pi * (i + .5) / w) for i in range(w)]
        core = bits(.8 * x - .0400005 > .5 for x in wave) << a
        outer = bits(1.2 * x + .0400005 > .5 for x in wave) << a
        require(core > 0 and core & ~outer == 0, w)
        out.append((span(a, a + w), core, outer))
        a += w
    return tuple(out)


def records():
    folder = SOURCE / "WR-03" / "inputs"
    ys = defaultdict(list)
    for r in rows(folder / "signals.csv"):
        y = ys[r["trace"]]
        require(len(y) == int(r["sample"]), r)
        y.append(float(r["value"]))
    labels = list(rows(folder / "labels.csv"))
    labels_by_id = {r["trace"]: (int(r["truth"]), int(r["samples"])) for r in labels}
    mapping = [r for r in rows(LATER / "scoring_key.csv") if r["project"] == "WR-03"]
    masked = {r["original"]: r["trace"] for r in mapping}
    require(len(labels) == len(ys) == len(masked) == len(mapping) == 240, "population")
    require(set(ys) == set(masked) == set(labels_by_id), "identity")
    opaque = {t: ys[k] for k, t in masked.items()}
    with zipfile.ZipFile(LATER / "Practice.zip") as existing:
        with existing.open("WR-03/signals.csv") as f:
            seen = Counter()
            for r in csv.DictReader(io.TextIOWrapper(f)):
                t = r["trace"]
                require(int(r["sample"]) == seen[t] and
                        opaque[t][seen[t]] == float(r["value"]), r)
                seen[t] += 1
            require(len(opaque) == 240 and seen == {t: len(y) for t, y in opaque.items()}, "practice")
    # Count variates in the original script. No peak extraction or signal-derived labels.
    rng = random.Random(72003)
    for pace, widths in WIDTHS.items():
        n = sum(widths)
        for t in range(60):
            k = f"{pace}-{t}"
            silent = rng.randrange(10) if t >= 30 else -1
            truth = ALL if silent == -1 else ALL ^ (1 << silent)
            for _ in range(n + truth.bit_count()):
                rng.random()
            y = ys[k]
            require(len(y) == n and labels_by_id[k] == (truth.bit_count(), n), k)
            a = 0
            for j, w in enumerate(widths):
                for i in range(w):
                    s = 0 if j == silent else math.sin(math.pi * (i + .5) / w)
                    require(.8 * s - .0400005 <= y[a + i] <= 1.2 * s + .0400005, (k, a + i))
                a += w
            yield k, masked[k], pace, truth, y


def compare(path, calculated, keys):
    count = 0
    for original in rows(path):
        key = tuple(original.pop(k) for k in keys)
        new = calculated.pop(key)
        require(original.keys() == new.keys(), (path, key))
        for k, v in new.items():
            if isinstance(v, float):
                require(abs(float(original[k]) - v) <= .00000051, (path, key, k, original[k], v))
            else:
                require(str(v) == original[k], (path, key, k, original[k], v))
        count += 1
    require(not calculated, path)
    return {"source": path.relative_to(HERE.parent.parent).as_posix(), "rows_checked": count,
            "mismatches": 0}


def replay(samples):
    logs, pairs = {}, {}
    baselines, repeated = defaultdict(list), defaultdict(Counter)
    for name, _, pace, truth, y in samples:
        known = truth.bit_count()
        peaks = [max(g, key=lambda i: y[i]) for high, g in groupby(
            range(len(y)), lambda i: y[i] > .5) if high]
        dt = [(j - i) / 20 for i, j in zip(peaks, peaks[1:])]
        scores = {"count": 1 - abs(len(peaks) - 10) / 10,
                  "pace": 1 - sum(abs(d - 1) for d in dt) / len(dt),
                  "relative": 1 - statistics.pstdev(dt) / statistics.mean(dt)}
        for rule, score in scores.items():
            setting = pace + "-" + rule
            value = max(0., score)
            logs[setting, name] = dict(known=known, score=value, flagged=int(value < .95))
            baselines[setting].append((known, value))
        for gain, width, rule in product((100, 80, 65), (0, 1, 2), ("split", "bridge")):
            key = (pace, str(gain), str(width), rule)
            counts = []
            for phase in (0, 5):
                sequence = []
                for i, v in enumerate(y):
                    lost = phase <= i % 10 < phase + width
                    if rule == "bridge" and lost:
                        continue  # each periodic loss is at most two samples
                    sequence.append(not lost and v * (gain / 100) > .5)
                counts.append(sum(h for h, _ in groupby(sequence)))
            a, b = counts
            pair = ("both" if a == b == known else "one" if known in counts else
                    "same_wrong" if a == b else "different_wrong")
            pairs[key + (name,)] = dict(known=known, count_a=a, count_b=b, paired=pair)
            obs = repeated[key]
            obs["trials"] += 1
            obs[pair + ("_correct" if pair in ("one", "both") else "")] += 1
            obs["identical"] += a == b
            obs["mean_abs_diff"] += abs(a - b)
            obs["both_complete"] += known == 10 and pair == "both"
            obs["both_omission"] += known == 9 and pair == "both"
            for tag, c in zip(("a", "b"), counts):
                obs[tag + "_unresolved"] += c not in (9, 10)
                obs[tag + "_false"] += c == 9 and known == 10
                obs[tag + "_missed"] += c == 10 and known == 9
    summary = {}
    for setting, values in baselines.items():
        f = sum(v < .95 and k == 10 for k, v in values)
        d = sum(v < .95 and k == 9 for k, v in values)
        summary[setting,] = dict(trials=len(values), complete_flagged=f, drops_detected=d,
                                 correct_pct=(30 - f + d) * 100 / len(values),
                                 mean_score=statistics.mean(v for _, v in values))
    for c in repeated.values():
        for key in ("both_correct", "one_correct", "same_wrong", "different_wrong"):
            c[key] += 0
        c["mean_abs_diff"] /= c["trials"]
    keys = ("pace", "gain_pct", "lost_per_ten", "rule")
    return [compare(SOURCE / "results/consistency.csv", logs, ("setting", "trace")),
            compare(SOURCE / "results/WR-03.csv", summary, ("setting",)),
            compare(LATER / "results/repeats.csv", pairs, keys + ("trace",)),
            compare(LATER / "results/WR-03.csv", repeated, keys)]


def run_starts(high, plan):
    start = high & ~(high << 1)
    return start.bit_count(), bits(start & m for m, _, _ in plan)


def assess(high, seen, plan, guard):
    """Observe only retained binary readings. Return assignment, veto and required interval."""
    y = high & seen
    low = seen & ~high
    active, first, last, n = 0, 0, 0, 0
    for j, (mask, core, outer) in enumerate(plan):
        if y & mask:
            if guard and ((y & mask & ~outer) or (low & core)):
                return 0, True, 0, 0
            active |= 1 << j
        elif not seen & core:
            if not n:
                first = core.bit_length() - 1
            last = (core & -core).bit_length() - 1
            n += 1
    if n == 1:
        first = last
    return active, False, first, last + 1 if n else 0


def main(out):
    frozen()
    samples = list(records())
    out.mkdir(exist_ok=True)
    save(out / "controls.csv", replay(samples))
    save(out / "reference.csv", (dict(trace=k, practice_id=masked, pace=pace, samples=len(y),
        events=t.bit_count(), omitted_index="" if t == ALL else (ALL ^ t).bit_length() - 1)
        for k, masked, pace, t, y in samples))
    evidence, needs, coverage, witnesses = [], [], [], {}
    for pace, widths in WIDTHS.items():
        n = sum(widths)
        full = span(0, n)
        layout_true = layout(widths)
        clocks = {"trusted": (layout_true, True)}
        if pace == "vary":
            clocks.update(uniform_naive=(layout(WIDTHS["usual"]), False),
                          uniform_guarded=(layout(WIDTHS["usual"]), True))
        for d in OFFSETS:
            key = dict(pace=pace, separation=d)
            hist = defaultdict(Counter)
            totals = Counter()
            for name, masked, p, truth, y in samples:
                if p != pace:
                    continue
                high = bits(v > .5 for v in y)
                known = truth.bit_count()
                views = [run_starts(high & ~span(i, i + 40), layout_true) for i in range(n - 39)]
                for c in range(40, n - 39):
                    x = c - 20 - d // 2
                    a, av = views[x]
                    b, bv = views[x + d]
                    seen = full ^ span(x + d, x + 40)
                    pooled, pv = run_starts(high & seen, layout_true)
                    equal_bad_slots = a == b == known and (av != truth or bv != truth)
                    totals.update(dict(cases=1, ten=int(known == 10), nine=int(known == 9),
                        equal=int(a == b), equal_wrong=int(a == b != known),
                        equal_nine_on_ten=int(a == b == 9 and known == 10),
                        equal_ten_on_nine=int(a == b == 10 and known == 9),
                        equal_correct=int(a == b == known), masked_error=int(equal_bad_slots),
                        pooled_count_exact=int(pooled == known),
                        pooled_slots_exact=int(pooled == known and pv == truth)))

                    def witness(tag, clock="split", lo=0, hi=0, assigned=None):
                        wk = (pace, d, tag, clock)
                        if wk not in witnesses:
                            witnesses[wk] = dict(**key, case=tag, policy=clock, trace=name,
                                practice_id=masked, center=c, gap_a_start=x, gap_b_start=x + d,
                                expected=f"{truth:010b}"[::-1], count_a=a, count_b=b,
                                pooled=pooled, read_start=lo, read_stop=hi,
                                assigned="" if assigned is None else f"{assigned:010b}"[::-1])

                    if a == b == 9 and known == 10:
                        witness("equal_false_omission")
                    if a == b == 10 and known == 9:
                        witness("equal_false_complete")
                    if equal_bad_slots:
                        witness("equal_count_wrong_slots")
                    for clock, (plan, guarded) in clocks.items():
                        assigned, veto, lo, hi = assess(high, seen, plan, guarded)
                        require(0 <= hi - lo <= 40 - d and not span(lo, hi) & seen, (name, c, d))
                        outcome = "initial_veto" if veto else ""
                        if not veto and hi > lo:
                            assigned, veto, ll, hh = assess(high, seen | span(lo, hi), plan, guarded)
                            require(ll == hh, "unresolved after archive read")
                            if veto:
                                outcome = "post_veto"
                            elif hi - lo > 10:
                                witness("long_read", clock, lo, hi, assigned)
                        if not outcome:
                            outcome = ("exact" if assigned == truth else
                                       "displaced" if assigned.bit_count() == known else "count_error")
                            if outcome != "exact":
                                witness(outcome, clock, lo, hi, assigned)
                        hist[clock][known, hi - lo, outcome] += 1
            evidence.append(dict(**key, **totals))
            for clock, counts in hist.items():
                scenario = dict(**key, policy=clock)
                maximum = max((w for (_, w, status) in counts if status != "initial_veto"), default=-1)
                for (known, width, status), hits in sorted(counts.items()):
                    needs.append(dict(**scenario, events=known, needed=width, after_full_read=status,
                                      cases=hits))
                for budget in BUDGETS:
                    stats = Counter()
                    for (known, width, status), hits in counts.items():
                        if width > budget:
                            stats["over_budget"] += hits
                            continue
                        stats["reads"] += hits * int(width > 0)
                        stats["samples_read"] += hits * width
                        label = status if status != "exact" else status + str(known)
                        stats[label] += hits
                    coverage.append(dict(**scenario, budget=budget, cases=totals["cases"],
                        **{k: stats[k] for k in ("initial_veto", "over_budget", "reads", "samples_read",
                           "post_veto", "exact9", "exact10", "count_error", "displaced")},
                        max_need=maximum))
    save(out / "agreement.csv", evidence)
    save(out / "coverage.csv", coverage)
    save(out / "needs.csv", needs)
    save(out / "witnesses.csv", witnesses.values())


if __name__ == "__main__":
    main(HERE / "results")
