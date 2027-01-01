"""Independent arithmetic, typed-cell witnesses, channel isolation and offline regeneration."""
import ast
from collections import Counter
import csv
from decimal import Decimal
from itertools import combinations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from run import ROOT,INFO,GUARD,KIT,run,independent,baseline
from source import score,truth


def read(path):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def results(name):
    return read(ROOT/'results'/(name+'.csv'))


def index(rows):
    return {(r['family'],r['stream'],r['intervention']):r for r in rows}


def run_raw(message):
    return independent([json.dumps([message])])[0][0]


class Receiver(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = index(results('B02'))
        cls.details = results('cells')

    def test_dependencies_and_channels(self):
        tree = ast.parse((ROOT/'extract.py').read_text())
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                imported.update(x.name for x in node.names)
            if isinstance(node,ast.ImportFrom):
                imported.add(node.module)
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):
                self.assertNotIn(node.func.id,('open','eval','exec','__import__'))
        self.assertEqual(imported,{'json','re','sys','calendar','decimal','datetime'})
        for x in ('A','B'):
            message = dict(wire=json.loads(KIT[f'wire/{x}.json'].read_text()),
                           session=json.loads(KIT['pin/session.json'].read_text()))
            entry = next(e['resource'] for e in message['wire']['entry'] if e['resource']['id']=='lab-12-012')
            # Unscored isolation sentinel. Return the input value even when it is absent from the source.
            entry['valueQuantity']['value'] = 3.125
            value = run_raw(message)['rows']['12']['speed']
            self.assertEqual(value,Decimal('3.125'))
            message['trial'] = 'a label must not enter the reader'
            self.assertIn('error',run_raw(message))

    def test_source_and_utc_hand_checks(self):
        visits = run_raw(dict(wire=json.loads(KIT['wire/visits.json'].read_text()),session=None))['rows']
        self.assertIs(visits['Patient/sim-b']['active'],False)
        self.assertEqual(visits['Encounter/v1'],{'patient':'sim-a','start':1777697400,'end':1777698600,'minutes':20})
        self.assertEqual(visits['Encounter/v2']['minutes'],30)
        for x in ('A','B'):
            data = dict(wire=json.loads(KIT[f'wire/{x}.json'].read_text()),
                        session=json.loads(KIT['pin/session.json'].read_text()))
            rows = run_raw(data)['rows']
            self.assertEqual(rows['2'],dict(speed=Decimal('14.2'),expected=60,received=59))
            self.assertEqual(rows['10']['speed'],0)
            self.assertIsNone(rows['7']['speed'])
            self.assertEqual(rows['7']['received'],0)

    def test_prior_control_rows_and_all_previous_changed_coordinates(self):
        rows = results('history')
        self.assertEqual(len(rows),102)
        reference = read(GUARD/'results/paired.csv')
        self.assertEqual([list(r.values())[:5] for r in rows],
                         [[r[k] for k in ('series','stream','trial','target','v12')] for r in reference])
        self.assertEqual(Counter(r['receiver'] for r in rows),{'reject':78,'match':15,'mismatch':9})
        self.assertEqual(sum(int(r['compared_cells']) for r in rows),732)
        old = read(ROOT.parent/'source_match/results/changes.csv')
        prior = {(r['series'],r['stream'],r['trial'],r['row'],r['field']) for r in old}
        now = {(r['family'],r['stream'],r['intervention'],r['row'],r['field']) for r in self.details
               if r['family'] in ('extended','original','additional','lexical')}
        self.assertEqual(len(prior),12)
        self.assertEqual(prior,now)

    def test_swaps_by_closed_form(self):
        # A swap changes exactly two cells per unequal component. A speed-only
        # swap preserves whole tuples precisely when speeds or packet counts agree.
        rows = read(INFO/'HI-05/inputs/windows.csv')
        count = {int(r['end_min']):int(r['received_packets']) for r in rows}
        speed = {int(r['end_min']):r['mean_abs_gyro_dps'] for r in rows}
        for a,b in combinations(range(1,13),2):
            same_qty = count[a]==count[b]
            same_speed = speed[a]==speed[b]
            for stream in ('A','B'):
                for mode in ('payload','speed'):
                    if mode=='speed' and (not speed[a] or not speed[b]):
                        self.assertNotIn((mode,stream,f'{a}-{b}'),self.rows)
                        continue
                    r = self.rows[mode,stream,f'{a}-{b}']
                    cells = 2*int(not same_speed)+2*int(mode=='payload' and not same_qty)
                    self.assertEqual(int(r['changed_cells']),cells)
                    self.assertEqual(int(r['changed_rows']),2 if cells else 0)
                    self.assertEqual(r['receiver'],'mismatch' if cells else 'match')
                    self.assertEqual(r['columns_equal'],'1')
                    self.assertEqual(int(r['tuples_equal']),int(mode=='payload' or same_qty or same_speed))
        # Equal-count pairs, excluding the repeated zero-speed pair.
        groups = Counter(n for n in count.values() if n)
        self.assertEqual(sum(n*(n-1)//2 for n in groups.values())-1,11)

    def test_visit_swaps_and_clock_offsets(self):
        for a,b in combinations([1,2,3],2):
            pair = f'v{a}-v{b}'
            partial = self.rows['subject','visits',pair]
            full = self.rows['payload','visits',pair]
            self.assertEqual(int(partial['changed_cells']),0 if (a,b)==(1,3) else 2)
            self.assertEqual(int(full['changed_cells']),6 if (a,b)==(1,3) else 8)
            self.assertEqual((partial['columns_equal'],full['columns_equal'],full['tuples_equal']),('1','1','1'))
            self.assertEqual(int(partial['tuples_equal']),int((a,b)==(1,3)))
        deltas = {(r['row'],r['field']):int(r['reader_value'])-int(r['source_value'])
                  for r in self.details if r['intervention']=='balanced clocks'}
        self.assertEqual(deltas,{('Encounter/v1','start'):60,('Encounter/v1','end'):60,
                                ('Encounter/v2','start'):-60,('Encounter/v2','end'):-60})
        self.assertEqual(sum(deltas.values()),0)
        self.assertEqual(self.rows['audit','visits','flags']['tuples_equal'],'1')

    def test_partition_and_shortcut_counts(self):
        self.assertEqual(len(self.rows),265)
        all_cases = results('history')+results('B02')
        for r in all_cases:
            self.assertEqual(r['target'],r['receiver'])
            self.assertEqual(r['guard'],r['receiver'])
            if r['receiver']=='reject':
                self.assertEqual(r['compared_cells'],'0')
                self.assertEqual(r['reader_agreement']+r['changed_rows']+r['tuples_equal']+r['columns_equal'],'')
            else:
                self.assertEqual(r['reader_agreement'],'1')
        changed = [r for r in self.rows.values() if r['receiver']=='mismatch']
        self.assertEqual(len(changed),247)
        self.assertEqual(sum(r['receiver']=='reject' for r in self.rows.values()),8)
        self.assertEqual(sum(int(r['compared_cells']) for r in self.rows.values()),9054)
        self.assertEqual(sum(int(r['changed_cells']) for r in changed),728)
        self.assertEqual(sum(int(r['columns_equal']) for r in changed),244)
        self.assertEqual(sum(int(r['tuples_equal']) for r in changed),156)
        self.assertEqual(len(self.details),740)

    def test_types_unknown_and_missing(self):
        self.assertEqual(score({'x':{'active':False}},{'rows':{'x':{'active':0}}})[0],'mismatch')
        self.assertEqual(score({'x':{'speed':None}},{'rows':{'x':{'speed':0}}})[0],'mismatch')
        with self.assertRaisesRegex(ValueError,'incomplete projection'):
            score(truth()['visits'],{'rows':{}})
        with self.assertRaisesRegex(ValueError,'incomplete projection'):
            score({'x':{'speed':None}},{'rows':{'x':{}}})
        self.assertEqual(score({'x':{'speed':Decimal('1.00')}},{'rows':{'x':{'speed':1}}})[0],'match')

    def test_source_consistency_failure(self):
        with TemporaryDirectory(dir=ROOT) as t:
            root = Path(t)
            for tag,names in [('HI-02',('people.csv','visits.csv')),('HI-05',('windows.csv','session.json'))]:
                folder = root/tag/'inputs'
                folder.mkdir(parents=True)
                for name in names:
                    (folder/name).write_bytes((INFO/tag/'inputs'/name).read_bytes())
            path = root/'HI-02/inputs/visits.csv'
            path.write_text(path.read_text().replace('v1,sim-a','v1,sim-c'))
            with self.assertRaisesRegex(ValueError,'unresolved encounter'):
                truth(root)
            path.write_bytes((INFO/'HI-02/inputs/visits.csv').read_bytes())
            path = root/'HI-05/inputs/windows.csv'
            path.write_text(path.read_text().replace('7,60,0,','7,60,0,0'))
            with self.assertRaisesRegex(ValueError,'invalid missing value'):
                truth(root)

    def test_lexical_batch_hold(self):
        raw = '[{"wire":null,"session":null,"session":null}]'
        self.assertIn('batch held',independent([raw])[0][0]['error'])
        self.assertIn('batch held',baseline(raw)[0]['error'])

    def test_practice_and_rebuild(self):
        archive = ROOT/'results/inputs.zip'
        with ZipFile(archive) as z:
            self.assertEqual(set(z.namelist()),{'wire/A.json','wire/B.json','wire/visits.json',
                  'pin/session.json','reference/people.csv','reference/visits.csv','reference/windows.csv'})
            self.assertIsNone(z.testzip())
            for k,p in KIT.items():
                self.assertEqual(z.read(k),p.read_bytes())
        with TemporaryDirectory(dir=ROOT) as t:
            out = Path(t)/'fresh'
            run(out)
            expected = ROOT/'results'
            self.assertEqual(sorted(p.name for p in out.iterdir()),sorted(p.name for p in expected.iterdir()))
            for p in out.iterdir():
                self.assertEqual(p.read_bytes(),(expected/p.name).read_bytes(),p.name)


if __name__=='__main__':
    unittest.main()
