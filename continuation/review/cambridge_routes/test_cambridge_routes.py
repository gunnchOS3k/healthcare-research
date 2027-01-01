import csv
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from itertools import combinations

H=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('route_case',H/'check_routes.py')
a=importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


class Review(unittest.TestCase):
    def test_rebuild(self):
        with TemporaryDirectory(dir=H) as folder:
            a.write(Path(folder))
            for p in H.glob('*.csv'):
                self.assertEqual(p.read_bytes(),(Path(folder)/p.name).read_bytes())

    def test_scope(self):
        rows=a.read(H/'routes.csv')
        self.assertEqual((len(rows),len(set(r['candidate'] for r in rows))),(8,7))
        self.assertEqual(sum(r['status']=='conference_excluded' for r in rows),2)
        self.assertEqual([int(r['minimum_wrong']) for r in rows],[19,42,64,18,7,267,5,13])

    def test_pair_proof(self):
        for key,summary in zip(a.SCOPE,a.read(H/'routes.csv')):
            _,base,extra,records=a.source(key)
            buckets={}
            for _,row,x in records:
                buckets.setdefault(tuple(row[b] for b in base),[]).append((row,x))
            conflicts=set()
            errors=0
            for block in buckets.values():
                values=[x for _,x in block]
                errors+=min(sum(x!=choice for x in values) for choice in set(values))
                for (r,x),(s,y) in combinations(block,2):
                    if x!=y:
                        conflicts.add(frozenset(k for k in extra if r[k]!=s[k]))
            self.assertEqual(errors,int(summary['minimum_wrong']))
            for n in range(len(extra)+1):
                solutions=['+'.join(t) for t in combinations(extra,n) if all(c.intersection(t) for c in conflicts)]
                if solutions:
                    break
            self.assertEqual('|'.join(solutions),summary['minimum_extra_fields'])

    def test_saved_counts(self):
        for key in a.SCOPE:
            for _,r,x in a.source(key)[3]:
                if key[0]=='C01':
                    self.assertEqual(x,r['both_within_5'])
                if key[0]=='C02':
                    self.assertEqual(int(x),int(r['traces'])-int(r['fit_wrong'])-int(r['fit_ties']))
                if key[0]=='C03':
                    self.assertEqual(int(x),int(r['cases'])-sum(int(r[k]) for k in 'initial_veto over_budget post_veto displaced count_error'.split()))
                if key==('C04','WT'):
                    self.assertEqual(int(x)+int(r['min_missed_zero_idle']),120)
                if key==('C04','ASSETS'):
                    self.assertEqual(int(x.split('|')[0])+int(r['auto_intended']),60)
                if key[0]=='G19':
                    self.assertEqual(int(x)+int(r['held']),4)
