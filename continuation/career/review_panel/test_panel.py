"""Offline checks against the frozen HF-04 fixture. No original model imports."""
from decimal import Decimal as D
from html.parser import HTMLParser
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import csv
import hashlib
import re
import unittest

import build

ROOT = Path(__file__).resolve().parent
STUDY = ROOT / '../../review/payment_windows/results'
KEY = (ROOT / 'key.md').read_text()
MONTHS = (1, 5, 9, 10, 12)


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


BOOK = [{k: int(v) for k, v in row.items()}
        for row in rows(ROOT / '../../revenue/HF-04/inputs/bookings.csv')]


def selected(name, minimum):
    return [r for r in rows(STUDY / name)
            if [r[k] for k in ('scale', 'response', 'budget', 'funding', 'phone_months')]
            == ['1', 'high', '2000', 'annual', str(minimum)]]


def run(months):
    # Cents and tenths. Charge each fixed fee only at activation.
    bills, gain = [], 0
    cost = 24000
    for row in BOOK:
        cost += 200 * row['phone']
        gain += 5 * row['phone_missed']
        if row['month'] in months:
            cost += 50 * row['both'] + int(row['month'] == min(months)) * 12000
            gain += 2 * row['both_missed']
        bills.append(cost)
    return bills, gain


def authority(advance):
    return [100 * (500 * (month // 3 + 1) + (advance if month < 9 else 0))
            for month in range(12)]


def key_numbers(name):
    line, = [s for s in KEY.splitlines() if s.startswith('| ' + name + ' |')]
    return [D(v.strip().replace('$', '').replace(',', '')) for v in
            line.split('|')[2:-1] if v.strip() != '—']


class Page(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.volumes, self.stack, self.all_text = [], [], []
        self.in_table = False
        self.feed((ROOT / 'case' / name).read_text())
        self.close()
        if self.stack:
            raise ValueError(self.stack)

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'link', 'iframe', 'form', 'img', 'a', 'object', 'embed'):
            raise ValueError(tag)
        if tag != 'meta':
            self.stack.append(tag)
        if tag == 'table':
            self.in_table = dict(attrs).get('id') == 'volumes'
        if self.in_table and tag == 'tr':
            self.volumes.append([])

    def handle_endtag(self, tag):
        if self.stack.pop() != tag:
            raise ValueError(tag)
        if tag == 'table':
            self.in_table = False

    def handle_data(self, value):
        if self.in_table and self.stack[-1] in ('th', 'td'):
            self.volumes[-1].append(value)
        if 'body' in self.stack:
            self.all_text.append(value)


class Panel(unittest.TestCase):
    def test_input_and_links(self):
        entries = (ROOT / 'inputs.sha256').read_text().splitlines()
        self.assertEqual(len(entries), 4)
        for row in entries:
            digest, path = row.split('  ')
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)
        for file in ROOT.glob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)', file.read_text()):
                self.assertTrue((ROOT / target).is_file(), target)

    def test_sheet_counts_and_terms(self):
        page = Page('01-Brief.html')
        expected = []
        for i in range(4):
            group = BOOK[i * 3:i * 3 + 3]
            expected.append(['Phone only', 'Q' + str(i + 1)] +
                            [str(sum(r[k] for r in group)) for k in ('phone', 'phone_missed')])
        for m in MONTHS:
            expected.append(['Dual channel', 'Month ' + str(m), str(BOOK[m-1]['both']),
                             str(BOOK[m-1]['both_missed'])])
        expected.append(['Neither channel', 'Year'] +
                        [str(sum(r[k] for r in BOOK)) for k in ('neither', 'neither_missed')])
        self.assertEqual(page.volumes[1:], expected)
        text = ' '.join(page.all_text)
        for term in ('$2,000', '$35', '$240', '$2 per call', '$120', '$0.50', '50%', '20%',
                     '$1,988', '64.1', '8 months', '1, 5, 9, 10 and 12', '0–15', '15–17', '17–20'):
            self.assertIn(term, text)
        change = ' '.join(Page('02-Change.html').all_text)
        for term in ('$2,000', '$500', '$50 ', '$35', '20–26', '26–28'):
            self.assertIn(term, change)

    def test_private_fixture_replay(self):
        # 'C' and 'B' are the only two annual rows reused by the case.
        for name, minimum in [('C', 0), ('B', 12)]:
            ref, = selected('HF-04.csv', minimum)
            log = selected('monthly.csv', minimum)
            self.assertEqual(''.join(r['code'] for r in log), ref['plan'])
            self.assertEqual(len(log), 12)
            self.assertEqual(key_numbers(name)[:3],
                             [D(ref[k]) for k in ('cost_usd', 'gain', 'covered_months')])
            self.assertEqual([D(ref[k]) for k in ('both_gain','phone_gain')],
                             [D('29.6'), D('34.5')] if name == 'C' else [16, 45])
        self.assertEqual(ref['plan'], ''.join('3' if m in MONTHS else '1' for m in range(1, 13)))
        self.assertEqual(run(MONTHS)[0], [D(r['cumulative_usd']) * 100 for r in log])
        self.assertEqual(key_numbers('C')[1] - key_numbers('B')[1], D('3.1'))
        self.assertEqual(key_numbers('B')[0] - key_numbers('C')[0], 3)

    def test_all_key_totals_and_incremental_prices(self):
        base, calls = run(())
        for name, subset in [('A', ()), ('B', MONTHS), ('Revised B', MONTHS[1:]),
                             ('Fallback', MONTHS[2:])]:
            bills, gain = run(subset)
            expected = [D(bills[-1]) / 100, D(gain) / 10, 12]
            if subset:
                money = D(bills[-1] - base[-1]) / 100
                visits = D(gain - calls) / 10
                expected += [money, visits, (money / visits).quantize(D('.01'))]
            self.assertEqual(key_numbers(name), expected)
        self.assertEqual((D(run(MONTHS)[0][-1]) / (10*run(MONTHS)[1])).quantize(D('.01')),
                         D('32.64'))

    def test_ledger_and_negotiation(self):
        revised, benefit = run(MONTHS[1:])
        fallback, reduced = run(MONTHS[2:])
        original, initial = run(MONTHS)
        ceiling = authority(32)
        self.assertEqual((benefit-reduced, revised[-1]-fallback[-1]), (36, 7800))
        self.assertEqual((initial-benefit, original[-1]-revised[-1]), (22, 5250))
        self.assertEqual(fallback[2::3], [52200, 83400, 136300, 186050])
        self.assertEqual([ceiling[0]] + [ceiling[i]-ceiling[i-1] for i in (3, 6, 9)],
                         [53200, 50000, 50000, 46800])
        for name, values in [('Required calls', run(())[0]), ('Original B', original),
                             ('Revised plan', revised), ('Revised authority', ceiling),
                             ('Balance left', [a-b for a,b in zip(ceiling,revised)])]:
            self.assertEqual(key_numbers(name), [D(v) / 100 for v in values[2::3]])

    def test_every_subset_every_advance(self):
        baseline, g0 = run(())
        schedules = {s: run(s) for n in range(6) for s in combinations(MONTHS, n)}
        self.assertEqual(len(schedules), 32)
        for advance in range(51):
            cash = authority(advance)
            options = {}
            for subset, (bill, gain) in schedules.items():
                if bill[-1]-baseline[-1] > 350 * (gain-g0):
                    continue
                if all(c >= b for c, b in zip(cash, bill)):
                    options[subset] = gain
            winners = [s for s in options if options[s] == max(options.values())]
            expected = [] if advance < 22 else [MONTHS[2:] if advance < 32 else MONTHS[1:]]
            self.assertEqual(winners, expected, advance)

    def test_clean_candidate_archive_and_rebuild(self):
        packet = ROOT / 'Panel-practice.zip'
        with ZipFile(packet) as archive:
            self.assertEqual(archive.namelist(), ['01-Brief.html', '02-Change.html'])
            for name in archive.namelist():
                self.assertEqual(archive.read(name), (ROOT / 'case' / name).read_bytes())
                for answer in (b'$32 ', b'$22 ', b'$1,991', b'58.8', b'key.md', b'rubric.md'):
                    self.assertNotIn(answer, archive.read(name))
        with TemporaryDirectory(dir=ROOT) as temp:
            replica = Path(temp) / 'packet.zip'
            build.write_packet(replica)
            self.assertEqual(replica.read_bytes(), packet.read_bytes())
            with self.assertRaises(FileExistsError):
                build.write_packet(replica)


if __name__ == '__main__':
    unittest.main()
