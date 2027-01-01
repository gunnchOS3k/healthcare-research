"""Independent checks on PE-04 exercise arithmetic, dependencies and the hold."""
import copy
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results'
spec=importlib.util.spec_from_file_location('local_pe04_dispatch',ROOT/'rehearse.py')
app=importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def read_csv(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def source_row(path, line):
    return read_csv(path)[line-2]


def nodes():
    return json.loads((OUT/'inventory.json').read_text())


class DispatchTest(unittest.TestCase):
    def test_learner_inputs_and_minute_ledger(self):
        with zipfile.ZipFile(OUT/'practice.zip') as z:
            self.assertEqual(set(z.namelist()),{'events.csv','work.csv','links.csv','channels.md',
                             'learn.md','incidents.csv','checks.csv','recall.csv'})
            self.assertFalse(z.comment)
            for f in z.infolist():
                self.assertFalse(f.extra or f.comment)
                self.assertNotRegex(z.read(f.filename).decode(),r'https?://|answers[.]md|inventory[.]json')
            def rows(name):
                return list(csv.DictReader(io.StringIO(z.read(name+'.csv').decode())))
            for f,n in [('checks',2),('recall',1)]:
                self.assertEqual(len(rows(f)),4)
                for r in rows(f):
                    self.assertFalse(any(list(r.values())[n:]))
            events,work=rows('events'), rows('work')
        self.assertEqual(len(events),48)
        self.assertTrue({'state','closed_now','unresolved_min','first_event'}.isdisjoint(events[0]))
        for answer in read_csv(OUT/'checks.csv'):
            cut=int(answer['edition'][1:])
            def selected(r):
                return (r['edition'],r['rule'])==(answer['edition'],answer['rule'])
            cases=list(filter(selected,events))
            self.assertEqual(len(cases),12)
            open_minutes=closed_once=closed_now=early=uncertain=mature=observed=0
            for r in cases:
                # Count every open minute by parity of the events so far.
                times=[int(r[f]) for f in ('first','back','second') if r[f]]
                tick=sum(1 for minute in range(int(r['opened']),cut)
                         if sum(t<=minute for t in times)%2==0)
                open_minutes+=tick
                if r['case']=='Q08':
                    self.assertEqual(tick,int(answer['Q08_open_min']))
                closed_now+=len(times)%2
                closed_once+=bool(times)
                if times:
                    fully=times[0]<=cut-240
                    returned=len(times)>1 and times[1]<=times[0]+240
                    mature+=fully
                    observed+=returned and fully
                    early+=returned
                    uncertain+=not fully and len(times)==1
            staff=[]
            for r in filter(selected,work):
                staff.extend(range(int(r['start']),int(r['end'])))
            self.assertEqual(len(set(staff)),len(staff))
            earned=dict(first_misses=sum(int(r['response'])>int(r['due']) for r in cases),
                        first_closures=closed_once,closed_now=closed_now,unresolved_min=open_minutes,
                        busy=len(staff),mature=mature,mature_returns=observed,return_min=early,
                        return_max=early+uncertain)
            self.assertEqual(earned,{k:int(answer[k]) for k in earned})

    def test_fifty_two_exact_locators_and_denominators(self):
        inventory=nodes()
        figures=read_csv(OUT/'figures.csv')
        self.assertEqual(len(figures),52)
        for r in figures:
            source=source_row(ROOT/r['source'],int(r['line']))
            self.assertEqual((source['route'],source['reviewers'],source['cut'],source['rule']),
                             ('local','1',r['cut_minutes'],r['rule']))
            self.assertEqual(source[r['column']],r['value'])
            if r['quantity']=='Q08_open_min':
                self.assertEqual(source['case'],'Q08')
            node=inventory[r['panel']]
            self.assertEqual((node['fingerprint'],node['snapshot']),
                             (r['panel_digest'],r['snapshot']))
            self.assertEqual(node['measures'][r['rule']][r['quantity']],int(r['value']))
        forty=inventory['E480.window']['measures']['opened']
        self.assertEqual((forty['mature_returns'],forty['mature'],forty['return_min'],
                          forty['return_max'],forty['first_closures']),(2,3,3,6,7))

    def test_reach_using_reverse_paths_from_every_asset(self):
        inventory=nodes()
        def ancestors(node,chain=()):
            self.assertNotIn(node,chain)
            parents=inventory[node]['parents']
            found={node}
            for parent,reference in parents.items():
                self.assertEqual(reference,inventory[parent]['fingerprint'])
                self.assertEqual(inventory[node]['snapshot'],inventory[parent]['snapshot'])
                found |= ancestors(parent,chain+(node,))
            return found
        paths={k:ancestors(k) for k in inventory}
        expected={'Count480':5,'Description960':4,'InputBoth':18,'Staff960':2}
        for event in read_csv(OUT/'impact.csv'):
            seeds=set(event['seed_assets'].split('|'))
            affected={k for k,path in paths.items() if path & seeds}
            self.assertEqual(affected,set(event['quarantine'].split('|')))
            self.assertEqual(set(paths)-affected,set(filter(None,event['excluded'].split('|'))))
            self.assertEqual(len(affected),expected[event['incident']])
            self.assertEqual(event['copy_confirmation'],'unconfirmed')
        with self.assertRaises(ValueError):
            app.descendants(inventory,['unknown'])

    def test_versions_and_mutations(self):
        inventory=nodes()
        self.assertEqual(app.validate(inventory),'internal rehearsal only')
        # The same numerical miss count survives both cuts. The provenance cannot move.
        self.assertEqual(inventory['E480.time']['measures']['ready']['first_misses'],
                         inventory['E960.time']['measures']['ready']['first_misses'])
        for key in inventory:
            other=('E960' if key.startswith('E480') else 'E480')+key[4:]
            bad=copy.deepcopy(inventory)
            bad[key]['snapshot']=inventory[other]['snapshot']
            with self.assertRaises(ValueError):
                app.validate(bad)
        for change in ('parent','changed_count','denominator','omit','add','rights','reuse',
                       'code_version','wrong_destination','rehashed'):
            with self.subTest(change=change):
                bad=copy.deepcopy(inventory)
                asset=bad['E960.poster']
                if change=='parent':
                    asset['parents']['E960.description']=inventory['E480.description']['fingerprint']
                elif change=='changed_count':
                    bad['E480.count']['measures']['ready']['closed_now']=7
                elif change=='denominator':
                    bad['E480.window']['measures']['ready']['first_closures']=12
                elif change=='omit':
                    del bad['E480.description']
                elif change=='add':
                    bad['new_asset']={}
                elif change=='rights':
                    asset['clearance']='unsupported'
                elif change=='reuse':
                    asset['previous_approval']='carry forward'
                elif change=='code_version':
                    asset['build']='different'
                elif change=='wrong_destination':
                    asset['purpose']='external'
                elif change=='rehashed':
                    asset['cut_minutes']=480
                    del asset['fingerprint']
                    asset['fingerprint']=hashlib.sha256(app.encode(asset)).hexdigest()
                with self.assertRaises(ValueError):
                    app.validate(bad)
        for action in ('publish','deposit','release','submit','approve','recall','reuse','transfer',''):
            with self.assertRaises(ValueError):
                app.validate(inventory,action)

    def test_wrong_source_bytes_stop_before_reconciliation(self):
        original=Path.read_bytes
        def change(p):
            raw=original(p)
            return raw+b' ' if p.name=='decisions.csv' else raw
        with patch.object(Path,'read_bytes',change):
            with self.assertRaisesRegex(ValueError,'version differs'):
                app.reconstruct()

    def test_clean_rebuild_and_incomplete_archive(self):
        self.assertEqual(app.check_or_make(),'internal rehearsal only')
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            target=Path(d)/'rebuilt'
            app.check_or_make(target,create=True)
            for f in OUT.iterdir():
                self.assertEqual(f.read_bytes(),(target/f.name).read_bytes())
            with self.assertRaises(FileExistsError):
                app.check_or_make(target,create=True)
            (target/'figures.csv').write_bytes(b'partial')
            with self.assertRaisesRegex(ValueError,'wrong copy'):
                app.check_or_make(target)
            (target/'extra').write_text('unexpected item')
            with self.assertRaisesRegex(ValueError,'unexpected files'):
                app.check_or_make(target)


if __name__=='__main__':
    unittest.main()
