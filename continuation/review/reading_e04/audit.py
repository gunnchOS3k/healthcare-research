"""E04. Aggregate accounting and complete finite-support comparison, entirely offline."""
import csv
from collections import defaultdict
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parents[1] / 'continuity'
BACK = ROOT.parent / 'backup_operations' / 'results'
CASES = list(product(('flat', 'surge'), (1, 3, 6)))
LINKS = {'satellite': (8, 15, 20), 'relay': (4, 0, 5)}
RULES = ('fifo', 'priority')
HOURS = range(1, 7)


def verify():
    for record in (ROOT / 'inputs.sha256').read_text().splitlines():
        digest, path = record.split('  ')
        if sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError('Changed specification or control ' + path)


def read(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def profiles():
    rows = read(OLD / 'HC-04/inputs/demand.csv')
    return {(p, h): [int(r[p]) for r in rows[:h]] for p, h in CASES}


def show(v):
    if v is None:
        return ''
    return str(round(v, 6) if isinstance(v, float) else v)


def save(path, names, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        fields = names.split()
        writer.writerow(fields)
        for row in rows:
            if len(fields) != len(row):
                raise ValueError(path)
            writer.writerow(list(map(show, row)))


def compare(path, calculated):
    original = read(path)
    if len(original) != len(calculated):
        raise ValueError('Length mismatch ' + str(path))
    for line, (r, new) in enumerate(zip(original, calculated), 2):
        if list(r.values()) != list(map(show, new)):
            raise ValueError((path, line, r, new))
    return str(path.relative_to(ROOT.parents[1])), len(original), len(original[0])


def ratio(x, y):
    return x / y if y else None


def metrics(p, o, cost):
    net = 9 * p + 3 * o - cost
    return p, o, cost, net, int(net > 0), ratio(cost, p), ratio(cost - 3 * o, p)


def episode(arrivals, link, dispatch, lost):
    """Batch identities suffice. Every opening item has already missed its deadline."""
    rate, setup, fee = LINKS[link]
    h = len(arrivals)
    late = waiting_time = timely = priority = 0
    ledger = []
    for t, n in enumerate(arrivals, 1):
        # Each item carried over the previous boundary adds one hour of delay.
        waiting_time += late
        cap = rate if t != lost else 0
        sent = min(n + late, cap)
        remaining = n + late - sent
        restored = remaining if t == h else 0
        if t == h:
            fresh, tagged = n, (n + 2) // 3
        elif dispatch == 'fifo':
            fresh = max(0, sent - late)
            tagged = (fresh + 2) // 3
        else:
            fresh = min(n, sent)
            tagged = min((n + 2) // 3, fresh)
        ledger.append((t, n, late, cap, sent, restored, remaining - restored, fresh, tagged))
        late = remaining - restored
        timely += fresh
        priority += tagged
    p = priority - (arrivals[-1] + 2) // 3
    o = timely - arrivals[-1] - p
    total = sum(arrivals)
    delay = sum((h - i) * n for i, n in enumerate(arrivals))
    summary = (total, lost, arrivals[-1], timely, priority, *metrics(p, o, setup + fee * h),
               delay / total, (total + waiting_time) / total)
    return summary, ledger


def reconcile(data):
    first, second, logs = [], [], []
    for (p, h), arrivals in data.items():
        for rate, lag, fee, value in product((0, 8, 10), (0, 1), (5, 20, 40), (3, 6, 9)):
            label = f'{p} hours {h} rate {rate} lag {lag} fee {fee} value {value}'
            n = sum(arrivals)
            primary = sum((h - i) * a for i, a in enumerate(arrivals))
            sent = [min(rate, a) if i >= lag else 0 for i, a in enumerate(arrivals)]
            saved = sum((h - i - 1) * a for i, a in enumerate(sent))
            gain = sum(sent[:-1])
            cost = 15 + fee * h
            net = value * gain - cost
            first.append((label, net, gain, cost, int(net > 0), round(primary / n, 4),
                          round((primary - saved) / n, 4), gain + arrivals[-1]))
        losses = {'none': 0, 'first': 1, 'peak': arrivals.index(max(arrivals)) + 1, 'last': h}
        for link, rule, label in product(LINKS, RULES, losses):
            s, ledger = episode(arrivals, link, rule, losses[label])
            key = (p, h, link, rule, label)
            second.append((*key, *s))
            logs.extend((*key, *row) for row in ledger)
    return [compare(OLD / 'results/HC-04.csv', first), compare(BACK / 'HC-04.csv', second),
            compare(BACK / 'hourly.csv', logs)]


def days(data, out):
    table, detail, ranges = {}, [], []
    for (profile, h), arrivals in data.items():
        for link, rule in product(LINKS, RULES):
            values = []
            for j in HOURS:
                s, _ = episode(arrivals, link, rule, j)
                table[profile, h, link, rule, j] = s
                values.append(s)
                detail.append((profile, h, link, rule, j, *s[:1], *s[2:]))
            gains = [s[5] for s in values]
            costs = [s[10] for s in values if s[10] is not None]
            ranges.append((profile, h, link, rule, values[0][7], min(gains), max(gains),
                           min(costs, default=None), max(costs, default=None), 6 - len(costs)))
    save(out / 'days.csv', 'profile hours link dispatch loss messages primary_timely timely '
         'priority_timely extra_priority extra_ordinary cost_usd net_usd positive cost_per_priority '
         'break_even_priority primary_mean_h backup_mean_h', detail)
    save(out / 'duration.csv', 'profile hours link dispatch cost_usd min_extra_priority max_extra_priority '
         'min_finite_usd_per_priority max_finite_usd_per_priority undefined_of_six', ranges)
    return table


def schedule(data, out):
    table = days(data, out)
    campaigns, commercial, routing = [], [], []
    groups = defaultdict(list)
    for perm in permutations(HOURS):
        overlap = sum(j <= h for (_, h), j in zip(CASES, perm))
        early = sum(j < h for (_, h), j in zip(CASES, perm))
        ident = ''.join(map(str, perm))
        results = {}
        for link, rule in product(LINKS, RULES):
            records = [table[p, h, link, rule, j] for (p, h), j in zip(CASES, perm)]
            total = [sum(s[k] for s in records) for k in range(8)]
            m = metrics(*total[5:8])
            results[link, rule] = m
            campaigns.append((ident, link, rule, overlap, early, total[0], *total[2:5], *m))
            for a, b in (('any', 'any'), (str(overlap), str(early))):
                groups[link, rule, a, b].append((ident, *m))
        for rule in RULES:
            p, o, c = [results['satellite', rule][k] - results['relay', rule][k] for k in range(3)]
            commercial.append((ident, rule, overlap, early, p, o, c, 9 * p + 3 * o - c,
                               c - 3 * o, ratio(c - 3 * o, p)))
        for link in LINKS:
            delta = [results[link, 'priority'][k] - results[link, 'fifo'][k] for k in (0, 1, 3)]
            routing.append((ident, link, overlap, early, *delta))
    save(out / 'campaign.csv', 'loss_order link dispatch overlap early messages primary_timely timely '
         'priority_timely extra_priority extra_ordinary cost_usd net_usd positive cost_per_priority '
         'break_even_priority', campaigns)
    save(out / 'thresholds.csv', 'loss_order dispatch overlap early delta_priority delta_ordinary '
         'delta_cost_usd delta_net_usd gap_after_ordinary_usd parity_per_priority_usd', commercial)
    save(out / 'dispatch.csv', 'loss_order link overlap early delta_priority delta_ordinary delta_net_usd',
         routing)
    limits = []
    for key, records in sorted(groups.items()):
        ident, p, o, cost, net, positive, unit, parity = zip(*records)
        limits.append((*key, len(records), sum(positive), min(p), max(p), float(mean(p)),
                       min(net), max(net), float(mean(net)), ident[net.index(min(net))],
                       ident[net.index(max(net))], min(unit), max(unit)))
    save(out / 'bounds.csv', 'link dispatch overlap early schedules positive_count min_p max_p '
         'uniform_mean_p min_net_usd max_net_usd uniform_mean_net_usd worst_order best_order '
         'min_cost_per_priority max_cost_per_priority', limits)


def run(out):
    verify()
    data = profiles()
    controls = reconcile(data)
    out.mkdir(exist_ok=True)
    save(out / 'controls.csv', 'source matched_rows fields_per_row', controls)
    schedule(data, out)


if __name__ == '__main__':
    run(ROOT / 'results')
