"""Independent controls. Uses site queues and a forward reachable-state calculation."""
import csv
import unittest
from collections import deque
from decimal import Decimal, ROUND_HALF_UP
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import inventory

ROOT = Path(__file__).resolve().parent
A = (14, 10, 18, 6)
B = (8, 23, 10, 8)


def rows(file):
    with (ROOT / 'results' / (file + '.csv')).open() as f:
        return list(csv.DictReader(f))


def values(r, names):
    return tuple(int(r[k]) for k in names.split())


def constants(stress, i):
    a_in, b_in = ((6, 6), (10, 10), (13, 12), (7, 8))[i]
    if stress == 'delay' and i in (1, 2):
        a_in, b_in = [(0, 0), (23, 22)][i - 1]
    return a_in, b_in, (9, 15, 18, 14)[i], (8, 10, 10, 9)[i] // (2 if stress == 'half-B' else 1)


def alternative_choice(policy, stocks, slots, observed, cap):
    """Enumerate quantities left at A, then use successive filtering in place of tuple scoring."""
    options = []
    for at_a in range(sum(stocks) + 1):
        move = stocks[0] - at_a
        if abs(move) > cap:
            continue
        availability = (at_a, sum(stocks) - at_a)
        residue = [max(0, observed[i] - min(slots[i], availability[i])) for i in (0, 1)]
        options.append((max(residue), sum(residue), abs(move), move))
    for criterion in range(0 if policy == 'protect' else 1, 4):
        goal = min(r[criterion] for r in options)
        options = [r for r in options if r[criterion] == goal]
    return options[0][3]


