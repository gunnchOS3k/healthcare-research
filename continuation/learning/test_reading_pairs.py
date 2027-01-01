"""Verify the private reading drills against the preserved project CSVs."""
import csv
import re
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from learning.guide import questions, supplement
from learning.reading_pairs import PAIRS, lookup


def table(project):
    with (ROOT/'labs'/project/'comparison.csv').open(newline='') as f:
        header, *rows = csv.reader(f)
    # Original multi-key files are exceptional. The other 110 use a bundled key.
    n = {'HA-01': 3, 'HA-03': 3, 'HA-04': 2, 'FS-02': 3, 'HF-01': 7,
         'HF-02': 5, 'HI-01': 2, 'HI-02': 2, 'HI-04': 2, 'HI-05': 2}.get(project, 1)
    return header[:n], header[n:], rows


def drill(project):
    return supplement(project, *table(project), {})[3]


class TestReadingPairs(unittest.TestCase):
    def test_registry_and_replay(self):
        with (ROOT/'inputs/handoff/control/projects_120.csv').open(encoding='utf-8-sig') as f:
            ids = [r['id'] for r in csv.DictReader(f)]
        self.assertEqual(len(ids), 120)
        self.assertEqual(set(ids), set(questions()))
        self.assertEqual(set(ids), set(PAIRS))
        labels = []
        for k in ids:
            with self.subTest(project=k):
                names, outcomes, rows = table(k)
                guide, key, board, d = supplement(k, names, outcomes, rows, {})
                a, b = d['start'], d['finish']
                unit = PAIRS[k].unit
                col = len(names) + outcomes.index(d['field'])
                left, right = rows[a][col], rows[b][col]
                self.assertEqual(sum(x != y for x,y in zip(rows[a][:len(names)],
                                                          rows[b][:len(names)])), 1)
                if k in ('HI-01', 'HI-02', 'HI-04', 'HI-05', 'GH-05'):
                    labels.append(k)
                    self.assertEqual((d['kind'], d['answer']), ('label', right))
                else:
                    self.assertEqual(d['kind'], 'number')
                    self.assertEqual(Fraction(d['answer']), Fraction(right)-Fraction(left))
                self.assertNotEqual(left, right)
                for x in [PAIRS[k].factor, PAIRS[k].before, PAIRS[k].after, unit]:
                    self.assertIn(x, key)
                    self.assertIn(x, board)
                self.assertIn(PAIRS[k].fixed, guide)
                self.assertIn(PAIRS[k].fixed, key)
                self.assertIn(f'lines {a+2} and {b+2}', board)
                # A reordered comparison file may change line numbers only.
                rev = supplement(k, names, outcomes, rows[::-1], {})[3]
                self.assertEqual((rev['start'], rev['finish'], rev['answer']),
                                 (len(rows)-1-a, len(rows)-1-b, d['answer']))
        self.assertEqual(len(labels), 5)

    def test_constant_population_and_single_factor(self):
        # Positions are original physical lines with the header numbered one.
        expected = {
            'CP-03': (3, 4, 'missed_acceptance', -1),
            'PE-03': (14, 15, 'assisted_steps', 1),
            'HP-01': (12, 13, 'missed_hold', -1),
            'GH-02': (5, 6, 'provider_net_cost', -50),
            'AI-04': (2, 3, 'missed', -3),
            'CP-04': (3, 6, 'on_time', -4),
            'HE-01': (2, 5, 'incomplete_tasks', -1),
            'HI-03': (5, 13, 'missed', -48),
            'AI-03': (2, 10, 'frequency', Fraction('0.02380952')),
            'PH-03': (2, 8, 'missing_hours', -1),
            'VC-02': (2, 4, 'net_usd', -20000),
        }
        for k, values in expected.items():
            with self.subTest(project=k):
                d = drill(k)
                self.assertEqual((d['start']+2, d['finish']+2, d['field'],
                                  Fraction(d['answer'])), values)
        for k, col, value in [('AI-03','open_days','84'), ('AI-04','briefs','12'),
                              ('AI-04','faulty','8'), ('HI-03','faulty','48'),
                              ('PH-03','pages','5'), ('HP-01','hold_in_full_review','1'),
                              ('AI-05','second_reads','7'), ('AI-02','records','800')]:
            names, metrics, rows = table(k)
            d = drill(k)
            self.assertEqual({rows[d[which]][len(names)+metrics.index(col)]
                              for which in ('start','finish')}, {value}, k)

    def test_numeric_codes_have_one_changed_component(self):
        # Zero-based field positions derived from each module's loop order.
        places = {'SC-01':0, 'OR-01':2, 'OR-03':2, 'PE-02':2, 'VC-02':5,
                  'RA-03':2, 'RA-04':1, 'SP-02':1, 'HW-05':0, 'EX-03':1,
                  'SC-02':2, 'SC-03':3, 'SC-04':2, 'SC-05':1, 'FS-05':0}
        coded = {k for k,p in PAIRS.items() if len(p.first) == 1 and
                 re.fullmatch(r'[\d.]+(?:-[\d.]+)+', p.first[0])}
        self.assertEqual(coded, set(places))
        for k, position in places.items():
            d, rows = drill(k), table(k)[2]
            before, after = [rows[d[x]][0].split('-') for x in ('start', 'finish')]
            self.assertEqual(len(before), len(after))
            self.assertEqual([i for i,x in enumerate(before) if x != after[i]], [position], k)
        key = supplement('VC-02', *table('VC-02'), {})[1]
        for text in ['annual program cost', '$40,000', '$60,000', '$50,000 gate',
                     '50% share', '0% downside', '$0 monthly member fee', 'three-month']:
            self.assertIn(text, key)

    def test_eligibility_and_codes(self):
        lesson, key, board, d = supplement('GH-05', *table('GH-05'), {})
        self.assertEqual((d['field'], d['kind'], d['answer']), ('order_vs_x', 'label', 'hold'))
        self.assertIn('unresolved → hold', key)
        for item in (lesson, key, board):
            self.assertNotIn('6.3333', item)
            self.assertNotIn('lower_pct', item)
        self.assertEqual(drill('GH-01')['field'], 'unresolved')
        self.assertEqual(drill('HE-02')['answer'], '-1')
        names, fields, rows = table('HC-02')
        rows[2][1+fields.index('blocks_to_zero')] = '-1'
        with self.assertRaises(ValueError):
            supplement('HC-02', names, fields, rows, {})

    def test_missing_or_duplicate_key_stops_build(self):
        names, fields, rows = table('CP-03')
        for bad in (rows[:1]+rows[2:], rows+[rows[1]]):
            with self.assertRaises(ValueError):
                lookup(PAIRS['CP-03'], names, bad)
        with self.assertRaises(ValueError):
            lookup(PAIRS['HF-01'], ['initial'], rows)


if __name__ == '__main__':
    unittest.main()
