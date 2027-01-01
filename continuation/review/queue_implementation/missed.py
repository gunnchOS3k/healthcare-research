"""Post-design sensitivity. The audit can fail to detect a false zero."""
import hashlib
from statistics import fmean, stdev
import audit_queue as q


def run(out):
    for line in (q.ROOT / "sensitivity.sha256").read_text().splitlines():
        sha, name = line.split("  ", 1)
        q.require(hashlib.sha256((q.ROOT / name).read_bytes()).hexdigest() == sha, name)
    paths, pairs = q.inputs()
    deltas = []
    regime, h, v = q.PRIMARY
    for draw in range(1, q.N + 1):
        perfect = q.one_day(regime, draw, paths, pairs, [])[2][h, v]
        arrivals = [(0 if i < 6 else t, d, b) for i, (t, d, b) in enumerate(q.requests(regime, draw))]
        # Always missed = same trigger as direct, after a lost v minutes.
        no_correction = [q.diff(q.solve(q.prepare(arrivals, h + v), o, None),
                                q.solve(q.prepare(arrivals, None), o, 0)) for o in (0, 3, 6)]
        failed = q.endpoints(no_correction[0], no_correction[1:], h + v, h + v)
        q.require(perfect[1][0] == failed[0], "truthful zero must be unchanged")
        deltas.append((perfect[0], perfect[1], failed))
    output = []
    for p in q.PROBS:
        def mix(arm):
            return [tuple((1 - p) * a + p * b for a, b in zip(d[arm][0], d[arm][1])) for d in deltas]
        direct, clean, miss = [mix(i) for i in (0, 1, 2)]
        baseline = fmean(x[0] for x in direct)
        g, b = fmean(x[0] for x in clean), fmean(x[0] for x in miss)
        region = q.strict_region((g, b), (g - baseline, b - baseline))
        for f in q.PROBS:
            vals = [tuple((1 - f) * a + f * b for a, b in zip(good, bad)) for good, bad in zip(clean, miss)]
            delta = [x[0] - y[0] for x, y in zip(vals, direct)]
            output.append(dict(stale_pct=int(100 * p), missed_pct=int(100 * f),
                **{name: fmean(z) for name, z in zip(q.METRICS, zip(*vals))},
                mcse=stdev(x[0] for x in vals) / 32, vs_direct=fmean(delta),
                vs_direct_mcse=stdev(delta) / 32, beats_both_f=region))
    q.write(out, output)


if __name__ == "__main__":
    run(q.ROOT / "failure.csv")
