"""Check generated briefs against the exact lesson inputs and counterfactuals."""
from pathlib import Path
import unittest,ast,csv
D=Path(__file__).resolve().parent
class Memos(unittest.TestCase):
    def test_alternatives_are_named(self):
        calls=[n for n in ast.walk(ast.parse((D/'lessons.py').read_text())) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='lesson']
        self.assertEqual({c.args[0].value for c in calls},{'GH-01','GH-02','GH-03','GH-04','GH-05','HP-01','HP-04'})
        for c in calls:
            k,task,rule,exercise,old,change,new,memo=map(ast.literal_eval,c.args)
            text=(D/k/'memo.md').read_text()
            self.assertIn('## Original comparison\n'+old+'\n\n## Changed assumption\n'+change+'\n\n'+new+'\n\n## What to measure',text,k)
            self.assertEqual((D.parent/'labs'/k/'memo.md').read_text(),text)
            self.assertIn(text,(D.parent/'labs'/k/'board.md').read_text())
    def test_financial_examples(self):
        with next((D/'GH-02/inputs').glob('*.csv')).open() as f:
            amounts=[int(x['cost'])-int(x['allowance']) for x in csv.DictReader(f)]
        self.assertEqual([(sum(min(cap,max(0,x)/2) for x in amounts),min(cap,sum(amounts)/2)) for cap in (30,150)],[(50,30),(80,52.5)])
        with (D/'results/HP-04.csv').open() as file:
            a={x['setting']:x for x in csv.DictReader(file)}
        self.assertEqual([[a['denial 20 fee 45 lag '+v][k] for k in ('closing_usd','pending_usd','final_usd')] for v in ('0','1')],[['-2400','0','-2400'],['-7080','4680','-2400']])
    def test_change_premises(self):
        for k,words in {'GH-03':('has a value','Erase the value on test-d','Without a value'),
                        'GH-04':('200 km','Reduce each 50 km leg','196 km'),
                        'HP-01':('In r6','Change channel_checked from 1 to 0','channel review.')}.items():
            brief=(D/k/'memo.md').read_text()
            at=[brief.index(s) for s in words]
            self.assertEqual(sorted(at),at)