def dynamic(opening, stress, cap, travel):
    """For each (stocks, backlogs, peak), keep the best burden so far and count *all* paths."""
    states = {(opening // 2, opening // 2, 0, 0, 0): (1, (0, 0, ()))}
    for i in range(4):
        updated = {}
        da, db, u, v = constants(stress, i)
        allowed = cap if i < 3 else 0
        for (aa, bb, qa, qb, peak), (n, (hours, moved, path)) in states.items():
            sa, sb, na, nb = aa + da, bb + db, qa + A[i], qb + B[i]
            for x in range(-allowed, allowed + 1):
                if sa - x < 0 or sb + x < 0:
                    continue
                used_a = min(na, u, sa - (max(0, x) if travel else x))
                used_b = min(nb, v, sb + (min(0, x) if travel else x))
                left, right = na - used_a, nb - used_b
                key = (sa - x - used_a, sb + x - used_b, left, right, max(peak, left, right))
                score = (hours + left + right, moved + abs(x), path + (x,))
                prior, best = updated.get(key, (0, score))
                updated[key] = prior + n, min(best, score)
        states = updated
    total = sum(n for n, _ in states.values())
    options = [(state[-1], hours, moved, *path[:3]) for state, (_, (hours, moved, path)) in states.items()]
    return total, {'peak': min(options), 'hours': min(options, key=lambda r: (r[1], r[0], *r[2:]))}


class EqualInventory(unittest.TestCase):
    def test_source_and_control_receipts(self):
        inventory.frozen()
        self.assertEqual([v[1:] for v in inventory.replay()],
                         [(12, 6), (48, 7), (54, 13), (216, 12), (1080, 8)])
        self.assertEqual(sum(A) + sum(B), 97)
        for stress in ('usual', 'delay', 'half-B'):
            for i, h in enumerate(inventory.source(stress)):
                self.assertEqual((*h.supply, *h.limits), constants(stress, i))
                self.assertEqual(h.orders, (A[i], B[i]))

    def test_item_queues_and_every_action(self):
        traces = rows('hours')
        plans = rows('plans')
        self.assertEqual((len(plans), len(traces)), (102, 408))
        seen = set()
        for k, plan in enumerate(plans):
            opening, cap = values(plan, 'opening transfer_cap')
            lag, travel = (int(plan[k] or 0) for k in ('report_lag', 'travel_lag'))
            site = [deque(), deque()]
            stock = [opening // 2] * 2
            on_road, cleared, peak, total, issued, shifted = [0, 0], '>4', 0, 0, 0, 0
            available = opening
            key = tuple(plan[n] for n in list(plan)[:6])
            self.assertNotIn(key, seen)
            seen.add(key)
            for i, r in enumerate(traces[k * 4:k * 4 + 4]):
                self.assertEqual(tuple(r.values())[:6], key)
                self.assertEqual(int(r['hour']), i + 1)
                da, db, u, v = constants(plan['stress'], i)
                available += da + db
                stock[0] += da + on_road[0]
                stock[1] += db + on_road[1]
                self.assertEqual(values(r, 'before_A before_B'), tuple(stock))
                site[0].extend([i] * A[i])
                site[1].extend([i] * B[i])
                visible = tuple(sum(t <= i - lag for t in q) for q in site)
                self.assertEqual(visible, values(r, 'visible_A visible_B'))
                self.assertEqual(values(r, 'reported_A reported_B'),
                                 (sum(A[:i + 1 - lag]), sum(B[:i + 1 - lag])))
                x = alternative_choice(plan['policy'], stock, (u, v), visible, cap if i < 3 else 0)
                self.assertEqual(x, int(r['sent_A_to_B']))
                if i < 3:
                    self.assertEqual(x, int(plan[f'sent_{i+1}']))
                shifted += abs(x)
                origin = 0 if x >= 0 else 1
                stock[origin] -= abs(x)
                on_road = [0, 0]
                (on_road if travel else stock)[1 - origin] += abs(x)
                self.assertEqual(sum(on_road), int(r['in_transit']))
                for j, limit in enumerate((u, v)):
                    count = 0
                    while stock[j] and site[j] and count < limit:
                        site[j].popleft()
                        stock[j] -= 1
                        count += 1
                        issued += 1
                    self.assertEqual(count, int(r['issued_' + 'AB'[j]]))
                gaps = tuple(map(len, site))
                self.assertEqual(gaps, values(r, 'queue_A queue_B'))
                self.assertEqual(issued + sum(gaps), sum(A[:i + 1]) + sum(B[:i + 1]))
                self.assertEqual(sum(stock) + sum(on_road) + issued, available)
                self.assertEqual(tuple(stock), values(r, 'idle_A idle_B'))
                total += sum(gaps)
                peak = max(peak, *gaps)
                if i >= 1 and not any(t < 2 for q in site for t in q) and cleared == '>4':
                    cleared = str(i + 1)
            self.assertEqual(available, 72 + opening)
            self.assertGreaterEqual(sum(gaps), 97 - available)
            self.assertEqual(sum(on_road), 0)
            self.assertEqual(cleared, plan['cohort2_clear_hour'])
            self.assertEqual((peak, total, *gaps, *stock, shifted),
                             values(plan, 'peak_gap kit_hours final_A final_B idle_A idle_B moved'))

    def test_all_foresight_bounds(self):
        records = rows('bounds')
        self.assertEqual(len(records), 48)
        counted = 0
        for op, s, lim, travel in product((0, 12), ('usual', 'delay', 'half-B'), (4, 8), (0, 1)):
            amount, best = dynamic(op, s, lim, travel)
            counted += amount
            for obj in ('peak', 'hours'):
                r, = [r for r in records if r['stress'] == s and r['target'] == obj
                      and values(r, 'opening transfer_cap travel_lag') == (op, lim, travel)]
                self.assertEqual(amount, int(r['feasible_paths']))
                self.assertEqual(best[obj], values(r, 'peak_gap kit_hours moved sent_1 sent_2 sent_3'))
        self.assertEqual(counted, 48274)

    def test_paired_changes_and_recovery_reversal(self):
        cases = rows('plans')
        self.assertEqual(len(rows('changes')), 48)
        for r in rows('changes'):
            p = [q for q in cases if all(q[t] == r[t] for t in ['opening', 'stress'])]
            local, = [q for q in p if q['policy'] == 'local']
            central = [q for q in p if all(q[t] == r[t] for t in ['policy', 'transfer_cap', 'travel_lag'])]
            fresh, stale = sorted(central, key=lambda q: q['report_lag'])
            for name, q in [('local', local), ('fresh', fresh), ('stale', stale)]:
                self.assertEqual(values(q, 'peak_gap kit_hours'), values(r, name + '_peak ' + name + '_hours'))
                self.assertGreaterEqual(int(q['peak_gap']), int(r['best_peak']))
                self.assertGreaterEqual(int(q['kit_hours']), int(r['best_hours']))
                if name != 'stale':
                    self.assertEqual(tuple(int(stale[k]) - int(q[k]) for k in ('peak_gap', 'kit_hours')),
                                     values(r, f'stale_minus_{name}_peak stale_minus_{name}_hours'))
            if list(r.values())[:5] == ['12', 'delay', 'protect', '8', '0']:
                self.assertEqual(values(r, 'local_peak fresh_peak stale_peak'), (19, 16, 21))
                self.assertEqual([q['cohort2_clear_hour'] for q in (local, fresh, stale)], ['4', '4', '>4'])

    def test_table3_rounded_means(self):
        for name, alternate, reduction in [('limited', 1633, 14), ('full', 714, 63)]:
            r, = [row for row in rows('printed') if row['sharing'] == name]
            percent = 100 - Decimal(100 * alternate) / 1904
            self.assertEqual(Decimal(r['reduction_pct']), percent.quantize(Decimal('0.000001')))
            self.assertEqual(reduction, int(percent.quantize(Decimal('1'), rounding=ROUND_HALF_UP)))
            self.assertEqual(int(r['nearest_whole_half_up']), reduction)

    def test_byte_rebuild(self):
        with TemporaryDirectory(dir=ROOT) as temp:
            folder = Path(temp)
            inventory.build(folder)
            actual = {f.name: f.read_bytes() for f in folder.glob('*.csv')}
            prior = {f.name: f.read_bytes() for f in (ROOT / 'results').glob('*.csv')}
            self.assertEqual(actual, prior)


if __name__ == '__main__':
    unittest.main()
