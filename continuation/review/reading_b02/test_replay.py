"""Separate expectations using named combinations, physical source rows and raw pointers."""
from collections import Counter
from copy import deepcopy
import csv
from decimal import Decimal as D
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

import replay

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[2] / 'projects/HI-05'


def table(name):
    with (HERE / 'results' / (name+'.csv')).open(newline='') as file:
        return list(csv.DictReader(file))


class Check(unittest.TestCase):
    def test_historical_partition_and_nine(self):
        calls = table('inventory')
        self.assertEqual(Counter(r['disposition'] for r in calls), dict(held=78, changed=9, equivalent=15))
        self.assertEqual(sum(int(r['fields']) for r in calls), 18*36+6*14)
        self.assertTrue(all(r['fields'] == '0' and not r['differences'] for r in calls
                            if r['disposition']=='held'))
        changes = table('substitutions')
        self.assertEqual(len(changes), 12)
        self.assertEqual({(r['stream'],r['trial']) for r in changes},
                         {(s, t) for s in ('A','B') for t in
                          ('plausible speed edit','plausible count edit','paired drop')} |
                         {('visits',t) for t in ('shift both','reassigned patient','flipped active')})
        self.assertEqual(len({(r['row'], r['field'],r['before'],r['after']) for r in changes}), 8)
        self.assertEqual(Counter(r['matching_hypothetical'] for r in table('catalog_link')),
                         dict(base=15, time=1, subject=1, active=1, loss=2, count=2, speed=2))

    def test_locators(self):
        actual = replay.fixtures()
        for r in table('substitutions'):
            raw = actual[(r['series'],r['stream'],r['trial'])]
            for item in r['wire_pointer'].split('/')[1:]:
                raw = raw[int(item)] if isinstance(raw, list) else raw[item]
            if r['field'] in ('start','end'):
                self.assertEqual(raw, '2026-05-02T10:' + ('16' if r['field']=='start' else '46') + ':00Z')
                self.assertEqual(int(r['after'])-int(r['before']),60)
            elif r['field']=='patient':
                self.assertEqual(raw, 'https://example.org/fhir/Patient/sim-b')
            elif r['field']=='active':
                self.assertIs(raw, True)
            elif r['after']=='null':
                self.assertEqual(raw, 'unknown')
            else:
                self.assertEqual(raw, D(r['after']))
            path, line = r['source_locator'].split('#L')
            original = (HERE.parents[2] / path).read_text().splitlines()[int(line)-1]
            if r['stream'] != 'visits':
                self.assertEqual(original, '2,60,59,14.2')
            elif r['field'] == 'patient':
                self.assertTrue(original.startswith('v1,sim-a,'))
            elif r['field'] == 'active':
                self.assertEqual(original, 'sim-b,false')
            else:
                self.assertEqual(original, 'v2,sim-b,2026-05-02T10:15:00Z,2026-05-02T10:45:00Z,30')

    def test_denominators(self):
        self.assertEqual(len(table('numbers')), 36+17+1)
        for r in table('controls'):
            self.assertEqual(list(r.values())[1:], ['9','2','1','2','2','15'])
        for stream in ('A','B'):
            by = {r['trial']:r for r in table('motion') if r['stream']==stream}
            for label, total, n, packets in [('clean',1064,11,625), ('paired drop',922,10,566),
                    ('plausible speed edit',1065,11,625), ('plausible count edit',1064,11,624)]:
                r = by[label]
                self.assertEqual((int(r['received']), int(r['known'])), (packets,n))
                self.assertEqual(D(r['known_mean']), (D(total)/(10*n)).quantize(D('.01')))
        visits = {r['trial']:r for r in table('visits')}
        self.assertEqual({int(r['minutes']) for r in visits.values()}, {20+30+1})
        self.assertEqual([int(visits[k]['active_minutes']) for k in
                          ('clean','shift both','flipped active','reassigned patient')], [21,21,51,1])

    def test_all_possible_worlds_without_replay(self):
        # A candidate equals a complete version exactly when their named edits match.
        # Motion edits share one row. Visit edits affect different rows.
        worlds = table('revisions')
        self.assertEqual(len(worlds), 208)
        for name, edits, composites in [('motion', ['count','speed','loss'], ['count+speed']),
                ('visits',['active','subject','time'],
                 ['active+subject','active+time','subject+time','active+subject+time'])]:
            sources = ['base'] + edits
            grid = {(r['candidate'],r['export'],r['current_snapshot']): r
                    for r in worlds if r['schema']==name}
            self.assertEqual(set(grid), set(product(sources+composites, sources, sources)))
            for (ret, src, latest), r in grid.items():
                expected = [ret==src, ret==latest, ret in sources,
                            ret in sources or name=='visits', True]
                self.assertEqual([int(r[f]) for f in
                    ('agrees_export','current','any_snapshot','any_row','any_field')], expected)
                self.assertEqual(r['missing_export'],'undecided')

    def test_summary_independent_counts(self):
        for r in table('summary'):
            same = r['current_vs_export']=='same'
            visits = r['schema']=='visits'
            copies = 1 if same else 3
            combos = 4 if visits else 1
            rule = r['rule']
            accepts_all = rule == 'any_field' or (rule == 'any_row' and visits)
            erroneous = (0 if same else 1) if rule=='current' else 3+(combos if accepts_all else 0)
            self.assertEqual(int(r['false_agreements']), erroneous*4*copies)
            self.assertEqual(int(r['false_disagreements']), 12 if rule=='current' and not same else 0)
            self.assertEqual(int(r['novel_composites_accepted']), 4*copies*combos if accepts_all else 0)

    def test_held_inputs_are_not_false_agreements(self):
        self.assertIsNone(replay.export_check({'base':{}}, 'unavailable', {}))
        bundle = json.loads((OLD/'results/bundle-A.json').read_text(), parse_float=D)
        session = json.loads((OLD/'session.json').read_text())
        for option in ('repeated','time','device','bound','target'):
            copy = deepcopy(bundle)
            obs = copy['entry'][2]['resource']
            if option=='repeated':
                copy['entry'].append(copy['entry'][1])
            if option=='time':
                obs['effectivePeriod']['start'] = '2026-01-01T23:57:00Z'
            if option=='device':
                obs['device']['reference'] = 'Device/other'
            if option=='bound':
                obs['valueQuantity']['comparator'] = '<'
            if option=='target':
                copy['entry'][-1]['resource']['target'].pop()
            with self.subTest(option=option), self.assertRaises(ValueError):
                replay.unpack(copy,session)
        with self.assertRaises(ValueError):
            replay.flags({'v':{'x':None}}, {'v':{}})
        self.assertEqual(replay.flags({'v':{'x':False}}, {'v':{'x':0}}), [('v','x')])

    def test_rebuild(self):
        with tempfile.TemporaryDirectory(dir=HERE) as d:
            out = Path(d)/'fresh'
            replay.run(out)
            self.assertEqual({p.name:p.read_bytes() for p in out.iterdir()},
                             {p.name:p.read_bytes() for p in (HERE/'results').iterdir()})


if __name__ == '__main__':
    unittest.main()
