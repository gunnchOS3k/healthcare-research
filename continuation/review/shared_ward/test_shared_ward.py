"""Independent source ledger checks and closed-form validation of private outputs."""
import csv
import hashlib
import itertools
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import audit

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / 'ward_chain' / 'results'
OPS = ROOT.parents[1] / 'operations'
OUT = ROOT / 'results'


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def key(r):
    return int(r['early']), r['roster'], int(r['metres'])


def action(r):
    return ''.join(a for a, k, v in [
        ('R', 'reserve', '2'), ('D', 'cut_pct', '50'), ('C', 'clean_min', '30')
    ] if r[k] == v)


class SharedWard(unittest.TestCase):
    def test_raw_lines_and_pair_identity(self):
        raw = (SRC / 'comparison.csv').read_bytes()
        lines = raw.decode().splitlines()
        self.assertEqual(len(lines), 545)
        sample = list(csv.DictReader([lines[0]] + [lines[n-1] for n in (290,294,295,297)]))
        self.assertEqual([key(r) for r in sample], [(9, 'standard', 300)]*4)
        self.assertEqual([action(r) for r in sample], ['', 'R', 'RD', 'RDC'])
        self.assertEqual([int(r['wait_min']) for r in sample], [1365, 3930, 3748, 2826])
        self.assertEqual([int(r['departure_advance_min']) for r in sample], [0, 0, 230, 230])
        links = read(OUT / 'links.csv')
        self.assertEqual([r['project'] for r in links], ['HA-03', 'HA-04', 'FS-02'])
        self.assertEqual([int(r['reported_change_b_minus_a']) for r in links], [2565,230,-922])
        self.assertEqual([int(r['wait_saved_a_minus_b']) for r in links], [-2565,182,922])
        pairs = read(OUT / 'pairs.csv')
        self.assertEqual([r['right'] for r in pairs], ['A02', 'G05', 'G18'])
        for p in pairs:
            self.assertEqual([p[k] for k in ('left','left_lines','right_lines','shared_lines',
                             'identical_directed_pairs','unique_lines','sha256')],
                             ['G02','294|295|297','290|294','294','0','4',hashlib.sha256(raw).hexdigest()])

    def test_archived_no_change_schedules(self):
        legacy = read(OPS / 'HA-03/episodes.csv')
        current = read(SRC / 'episodes.csv')
        filtered = [{k:r[k] for k in legacy[0]} for r in current if action(r) in ('', 'R')]
        self.assertEqual(len(legacy), 2720)
        self.assertCountEqual([tuple(r.values()) for r in legacy], [tuple(r.values()) for r in filtered])
        archive = {key(r): r for r in read(OPS / 'HA-03/results.csv')}
        base = [r for r in read(SRC / 'comparison.csv') if action(r) in ('', 'R')]
        self.assertEqual(len(base),136)
        for r in base:
            old = archive[key(r)]
            group = 'hold_' if action(r) else 'pool_'
            self.assertEqual([r[k] for k in ('board','night_min','early_wait_min','late_wait_min','turnover_usd')],
                             [old[group+k] for k in ('board','night_min','early_min','late_min','usd')])

    def test_rebuild_all_metrics_from_visit_ledgers(self):
        initial = {r['visit']: r for r in read(OPS/'HA-04/discharges.csv')}
        requests = {r['visit']: r for r in read(OPS/'HA-03/requests.csv')}
        visits = defaultdict(dict)
        episodes = read(SRC/'episodes.csv')
        for r in episodes:
            cell = visits[key(r), action(r)]
            self.assertNotIn(r['visit'], cell)
            cell[r['visit']] = r
        self.assertEqual(len(episodes),10880)
        for row in read(SRC/'comparison.csv'):
            ctx, switch = key(row), action(row)
            current = visits.pop((ctx, switch))
            chosen = {v for v in requests if v.startswith('L') or int(v[1:]) <= ctx[0]}
            self.assertEqual(set(current), chosen | set(initial))
            advance = 0
            for v, src in initial.items():
                r = current[v]
                self.assertEqual((r['room'],r['clear']), (src['room'],src['clear']))
                duration = max(int(src['forms']), int(src['transport']) + (12 if ctx[2] == 900 else 0))
                reduced = (duration+1)//2 if 'D' in switch else duration
                self.assertEqual(int(r['departure']), int(src['clear']) + reduced)
                self.assertEqual(int(r['ready'])-int(r['start']), int(row['clean_min']))
                advance += duration - reduced
            self.assertEqual(int(row['departure_advance_min']), advance)
            sums = {'E':0, 'L':0}
            night = board = 0
            for v in chosen:
                self.assertEqual(current[v]['arrival'], requests[v]['arrival'])
                a, p = int(requests[v]['arrival']), int(current[v]['placed'])
                self.assertGreaterEqual(p,a)
                sums[v[0]] += p-a
                board += a <= 1440 < p
                night += max(0,p-max(a,1440))
            cost = 520*(1+max(int(r['shift_day']) for r in current.values())) + 5*len(current)
            labels = 'wait_min early_wait_min late_wait_min night_min board turnover_usd'.split()
            self.assertEqual([int(row[k]) for k in labels],
                             [sum(sums.values()),sums['E'],sums['L'],night,board,cost])
        self.assertFalse(visits)

    def test_closed_forms_all_outcomes(self):
        data = {(key(r),action(r)):r for r in read(SRC/'comparison.csv')}
        effects = read(OUT/'effects.csv')
        self.assertEqual(len(effects),340)
        for row in effects:
            y,r,d,c,rd,rc,dc,m = [int(data[key(row),s][row['outcome']])
                                   for s in ('','R','D','C','RD','RC','DC','RDC')]
            self.assertEqual([int(row[f]) for f in ('base','final','R','D','C','RD','RC','DC','RDC',
                                                   'single_sum','joint','residual')],
                             [y,m,y-r,y-d,y-c,r+d-y-rd,r+c-y-rc,d+c-y-dc,
                              y-r-d-c+rd+rc+dc-m,3*y-r-d-c,y-m,r+d+c-2*y-m])
        total = [r for r in effects if r['outcome']=='wait_min']
        self.assertEqual(sum(int(r['residual'])>0 for r in total),56)
        self.assertEqual(sum(int(r['residual'])<0 for r in total),8)
        self.assertEqual(sum(int(r['joint'])*int(r['single_sum'])<0 for r in effects
                             if r['outcome']=='late_wait_min'),5)

    def test_each_path_and_interaction_shares(self):
        data = {(key(r),frozenset(action(r))):int(r['wait_min']) for r in read(SRC/'comparison.csv')}
        totals = {key(r):r for r in read(OUT/'effects.csv') if r['outcome']=='wait_min'}
        ranges = {key(r):r for r in read(OUT/'ranges.csv')}
        paths = read(OUT/'paths.csv')
        self.assertEqual(len(paths),408)
        self.assertEqual(len(ranges),68)
        self.assertEqual(sum(int(r['opposed_group_joint_signs']) for r in ranges.values()),15)
        for ctx, row in totals.items():
            group = [r for r in paths if key(r)==ctx]
            self.assertEqual({r['order'] for r in group},{''.join(o) for o in itertools.permutations('RDC')})
            for r in group:
                order = r['order']
                for i, label in enumerate(order):
                    self.assertEqual(int(r[label]),data[ctx,frozenset(order[:i])] -
                                     data[ctx,frozenset(order[:i+1])])
                self.assertEqual(sum(int(r[k]) for k in 'RDC'), int(row['joint']))
                self.assertEqual(r['joint'], row['joint'])
            for k in 'RDC':
                avg = int(row[k]) + sum(Fraction(int(row[pair]),2)
                                        for pair in ('RD','RC','DC') if k in pair) + Fraction(int(row['RDC']),3)
                self.assertEqual(avg, Fraction(ranges[ctx][k+'_average']))
                lo, hi = min(int(r[k]) for r in group), max(int(r[k]) for r in group)
                self.assertEqual([int(ranges[ctx][k+'_'+s]) for s in ('min','max','both_signs')],
                                 [lo,hi,int(lo<0<hi)])

    def test_missing_duplicate_mislinked_and_altered_inputs(self):
        table = read(SRC/'comparison.csv')
        for bad in (table[1:], table + [table[0]]):
            with self.assertRaises(ValueError):
                audit.blocks(bad)
        table[294-2]['clean_min']='30'
        with self.assertRaisesRegex(ValueError,'control'):
            audit.linkage(table)
        with TemporaryDirectory(dir=ROOT) as d:
            p=Path(d)
            (p/'data').write_bytes(b'altered')
            (p/'list').write_text(hashlib.sha256(b'original').hexdigest()+'  data\n')
            with self.assertRaisesRegex(ValueError,'changed input'):
                audit.verify(p/'list')

    def test_byte_reconstruction(self):
        with TemporaryDirectory(dir=ROOT) as d:
            fresh = Path(d)/'results'
            audit.run(fresh)
            self.assertEqual({f.name:f.read_bytes() for f in fresh.iterdir()},
                             {f.name:f.read_bytes() for f in OUT.iterdir()})


if __name__ == '__main__':
    unittest.main()
