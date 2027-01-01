import csv,unittest
import maps as m
def rows(p):return list(csv.DictReader((m.D/p).read_text().splitlines()))
class Maps(unittest.TestCase):
    def test_generate(self):
        for k,v in m.produce().items():self.assertEqual((m.D/k).read_bytes(),v)
    def test_routes(self):
        d=rows('paths.csv')
        self.assertEqual(len(d),480)
        for r in d:
            self.assertEqual(int(r['wait']),sum(int(v) for k,v in r.items() if k.startswith('wait_')))
            self.assertEqual(int(r['elapsed']),int(r['exit'])-int(r['arrival']))
            self.assertEqual(int(r['elapsed']),sum(int(r[k]) for k in ['active_review','active_desk','active_return','wait','form']))
            self.assertEqual(int(r['form']),8*int(r['repeat']))
    def test_pairs(self):
        d=rows('changes.csv')
        self.assertEqual(len(d),240)
        for r in d:
            self.assertEqual(sum(int(r[k]) for k in ('first_queue','return_queue','review_queue')),int(r['wait_change']))
            self.assertEqual(int(r['wait_change'])+int(r['desk_work']),int(r['exit_change']))
        self.assertEqual([(r['setting'],r['id'],r['wait_change']) for r in d if int(r['wait_change'])>0],[('2-0-0','6','10')])
        self.assertEqual([(r['wait_change'],r['exit_change']) for r in d if r['setting']=='2-0-0' and r['id']=='2'],[('-23','-28')])
    def test_work(self):
        d=rows('field_audit.csv')
        self.assertEqual(len(d),52)
        for rule,counts in [('dual',(23,0,['v2'])),('prefill',(11,0,['v4'])),('confirm',(12,4,[]))]:
            f=[r for r in d if r['rule']==rule and r['trial']=='original']
            self.assertEqual((sum(int(r['typed']) for r in f),sum(int(r['checks']) for r in f),[r['visit'] for r in f if r['outcome']!='complete']),counts)
        for r in d:
            if r['trial']!='original':self.assertEqual((r['outcome'],r['typed'],r['checks']),('hold','',''))
    def test_unknown(self):
        r=m.table('informatics/HI-04/inputs/forms.csv')[1]
        with self.assertRaises(ValueError):m.workflow(r,'fast')
        with self.assertRaises(AssertionError):m.workflow(dict(r,desk_language=''),'dual')
        self.assertEqual(m.workflow(dict(r,desk_route='',intake_route=''),'dual')['reason'],'route conflict')
