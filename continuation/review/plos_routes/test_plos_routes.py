"""Offline checks of exposure, route identity, file portability and result denominators."""
import csv
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parent
R = ROOT.parent
spec = importlib.util.spec_from_file_location('plos_preflight_local', ROOT/'inspect_routes.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as src:
        return list(csv.DictReader(src))


def data(paper, table):
    return read(R/('reading_'+paper)/'results'/(table+'.csv'))


class JournalScope(unittest.TestCase):
    def test_route_count(self):
        plan = read(R.parent/'inputs/handoff/control/papers_50.csv')
        self.assertEqual(len(plan), 50)
        for field,position in [('primary','primary'), ('alternative','alternate')]:
            expected = {r['id'] for r in plan if r[field].lower().replace(' ','') == 'plosone'}
            actual = {r['candidate'] for r in read(ROOT/'routes.csv') if r['position']==position}
            self.assertEqual(expected,actual)
            self.assertEqual(actual, {'G20'} if field=='primary' else
                             set('A01 B03 C01 C02 C05 D01 G17'.split()))
        self.assertEqual({r['disposition'] for r in read(ROOT/'routes.csv')},{'hold'})

    def test_document_evidence(self):
        docs = read(ROOT/'documents.csv')
        self.assertEqual(len(docs),5)
        self.assertEqual({d['document'] for d in docs}, set('A01 B03 C01 D01 QI01'.split()))
        self.assertEqual([d['document'] for d in docs if d['candidate']=='G20'],['QI01'])
        self.assertEqual(sum(int(d['local_link_occurrences']) for d in docs),39)
        self.assertEqual(sum(int(d['unresolved_local_links']) for d in docs),0)
        self.assertTrue(all(int(d['previous_digest_matches'])>=1 for d in docs))
        self.assertEqual([d['candidate'] for d in docs if int(d['numbered_caption_starts'])==2],
                         ['A01','D01'])
        self.assertEqual(sum(int(d['tables']) for d in docs),10)
        self.assertTrue(all(int(d['title_characters'])<250 and 0<int(d['abstract_tokens'])<300
                            and d['ai_cue']=='1' and d['short_title']==d['corresponding_cue']=='0'
                            for d in docs))

    def test_fail_on_changed_inputs(self):
        with self.assertRaisesRegex(ValueError,'Digest changed'):
            audit.validated(ROOT/'scope.sha256','0'*64)

    def test_portability_and_exact_outputs(self):
        probes = read(ROOT/'replays.csv')
        self.assertEqual(len(probes), 16)
        by_arm = {a:[x for x in probes if x['arm']==a] for a in ('followup_only','all_declared')}
        a,b=by_arm.values()
        self.assertEqual([r['candidate'] for r in a if r['outcome']=='exact'],['G17','G20'])
        self.assertEqual({r['outcome'] for r in b},{'exact'})
        self.assertEqual([sum(int(row['byte_equal']) for row in arm) for arm in (a,b)], [7,47])
        for x,y in zip(a,b):
            self.assertEqual(x['candidate'],y['candidate'])
            self.assertEqual(int(y['staged'])-int(x['staged']),int(y['outside_declared']))
            if x['outcome']!='exact':
                self.assertEqual(x['outcome'],'missing_declared_path')
                self.assertEqual(x['written'],'0')
                self.assertTrue(x['first_missing_path'].startswith('../'))
                inp=R/('reading_'+x['candidate'].lower())/'inputs.sha256'
                self.assertIn(x['first_missing_path'],inp.read_text())

    def test_regenerate_isolated(self):
        with TemporaryDirectory(dir=ROOT) as folder:
            audit.write_tables(Path(folder))
            for name in ('routes.csv','documents.csv','replays.csv'):
                self.assertEqual((ROOT/name).read_bytes(),(Path(folder)/name).read_bytes())


class ResultChecks(unittest.TestCase):
    def test_a01_positions(self):
        links=data('a01','links')
        self.assertEqual((len(links),sum(r['visit']!=r['arrival_order_source'] for r in links)),(3801,776))
        decisions=data('a01','decisions')
        self.assertEqual((len(decisions),sum(r['key_pick']!=r['position_pick'] for r in decisions)),(164,0))

    def test_b03_changed_truth(self):
        windows=data('b03','windows')
        for block,bad in [('low',48),('high',0)]:
            group=[r for r in windows if (r['layout'],r['lost'],r['block'])==('original','2',block)]
            deviations=[abs(float(r['full_mean_deg_s'])-float(r['visible_mean_deg_s'])) for r in group]
            self.assertEqual((len(group),sum(x>2.5 for x in deviations)), (48,bad))
            self.assertTrue(all(r['rows8']=='1' for r in group))

    def test_c01_slide(self):
        group=[r for r in data('c01','decisions') if r['method']=='position' and float(r['slide_ms'])>0]
        checks=[(float(r['peak_error_pct'])<=5,float(r['normalized_rms_error_pct'])<=5) for r in group]
        self.assertEqual((len(group),checks.count((True, True)),checks.count((True,False))),(18,4,8))

    def test_c02_identifiability(self):
        traces=data('c02','traces')
        for schedule,answers in [('sparse',(8,37)),('selected',(12,40))]:
            group=[r for r in traces if (r['schedule'],r['loss'],r['clock'])==(schedule,'none','1')]
            self.assertEqual(len(group),40)
            self.assertEqual(tuple(sum('|' not in r[key] and abs(float(r[key])-float(r['truth_hz']))<=0.25
                                       for r in group) for key in ['projected_hz','fit_hz']),answers)
        self.assertEqual([int(r['traces'])-int(r['held']) for r in data('c02','releases')
                         if r['loss']=='none' and r['clocks']=='exact' and r['extra_rms']=='0.05'
                         and r['schedule'] in {'sparse','selected'}], [17,14])

    def test_c05_count_imbalance(self):
        row,=[r for r in data('c05','secondary') if r['spacing']=='0.55' and r['rule']=='detected']
        a=int(row['a1'])-int(row['a2'])
        b=int(row['b1'])-int(row['b2'])
        self.assertEqual((60*a+44*b,60*a+80*b),(-8,1360))
        self.assertEqual(int(row['reported1'])-int(row['reported2']),-8)
        self.assertEqual(int(row['reference1'])-int(row['reference2']),1360)

    def test_d01_screen(self):
        for screen,passes in [('point',65),('local',10),('strict',0)]:
            rows=[x for x in data('d01','decisions') if x['benchmark']=='inclusive' and x['screen']==screen]
            self.assertEqual(len({r['tract'] for r in rows}),201)
            self.assertEqual(sum(x['result']=='pass_both' for x in rows),passes)
            if screen=='local':
                self.assertEqual(sum(x['result']=='pass_both' and int(x['rank'])<=10 for x in rows),7)

    def test_g17_repeated_views(self):
        conditions=[x for x in read(R/'reading_g17/forms.csv') if x['shown']=='2']
        self.assertEqual((len(conditions),sum(int(x['appearances']) for x in conditions)),(432,1152))
        self.assertEqual(sum(int(x['fails']) for x in conditions if x['observed']=='pass'),456)
        self.assertEqual(sum(int(x['appearances']) for x in conditions if x['strict']=='hold'),528)

    def test_g20_possible_pairs(self):
        inputs=read(R/'reading_g20/counts.csv')
        eligible=[(int(r['successful']),int(r['scope'])) for r in inputs if int(r['scope'])>=2]
        self.assertEqual((len(eligible),sum(i==n for i,n in eligible),sum(i>=2 for i,n in eligible)),(7,3,6))


if __name__ == '__main__':
    unittest.main()
