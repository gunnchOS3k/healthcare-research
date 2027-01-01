from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import archive
import independent
import run


class Reuse(TestCase):
    def test_index(self):
        archive.verify_sources()
        files,pairs=archive.catalog()
        self.assertEqual(len(files),8)
        self.assertEqual([r['after'] for r in pairs],['digital','digital','','','digital','digital'])
        self.assertEqual(sum(r['additional_paths'] for r in pairs),2)
        self.assertEqual({r['scope'] for r in archive.actual()},{'Marion','NW','timetable','NW + fictional sites'})

    def test_keys(self):
        with self.assertRaises(ValueError):
            archive.unique([dict(GEO_ID='x'),dict(GEO_ID='x')])
        with self.assertRaises(ValueError):
            archive.unique([dict(GEO_ID='')])

    def test_provenance(self):
        data,frames=archive.tracts()
        other=independent.alternative()
        self.assertEqual(sum(t['N'] for t in data),307402)
        self.assertEqual(len(data),len(other))
        self.assertEqual([r['shared_NW_ids'] for r in frames],[206,0])
        for t in data:
            self.assertEqual({k:t[k] for k in ('N','D','H','V','X','low','high')},other[t['tract']])
        lists=archive.selection(data)
        self.assertEqual(len(set(lists['original'])&set(lists['equal'])),7)

    def test_small_allocation(self):
        # Nonzero lower bound, asymmetric caps, zero-width tract, both and neither.
        rows=[]
        for i,(n,x,v,a,b) in enumerate([(5,4,3,1,0),(6,2,2,0,1),(8,4,3,1,1),(3,2,1,0,0),(5,5,2,1,0)]):
            rows.append(dict(tract=str(i),X=x,V=v,low=max(0,x+v-n),high=min(x,v),left=a,right=b))
        exact={}
        for z in product(*(range(t['low'],t['high']+1) for t in rows)):
            diff=sum((t['left']-t['right'])*(t['X']+t['V']-amount) for t,amount in zip(rows,z))
            exact.setdefault(sum(z),set()).add(diff)
        self.assertEqual(run.profile(rows),[(q,min(ds),max(ds)) for q,ds in sorted(exact.items())])
        for q,ds in exact.items():
            for maximize,target in [(False,min(ds)),(True,max(ds))]:
                z=run.fill(rows,q,maximize)
                self.assertEqual(sum(z.values()),q)
                self.assertEqual(run.value(rows,'left',z)-run.value(rows,'right',z),target)
        for bad in [min(exact)-1,max(exact)+1]:
            with self.assertRaises(ValueError):
                run.fill(rows,bad)

    def test_identical_lists(self):
        row=dict(tract='a',left=1,right=1,low=0,high=3,X=4,V=3)
        self.assertEqual(run.profile([row]),[(q,0,0) for q in range(4)])
        self.assertEqual(run.summarize([row])['loose_high'],3)

    def test_all_profiles(self):
        self.assertEqual(independent.verify(run.profile),(141932,70,5768,4))

    def test_bounds(self):
        rows=archive.read(archive.HERE/'results/regional.csv')
        self.assertEqual(tuple(int(rows[0][k]) for k in ('loose_low','loose_high','paired_low','paired_high')),(-855,1593,117,621))
        self.assertEqual(sum(int(r['reversal_totals'])>0 for r in rows[:12]),2)
        rec=next(r for r in rows if r['rule_a']=='X_count' and r['rule_b']=='counts')
        self.assertEqual((rec['first_reversal'],rec['last_reversal']),('471','9736'))

    def test_rebuild(self):
        saved=archive.HERE/'results'
        with TemporaryDirectory(dir=archive.HERE) as folder:
            path=Path(folder)/'outputs'
            run.build(path)
            self.assertEqual({p.name:p.read_bytes() for p in path.iterdir()},
                             {p.name:p.read_bytes() for p in saved.iterdir()})
