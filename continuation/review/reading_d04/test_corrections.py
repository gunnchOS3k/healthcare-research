import unittest,json,itertools
from evidence import D,build,evaluate,replay
class Recovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recs=json.loads((D/'browser.json').read_text())['report']
    def test_matrix(self):
        v=['prior','revised']
        conditions=[(1366,1),(390,1),(320,1),(320,2)]
        actual=[(r['version'],(r['width'],r['font']),r['mode'],r['choice'],r['change']) for r in self.recs if r['mode']!='toggle']
        self.assertCountEqual(actual,itertools.product(v,conditions,['keyboard','pointer'],[0,1],[False,True]))
        self.assertEqual(len(self.recs),72)
    def test_selected(self):
        for r in self.recs:
            if r['mode']=='toggle':continue
            self.assertEqual(r['timeFixed']['choice'],'slot'+str(r['choice']))
            idx=r['choice']^r['change']
            target=['Thursday 14:00','Friday 10:00'][idx]
            self.assertEqual(r['end'],'Practice complete. '+target+' selected. Nothing booked.')
            if r['mode']=='keyboard':
                self.assertEqual(r['timeFixed']['focus'],r['timeFixed']['choice'])
                self.assertEqual(r['fixed']['focus'],'location')
    def test_stale(self):
        groups=evaluate(self.recs)
        for k,g in groups.items():
            self.assertEqual(g,[8,8,8,8,8,1,0] if k[0]=='prior' else [8,8,0,0,0,1,1])
        corrupt=json.loads(json.dumps(self.recs))
        r=next(r for r in corrupt if r['version']=='revised' and 'fixed' in r)
        r['fixed']['invalid']='true'
        self.assertNotEqual(evaluate(corrupt),groups)
    def test_original(self):
        costs=replay()
        self.assertEqual(len(costs),48)
        self.assertEqual(costs['four','1324'],(23,3))
        self.assertEqual(costs['four','1234'],(26,3))
        self.assertEqual(min(r[0] for k,r in costs.items() if k[0]=='four'),23)
    def test_rebuild(self):
        self.assertEqual((D/'results.csv').read_bytes(),build().encode())
