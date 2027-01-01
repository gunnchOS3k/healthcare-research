from pathlib import Path
from itertools import combinations
from fractions import Fraction as F
from tempfile import TemporaryDirectory
import unittest
import panels as p

class CheckPanel(unittest.TestCase):
    def test_every_trial(self):
        panels,locations,stats=p.get()
        self.assertEqual(len(stats),123)
        self.assertEqual(sum(r['locations'] for r in stats if r['phase']=='development'),732)
        for step,count,changed in [('development',24,9),('challenge',6,3)]:
            valid=[x for x in stats if x['phase']==step and x['locations']>0]
            self.assertEqual(len(valid),count)
            self.assertEqual(sum(x['different']>0 for x in valid),changed)
    def test_optimal_without_pruning(self):
        data,all_fields,_=p.get()
        for schema,locations in all_fields.items():
            train=data[schema,'development']
            for bundled in (True,False):
                groups=sorted({field[2] for field in locations}) if bundled else sorted(locations)
                # No unbundled option using >3 fields can beat the observed
                # complete 2- or 3-field cover under the minimum-size tie rule.
                opts=[]
                for n in range(1+(len(groups) if bundled else 3)):
                    for cols in combinations(groups,n):
                        chosen=frozenset(f for f in locations if (f[2] if bundled else f) in cols)
                        missed=sum(bool(changed) and not(changed&chosen) for changed in train.values())
                        opts.append(((missed,len(chosen)),chosen))
                self.assertEqual(min(opts,key=lambda v:v[0])[0][0],0)
                for k in range(len(locations)+1):
                    best=min(score for score,q in opts if len(q)<=k)
                    expected=sorted([q for score,q in opts if score==best],key=lambda s:sorted(s))
                    got=p.choices(p.candidates(locations,dict(reversed(list(train.items()))),bundled),k)
                    self.assertEqual(expected,got)
    def test_exact_random(self):
        for n in range(1,9):
            for m in range(n+1):
                for k in range(n+1):
                    subsets=list(combinations(range(n),k))
                    hits=sum(any(i<m for i in picks) for picks in subsets)
                    self.assertEqual(F(hits,len(subsets)),p.chance(n,m,k))
        with self.assertRaises(ValueError):p.chance(12,1,13)
    def test_frozen_predictions(self):
        rows=p.read(p.D/'results/comparisons.csv')
        self.assertEqual(len(rows),106)
        for row in rows:
            if row['rule']=='full':
                for phase in ('development','challenge'):
                    self.assertEqual(row[phase+'_changed'],row[phase+'_found'])
        tied=next(r for r in rows if (r['family'],r['rule'],r['budget'])==('motion','names','12'))
        self.assertEqual([tied[k] for k in ('tied','development_found','tied_low','tied_high')],['2','4','0','2'])
        flags=p.read(p.D/'results/outcomes.csv')
        self.assertFalse(any(r['changed']=='0' and r['detected']=='1' for r in flags))
        for r in rows:
            same=[q for q in flags if all(q[k]==r[k] for k in ('family','rule','budget'))]
            for phase in ('development','challenge'):
                a=[q for q in same if q['phase']==phase]
                self.assertEqual(sum(int(q['detected']) for q in a),int(r[phase+'_found']))
                self.assertEqual(sum(F(q['random_hit']) for q in a),F(r[phase+'_exact']))
    def test_files(self):
        with TemporaryDirectory() as d:
            p.build(Path(d))
            self.assertEqual({x.name:x.read_bytes() for x in Path(d).glob('*.csv')},
                             {x.name:x.read_bytes() for x in (p.D/'results').glob('*.csv')})
