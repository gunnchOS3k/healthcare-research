"""Offline validation using exact fractions and independent boundary formulas."""
import json
from fractions import Fraction as F
import unittest

import audit_c04 as a


class Checks(unittest.TestCase):
    def test_bytes(self):
        for name, data in a.build().items():
            self.assertEqual(data, (a.HERE/name).read_bytes())

    def test_notice_requires_forward_reverse_and_doi(self):
        page = json.loads(a.SCREEN.read_text())
        reverse = a.read(a.HERE/'notice.tsv')
        with self.assertRaisesRegex(ValueError, 'reverse inventory'):
            a.retractions(page, reverse[:-1])
        with self.assertRaisesRegex(ValueError, 'reverse PMID/DOI'):
            a.retractions(page, [dict(r, doi='wrong') if r['pmid'] == '41075300' else r for r in reverse])
        page['records'][0]['links'] = []
        with self.assertRaisesRegex(ValueError, 'forward notice'):
            a.retractions(page, reverse)

    def test_trigger_bound_entire_identified_set(self):
        data = {r['metric']: r for r in a.read(a.HERE/'comparators.tsv')}
        rates = {F(b-a, 16) for a in range(23) for b in range(61)}
        self.assertEqual(len(rates), 83)
        self.assertEqual(min(rates), F(data['wrong_trigger_difference_min']['percent_or_pp']))
        self.assertEqual(max(rates), F(data['wrong_trigger_difference_max']['percent_or_pp']))
        self.assertEqual(F(1578, 16)-F(1540, 16), F(data['failure_difference']['percent_or_pp']))
        self.assertTrue(min(rates) < 0 < max(rates))

    def test_denominator_and_rounded_means(self):
        # Entire interval for the rounded percentage excludes a 60-trial integer.
        allowed = [(num, den) for den in range(1, 61) for num in range(den+1)
                   if 95555*den <= num*100000 < 95565*den]
        self.assertEqual(allowed, [(43, 45)])
        self.assertEqual(round(F(3, 660)*100, 2), F('0.45'))
        self.assertEqual(round(F('1.67')*3/11, 2), F('0.46'))
        values = {r['metric']: r for r in a.read(a.HERE/'comparators.tsv')}
        self.assertEqual(values['compatible_entries_TPR']['numerator'], '10')
        self.assertEqual(values['compatible_entries_FPR']['numerator'], '11')
        self.assertEqual(values['conditional_pooled_FPR']['denominator'], '660')

    def test_different_switch_denominators(self):
        # Three published event-count rows added by column. No participant records.
        fields = a.facts()
        for key, total in [('TP', 830+666+902), ('TN', 3471+3591+4477),
                           ('FP', 237+288+376), ('FN', 75+103+208)]:
            self.assertEqual(fields[key], total)
        metrics = {r['metric']: r for r in a.read(a.HERE/'comparators.tsv')}
        self.assertEqual((metrics['unintended_per_negative']['denominator'],
                          metrics['unintended_per_activation']['denominator']), ('12440', '3299'))

    def test_thresholds_against_linear_bounds(self):
        out = a.read(a.HERE/'defaults.tsv')
        self.assertEqual(len(out), 4)
        for row in out:
            group, rule = row['range'], row['action']
            successes, automatic, idle, limit = {'full': (49, 32, 39, 6), 'small': (45, 26, 40, 7)}[group]
            need, stop = successes-automatic, idle-limit
            bounds = (need, 27, 0, limit) if rule == 'approve' else (0, 27-need, stop, idle)
            self.assertEqual(tuple(int(row[k+'_action_'+v]) for k in ('intended', 'idle')
                                   for v in ('min', 'max')), bounds)
            self.assertEqual(int(row['min_actions_equal_mix']), bounds[0]+bounds[2])
            share = F(row['crossing_intended_share'])
            self.assertEqual(share*need, (1-share)*stop)
            self.assertLess(need, stop)

    def test_refuse_broken_transfer(self):
        rows = a.read(a.TRANSFER)
        key = next(r for r in rows if r['threshold'] == '0.45' and r['window_ms'] == '500'
                   and r['amplitude'] == 'small' and r['test_fold'] == 'both' and r['method'] == 'support1')
        with self.assertRaisesRegex(ValueError, 'missing or duplicate'):
            a.solve([r for r in rows if r != key])
        key['ask_idle'] = '39'
        with self.assertRaisesRegex(ValueError, 'denominator'):
            a.solve(rows)


if __name__ == '__main__':
    unittest.main()
