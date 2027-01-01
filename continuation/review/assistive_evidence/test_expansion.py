"""Validation for the requested page-size extension."""
import unittest
from collections import Counter
from expand import HERE, fetch_saved, inspect, read


class Expansion(unittest.TestCase):
    def test_disjoint_append(self):
        old, new = fetch_saved()
        report = inspect(old, new)
        self.assertEqual(report, (HERE/'review.tsv').read_bytes())
        rows = read(HERE/'review.tsv')
        self.assertEqual([r['pmid'] for r in rows[:12]], [r['pmid'] for r in old['records']])
        self.assertFalse({r['pmid'] for r in rows[:12]} & {r['pmid'] for r in rows[12:]})
        self.assertEqual(Counter(r['notice_pmid'] for r in rows[12:]),
                         {'41640236':18, '38125707':1, '34916864':1, 'none':11})
        self.assertEqual({r['pmid'] for r in rows if r['decision'] == 'retain methods'}, {'30646915','41915902'})

    def test_refuse_duplicate_changed_prefix_and_missing_link(self):
        for fault in ('duplicate', 'prefix', 'notice', 'query'):
            old, new = fetch_saved()
            records = new['records']
            if fault == 'duplicate':
                records[-1]['pmid'] = records[0]['pmid']
            if fault == 'prefix':
                records[0], records[1] = records[1], records[0]
            if fault == 'notice':
                records[38]['links'] = []
            if fault == 'query':
                new['endpoint'] += '&page=2'
            with self.assertRaises(ValueError):
                inspect(old, new)
