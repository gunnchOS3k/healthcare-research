"""Closed-form, state and byte checks for G19. Python standard library only."""
import csv
from collections import defaultdict
from itertools import product
from pathlib import Path
import importlib.util
import math
import tempfile
import unittest

HOME = Path(__file__).resolve().parent
def load_local(module):
    spec = importlib.util.spec_from_file_location('g19_' + module, HOME/(module + '.py'))
    instance = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(instance)
    return instance


g19 = load_local('audit')
aggregates = load_local('aggregates')

CONTROLS = 'access inspection content undo reversal budget'.split()
FIXTURES = ('pending_Gold', 'pending_Blue', 'saved_Gold', 'saved_Blue')


def read(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def key(row):
    return tuple(row[k] for k in CONTROLS)


def expected(settings):
    """Solve four branches directly from available channels and necessary actions."""
    access, route, visible, reverse, protection, budget = settings
    channels = {'both': {'voice', 'text'}, 'none': set(), 'voice': {'voice'}, 'text': {'text'}}[access]
    routes = {'text': {'text'}, 'either': {'voice', 'text'}, 'absent': set()}
    if visible == 'value' or not channels & routes[route]:
        return [0, 0, 0, 0]
    can_reopen = bool(channels & routes[reverse]) and budget == '6'
    if visible == 'both':
        return [4, 5, 2, 6*can_reopen]
    both_saved = 6*int(protection == 'allow' and can_reopen)
    return [5, 5, both_saved, both_saved]


class Audit(unittest.TestCase):
    def setUp(self):
        self.traces = read(HOME/'results/traces.csv')
        self.grid = read(HOME/'results/choices.csv')

    def test_closed_form_and_all_cells(self):
        paths = {(key(r), r['world']): r for r in self.traces}
        grid = {key(r): r for r in self.grid}
        universe = set(product(['voice','text','both','none'], ['either','text'], ['value','both','state'],
                               ['absent','text','either'], ['protect','allow'], ['5','6']))
        self.assertEqual(set(grid), universe)
        self.assertEqual(len(self.grid), 288)
        self.assertEqual(len(self.traces), 1152)
        for k, summary in grid.items():
            sizes = expected(k)
            solved = sum(i > 0 for i in sizes)
            actual = [int(summary[f]) for f in ('solved','held','saved_blue_unresolved','avoidable_undos')]
            self.assertEqual(actual, [solved, 4-solved, int(not sizes[-1]), int(sizes[2] == 6)])
            self.assertEqual(summary['worst_solved'], str(max(sizes)) if solved else '')
            for state, cost in zip(FIXTURES, sizes):
                t = paths[k, state]
                self.assertEqual(int(t['solved'])*int(t['steps']), cost)
                self.assertEqual(int(t['solved']), int(cost > 0))

    def test_observation_sets_before_any_choice(self):
        groups = defaultdict(set)
        for t in self.traces:
            a, route, visible, *_ = key(t)
            state, value = t['world'].split('_')
            available = not (a == 'none' or (a == 'voice' and route == 'text'))
            obs = {'both': t['world'], 'state': state, 'value': value}[visible] if available else 'unavailable'
            self.assertEqual(t['observation'], obs)
            groups[key(t), obs].add(t['commands'])
            if not int(t['solved']):
                self.assertEqual(t['commands'], 'Inspect' if available else '')
        # Chosen policies settle hidden draft values before review. No later split arises.
        self.assertTrue(all(len(actions) == 1 for actions in groups.values()))

    def test_independent_event_replay(self):
        for r in self.traces:
            actions = r['commands'].split('|') if r['commands'] else []
            self.assertEqual(len(actions), int(r['steps']))
            self.assertLessEqual(len(actions), int(r['budget']))
            state, tray = r['world'].split('_')
            live, checked, finished, avoidable = int(state == 'saved'), False, False, 0
            for i, command in enumerate(actions):
                self.assertFalse(finished)
                if command == 'Inspect':
                    self.assertEqual(i, 0)
                elif command == 'Set Gold':
                    self.assertEqual(live, 0)
                    tray, checked = 'Gold', False
                elif command == 'Review':
                    self.assertEqual(live, 0)
                    checked = tray == 'Gold'
                elif command == 'Undo':
                    self.assertEqual(live, 1)
                    self.assertNotEqual(r['undo'], 'absent')
                    self.assertFalse(r['undo'] == 'text' and r['access'] == 'voice')
                    if tray == 'Gold':
                        self.assertEqual((r['reversal'],r['content']), ('allow','state'))
                        avoidable += 1
                    live, checked = 0, False
                elif command == 'Save':
                    self.assertTrue(checked and tray == 'Gold')
                    self.assertEqual(live, 0)
                    live = 1
                elif command == 'Finish':
                    self.assertEqual((live, tray), (1, 'Gold'))
                    finished = True
                else:
                    self.fail(command)
            self.assertEqual(int(finished), int(r['solved']))
            self.assertEqual(avoidable, int(r['avoidable_undos']))

    def test_historical_subset_via_saved_replay(self):
        prior = read(HOME/'../../ergonomics/results/replay.csv')
        used = [r for r in prior if r['uptake']=='100' and r['repair_s']=='20' and r['used']=='1']
        repairs = [r for r in used if r['path']=='repair']
        self.assertEqual((len(used), len(repairs)), (2186, 421))
        hits = [(r['month'], r['entry'], str(i)) for i, r in enumerate(repairs, 1) if i%5==0]
        self.assertEqual([tuple(r.values()) for r in read(HOME/'results/triggers.csv')], hits)
        self.assertEqual((len(hits),len(set(hits)),hits[0],hits[-1]), (84,84,('1','16','5'),('12','192','420')))

    def test_perceived_usability_denominator(self):
        # Engan et al., Results, System Usability. Printed aggregates only.
        self.assertEqual(round(2600/30, 1), 86.7)
        self.assertEqual(round(2600/31, 1), 83.9)

    def test_published_mean_and_rounding_envelope(self):
        # Monotonic endpoints in hundredths of the reported unit, no corner loop.
        data = read(HOME/'published.csv')
        self.assertEqual(len(data), 2)
        for r, (mean, diff, s, t, quoted) in zip(data, [(492,125,51,48,6.56), (2690,1320,548,505,6.526)]):
            for direction, name in ((-1, 't_low'), (1, 't_high')):
                radicand = (15*(s-direction/2)**2 + 11*(t-direction/2)**2)*7/(48*26)
                endpoint = (diff+direction)/math.sqrt(radicand)
                self.assertAlmostEqual(endpoint, float(r[name]), delta=.00000051)
            self.assertLess(float(r['t_low']), quoted)
            self.assertGreater(float(r['t_high']), quoted)
            self.assertEqual(r['rounding_overlap'], '1')
            self.assertAlmostEqual(float(r['relative_pct']), 100*diff/mean, delta=.00000051)
            self.assertAlmostEqual(float(r['decrease']), diff/100)
        self.assertEqual(round(100*(14-10)/14), 29)
        with tempfile.TemporaryDirectory(dir=HOME) as temp:
            out = Path(temp)/'published.csv'
            aggregates.write(out)
            self.assertEqual(out.read_bytes(), (HOME/'published.csv').read_bytes())

    def test_locked_inputs_and_exact_bytes(self):
        with tempfile.TemporaryDirectory(dir=HOME) as temp:
            out = Path(temp)
            g19.build(out)
            expected = HOME/'results'
            self.assertEqual(sorted(p.name for p in expected.iterdir()), sorted(p.name for p in out.iterdir()))
            for file in expected.iterdir():
                self.assertEqual(file.read_bytes(), (out/file.name).read_bytes())


if __name__ == '__main__':
    unittest.main()
