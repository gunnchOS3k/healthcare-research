"""Separate binary-state reconstruction of every recovery case and decision ceiling."""
import csv
import itertools
import math
import unittest
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import reports

HERE = Path(__file__).resolve().parent
GROUPS = (15, 240, 3840)
FAILURES = {'none': 0, 'first': 1, 'last': 2}
RULES = ('oldest', 'certified', 'provisional', 'fallback')


def rows(name):
    with (HERE / 'results' / (name + '.csv')).open() as stream:
        return list(csv.DictReader(stream))


def mask(values):
    return sum(1 << p for p in values)


def indices(m):
    return [i for i in range(12) if m & (1 << i)]


def parse(field):
    return mask(map(int, field.split('|'))) if field else 0


def rotate(base, offset):
    return ((base << offset) | (base >> (12 - offset))) & 4095


def cases(style, notice_count):
    if style == 'Census':
        masks = [m for m in range(4096) if bin(m).count('1') == 4]
    else:
        base = 15 if style == 'Burst' else 85
        masks = [rotate(base, i) for i in range(12)]
    withheld = [rotate(15, i) for i in range(12)] if notice_count else [0]
    return itertools.product(masks, withheld)


@lru_cache(None)
def act(visible, block, t, grace, rule):
    available = [p for p in indices(visible) if grace + 4 * (p // 4 + 1) - 1 >= t]
    if rule != 'oldest':
        candidates = []
        for p in available:
            others = [k for k in available if p // 4 == k // 4 and k != p]
            if rule != 'provisional' and block & GROUPS[p // 4]:
                continue
            if not others:
                return p
            if len(others) == 1 and t == 12 and (p >= 4 or grace == 12):
                candidates.append(p)
        if candidates:
            return candidates[0]
        if rule != 'fallback':
            return -1
    return available[0] if available else -1


def oracle(m, uncertain, grace, fail, rule):
    first = act(m & ~uncertain, uncertain, 12, grace, rule)
    left = m if first < 0 or fail == 1 else m ^ (1 << first)
    last = act(left, 0, 13, grace, rule)
    final = left if last < 0 or fail == 2 else left ^ (1 << last)
    gained = [i for i, b in enumerate(GROUPS) if m & b and not (final & b)]
    lag = sum((13 if left & GROUPS[i] else 12) - (4 * i + 3) for i in gained)
    used = [q for q in (first, last) if q >= 0]
    failures = int((fail == 1 and first >= 0) or (fail == 2 and last >= 0))
    unresolved = sum(1 for q in used if final & GROUPS[q // 4])
    return (first, last, len(gained), len(used), failures, unresolved, lag)


@lru_cache(None)
def value(m, first, grace, fail):
    """Choose every possible last action, including idle, count reports directly."""
    left = m
    if first >= 0 and fail != 1:
        left ^= 1 << first
    eligible = [p for p in indices(left) if p >= 4 or grace == 12]
    gains = []
    for last in [-1] + eligible:
        after = left ^ (1 << last) if last >= 0 and fail != 2 else left
        gains.append(sum(1 for g in GROUPS if m & g and not (g & after)))
    return max(gains)


class Recovery(unittest.TestCase):
    def test_history(self):
        reports.verify()
        self.assertEqual([r[1:] for r in reports.originals()],
                         [(504, 5), (42, 7), (168, 13), (2016, 15)])
        for n in range(7):
            possibilities = list(itertools.combinations(range(12), n))
            for k in (2, 3, 4):
                counts = [sum(bin(mask(a) & g).count('1') <= 4 - k for g in GROUPS)
                          for a in possibilities]
                formula = sum(math.comb(4, i) * math.comb(8, n - i)
                              for i in range(min(n, 4 - k) + 1))
                self.assertEqual(sum(counts), 3 * formula)

    def test_two_witnesses_and_failures(self):
        for lost, delayed, which, scores in [(3, 9, 'last', (1, 0, 1, 1)), (2, 3, 'none', (1, 0, 1, 1))]:
            a, b = [reports.sets('Burst')[i] for i in (lost, delayed)]
            result = [reports.replay(a, b, 12, r, which) for r in RULES]
            self.assertEqual(tuple(z.gain for z in result), scores)
        for missing in reports.sets('Census'):
            for rule in RULES:
                self.assertEqual(reports.replay(missing, frozenset(), 12, rule, 'both').gain, 0)
        again = reports.replay(frozenset([0, 4, 5, 6]), frozenset(), 12, 'certified', 'first')
        self.assertEqual((again.first, again.last, again.failures, again.gain), (0, 0, 1, 1))
        expired = reports.replay(frozenset([0, 4, 5, 6]), frozenset(), 9, 'certified', 'first')
        self.assertEqual((expired.first, expired.last, expired.gain), (0, -1, 0))

    def test_all_rules_and_aggregates(self):
        metrics, pairs, strata = {}, {}, {}
        for style, grace, width, fail in itertools.product(('Burst', 'Spread', 'Census'), (12, 9),
                                                            (0, 4), FAILURES):
            key = (style, str(grace), str(width), fail)
            summary = {r: [0, 0, 0, 3, 0, 0, 0, 0, 0, 0] for r in RULES}
            comparison = defaultdict(lambda: [0] * 9)
            for m, block in cases(style, width):
                initial = sum(not (m & g) for g in GROUPS)
                scores = []
                for policy in RULES:
                    first, last, gain, used, lost, unresolved, delay = oracle(
                        m, block, grace, FAILURES[fail], policy)
                    scores.append(gain)
                    acc = summary[policy]
                    for i, x in enumerate((1, initial, gain, initial + gain, initial + gain, used,
                                           2 - used, lost, unresolved, delay)):
                        acc[i] = min(acc[i], x) if i == 3 else acc[i] + x
                c = scores[1] - scores[0]
                for k in ('total', str(bin(m & block).count('1'))):
                    for i, v in enumerate((1, *scores, c, c > 0, c == 0, c < 0)):
                        comparison[k][i] += v
            for name, acc in summary.items():
                acc[4] = round(acc[4] / acc[0], 6)
                metrics[(*key, name)] = tuple(map(str, acc))
            pairs[key] = tuple(map(str, comparison.pop('total')))
            for h, a in comparison.items():
                strata[(*key, h)] = tuple(map(str, a))
        for name, target, width in [('metrics', metrics, 5), ('pairs', pairs, 4), ('by_hidden', strata, 5)]:
            observed = [tuple(r.values()) for r in rows(name)]
            self.assertEqual(len(observed), len(target))
            self.assertEqual({r[:width]: r[width:] for r in observed}, target)

    def test_observation_consistency(self):
        lookup = {}
        entries = rows('examples')
        self.assertEqual(len(entries), 2 * 2 * 13 * 12 * 3 * 4)
        for r in entries:
            m = parse(r['loss'])
            j = int(r['notice_start'])
            block = rotate(15, j) if j >= 0 else 0
            seen = parse(r['confirmed_at_12'])
            self.assertEqual(seen, m & ~block)
            choice = int(r['tick12'])
            key = r['rule'], seen, block, r['grace']
            self.assertEqual(lookup.setdefault(key, choice), choice)
            self.assertEqual(oracle(m, block, int(r['grace']), FAILURES[r['failed_slot']], r['rule']),
                             tuple(int(r[f]) for f in ['tick12', 'tick13', 'rescues', 'attempts',
                                  'failed_attempts', 'unresolved_attempts', 'rescue_delay_ticks']))

    def test_exhaustive_last_action_ceilings(self):
        expected = {}
        for r in rows('limits'):
            shape, n, width = (r['shape'], int(r['grace']), int(r['hidden_notices']))
            scores = defaultdict(Counter)
            best, counts = Counter(), Counter()
            for m, b in cases(shape, width):
                known = m & ~b
                key = (shape, n, width, b, known)
                for failure in (0, 1, 2):
                    values = {a: value(m, a, n, failure) for a in [-1] + indices(known)}
                    scores[key].update(values)
                    best[key] += max(values.values())
                    counts[key] += 1
            attainable = 0
            for key, totals in scores.items():
                action = min(a for a in totals if totals[a] == max(totals.values()))
                expected[key] = (counts[key], action, totals[action], best[key])
                attainable += totals[action]
            upper = sum(best.values())
            self.assertEqual((sum(counts.values()), len(scores), attainable, upper, upper - attainable),
                             tuple(int(r[x]) for x in ('frames', 'information_sets', 'same_information',
                                                       'hindsight', 'gap')))
            self.assertGreaterEqual(attainable, max(int(r[x]) for x in RULES))
        for r in rows('choices'):
            key = (r['shape'], int(r['grace']), int(r['hidden_notices']), parse(r['withheld']),
                   parse(r['visible_losses']))
            self.assertEqual(expected.pop(key), tuple(int(r[x]) for x in
                             ('frames', 'action12', 'possible', 'hindsight')))
        self.assertEqual(expected, {})

    def test_byte_rebuild(self):
        with TemporaryDirectory(dir=HERE) as temp:
            folder = Path(temp)
            reports.build(folder)
            self.assertEqual({p.name: p.read_bytes() for p in folder.glob('*.csv')},
                             {p.name: p.read_bytes() for p in (HERE / 'results').glob('*.csv')})


if __name__ == '__main__':
    unittest.main()
