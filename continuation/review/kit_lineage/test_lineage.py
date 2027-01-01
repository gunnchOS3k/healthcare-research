"""Check saved projections, exclusions and sensitivity of the lineage control."""
import csv
import hashlib
import io
import unittest
import zipfile
from collections import Counter

import exceptional_inputs as x
import lineage as g


def table(data):
    return list(csv.DictReader(io.StringIO(data.decode()), delimiter='\t'))


class StageChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated = g.bridge()
        cls.by_id = {row['id']: row for row in table(cls.generated['by_case.tsv'])}
        cls.by_group = {r['module']: r for r in table(cls.generated['by_stage.tsv'])}
        cls.bundle = g.kits(g.index(g.read(g.C/'inputs/handoff/control/projects_120.csv'), 'id'))

    def test_saved_and_counts(self):
        for name, payload in {**self.generated, 'exceptions.tsv': x.inspect()}.items():
            self.assertEqual(payload, (g.HERE/name).read_bytes())
        self.assertEqual((len(self.by_id), len(self.by_group)), (120, 38))
        self.assertEqual(Counter(r['assignment'] for r in self.by_id.values()), {
            'applied challenge': 100, 'reference challenge': 14, 'extension challenge': 3,
            'one day': 1, 'new coding': 2})
        self.assertEqual(sum(int(r['selected_rows']) for r in self.by_id.values()), 4940)
        self.assertEqual(sum(int(r['kit_members']) for r in self.by_id.values()), 171)
        self.assertEqual(sum(int(r['staged_members']) for r in self.by_id.values()), 170)
        rows = list(self.by_group.values())
        self.assertEqual({r['module'] for r in rows if r['matches_with_support'] == 'no'},
                         {'community', 'extensions/people', 'training', 'benchmark'})
        self.assertEqual(sum(int(r['ids']) for r in rows if r['matches_with_support'] == 'no'), 14)
        for key, count in [('support_paths', 131), ('from_archive', 170), ('other_inputs', 4),
                           ('generated_paths', 2), ('staged_paths', 307)]:
            self.assertEqual(sum(int(r[key]) for r in rows), count)
        self.assertTrue(all(r['matches_after_additions'] == 'yes' for r in rows))

    def test_aggregate_labels_and_actual_path_multiplicity(self):
        with zipfile.ZipFile(g.C/'learning/Independent-practice.zip') as archive:
            self.assertEqual(len(archive.infolist()), 413)
            for folder in g.parse(archive.read('INDEX.csv')):
                name = folder['folder']
                k = name[4:]
                record = self.by_id[k]
                mapped = {}
                for group in record['source_paths'].split(' | '):
                    for slot in group.split(' + '):
                        p = g.ROOT/slot
                        mapped[slot] = archive.read(name+'/'+p.name)
                        self.assertEqual(mapped[slot], p.read_bytes())
                self.assertEqual(len(mapped), int(record['kit_members'])+(2 if k == 'HI-05' else 0))
        self.assertEqual(self.by_id['HA-01']['staged_members'], '0')
        self.assertEqual(self.by_id['HI-05']['selected_rows'], '40')
        self.assertEqual(self.by_id['HI-02']['selected_rows'], '11')

    def test_independent_historical_controls(self):
        matched = []
        other = []
        for item in g.read(g.ROOT/'registry/cases.csv'):
            k = item['project']
            for f in item['inputs'].split('|'):
                p = g.ROOT/'projects'/k/f
                (matched if self.bundle[k][p.name] == p.read_bytes() else other).append((k, f))
        self.assertEqual(len(matched), 28)
        self.assertEqual(other, [('HA-01', 'results/visits.csv')])

    def test_operations_signature_rebuilt_by_hand(self):
        folder = 'continuation/operations/'
        parts = {f: (g.ROOT/folder/f).read_bytes() for f in ('run.py', 'protocol.md', 'protocol.sha256')}
        for name in ('FS-02/releases.csv', 'HA-04/discharges.csv', 'HA-03/requests.csv'):
            k, f = name.split('/')
            parts[name] = self.bundle[k][f]

        def stamp():
            h = hashlib.sha256()
            for key, data in sorted(parts.items()):
                h.update((folder+key+'\t'+hashlib.sha256(data).hexdigest()+'\n').encode())
            return h.hexdigest()

        target = {row['staged_sha256'] for row in g.read(g.C/'audit/applied_rebuild.csv')
                  if row['module'] == 'operations'}
        self.assertEqual({stamp()}, target)
        # Including a plausible but unused teaching example changes the actual stage.
        parts['HA-01/visits.csv'] = self.bundle['HA-01']['visits.csv']
        self.assertNotIn(stamp(), target)
        parts.pop('HA-01/visits.csv')
        parts['HA-04/discharges.csv'] += b'\n'
        self.assertNotIn(stamp(), target)

    def test_reject_wrong_alias_and_gate(self):
        with self.assertRaises(ValueError):
            g.bind({}, g.C/'informatics/HI-02/inputs/visits.csv', self.bundle['HA-01']['visits.csv'])
        r = next(row for row in g.read(g.C/'audit/applied_rebuild.csv') if row['project'] == 'HI-05')
        gate = next(row for row in g.read(g.C/'records/acceptance.csv')
                    if row['gate'] == 'G7 technical replay' and row['item_id'] == 'HI-05')
        items = g.index(g.read(g.C/'audit/applied_files.csv'), lambda row: (row['module'], row['artifact']))
        with self.assertRaisesRegex(ValueError, 'G7 gate'):
            g.projection('HI-05', r, items, dict(gate, result='wrong hash'))
        with self.assertRaisesRegex(ValueError, 'record count'):
            g.projection('HI-05', dict(r, records='51'), items, gate)

    def test_controlled_loss_of_replicate_and_keys(self):
        kit = dict(self.bundle['PH-02'])
        self.assertNotIn('vehicles.csv', kit)
        kit['replicates.csv'] = b'\n'.join(kit['replicates.csv'].splitlines()[:-1])
        with self.assertRaisesRegex(ValueError, 'tract frame'):
            x.regional(kit)
        with self.assertRaisesRegex(ValueError, 'settings'):
            x.compare('PH-01', {})
        with self.assertRaisesRegex(ValueError, 'duplicate key'):
            g.index([{'id': 'A'}, {'id': 'A'}], 'id')

    def test_carryover_and_schedule_substitution(self):
        made, prior = x.schedules(self.bundle['OR-01'])
        self.assertEqual((prior['original_cases'], prior['unresolved']), (1023, 286))
        self.assertEqual((made['1-1-0']['deferrals'], made['1-1-0']['unresolved']), (714, 446))
        with self.assertRaisesRegex(ValueError, 'original_cases'):
            x.compare('OR-01', {**made, '1-0-0': prior}, '0.0000005')
        # First day misses the latest permitted start of booking three. Day two can fit it.
        demo = {1: [(100, 100), (100, 100), (30, 30)], 2: [(30, 30)]}
        self.assertEqual(x.booking(demo, 1, 1, 0)['unresolved'], 0)
        self.assertEqual(x.booking(demo, 1, 0, 0)['unresolved'], 1)

    def test_historical_codes_and_blind_inputs_are_separate(self):
        self.assertEqual(set(self.bundle['PH-03']), {'directory.csv'})
        self.assertEqual(set(self.bundle['HE-04']), {'responses.csv', 'case.md'})
        summary = table((g.HERE/'exceptions.tsv').read_bytes())
        self.assertEqual(len(summary), 6)
        unique = {r['id']: r for r in summary}
        self.assertEqual(sum(int(r['checked_settings']) for r in unique.values()), 126)
        self.assertEqual(sum(int(r['checked_settings'])*int(r['fields_per_setting'])
                             for r in unique.values()), 726)
        self.assertEqual((unique['HE-04']['value'], unique['HE-04']['contrast_value']), ('3', '2'))
        self.assertEqual((unique['PH-03']['value'], unique['PH-03']['contrast_value']), ('4', '3'))


if __name__ == '__main__':
    unittest.main()
