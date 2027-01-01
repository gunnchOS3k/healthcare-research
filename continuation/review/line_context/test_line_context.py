"""Offline source-to-claim checks. No imports from the historical projects."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from math import pi
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import audit
import replay

ROOT=Path(__file__).resolve().parent
PROJ=ROOT/'../../../projects'


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


class Inventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines=rows(ROOT/'results/lines.csv')
        cls.anchors=rows(ROOT/'results/anchors.csv')
        cls.refs=rows(ROOT/'results/references.csv')

    def test_partition_and_human_holds(self):
        prior=rows(ROOT/'../numeric_review/lines.csv')
        used={r['inventory'] for r in prior if int(r['earlier_checks'])+int(r['detail_entries'])}
        now={r['inventory'] for r in self.lines}
        self.assertFalse(used & now)
        self.assertEqual((len(used),len(now),len(used|now)),(402,58,460))
        self.assertEqual(Counter(r['category'] for r in prior if r['inventory'] not in used|now),
                         {'references':22,'heading':8})
        self.assertEqual(Counter(r['scope'] for r in self.lines),
                         {'replay':29,'partial':10,'scope':8,'citation':8,'external count':2,'qualified':1})
        self.assertTrue(all(r['human']=='open' and r['unresolved'] for r in self.lines))
        self.assertEqual({r['candidate'] for r in self.lines if r['document']=='QI01'},{'G20'})

    def test_columns_include_every_digit_once(self):
        self.assertEqual(len(self.anchors),183)
        table=defaultdict(list)
        for r in self.anchors:
            table[r['inventory']].append(r)
        for r in self.lines:
            line=(ROOT/r['original']).read_text().splitlines()[int(r['line'])-1]
            self.assertEqual(sha256(line.encode()).hexdigest(),r['line_sha256'])
            indexes=[]
            for j in table[r['inventory']]:
                a,b=int(j['start'])-1,int(j['end'])
                self.assertEqual(line[a:b],j['span'])
                indexes.extend(k for k in range(a,b) if line[k].isdigit())
            self.assertEqual(indexes,[i for i,t in enumerate(line) if t.isdigit()])
            self.assertEqual(len(table[r['inventory']]),int(r['anchors']))
        self.assertEqual(table['126'][0]['span'],'−06:00')
        self.assertEqual(table['201'][-1]['span'],'²')
        self.assertEqual([r['span'] for r in table['468']],['HQ-05','G20'])

    def test_references_and_sample_counts(self):
        self.assertEqual(len(self.refs),22)
        self.assertEqual({r['registry_key'] for r in self.refs},
                         {r['registry_key'] for r in self.anchors if r['role']=='citation'})
        previous=rows(ROOT/'../number_inventory.csv')
        for r in self.refs:
            bib=previous[int(r['reference_inventory'])-2]
            self.assertEqual((bib['draft'],bib['line']),(r['document'],r['bibliography_line']))
        self.assertEqual([r['span'] for r in self.anchors if r['role']=='published sample'],['31,627','195'])

    def test_rebuild_and_fingerprints(self):
        self.assertEqual(len(audit.freeze_check()),68)
        with TemporaryDirectory(dir=ROOT) as folder:
            self.assertEqual(audit.write(Path(folder)),{'lines':58,'anchors':183,'references':22})
            for name in ('lines','anchors','references'):
                file=name+'.csv'
                self.assertEqual((ROOT/'results'/file).read_bytes(),(Path(folder)/file).read_bytes())


class HandChecks(unittest.TestCase):
    def test_count_strict_reversals(self):
        # Equal weights shift by d. One 10 pp mix step contributes only 0.6 pp.
        # A strict reversal at |d|=1 needs at least two steps in one direction.
        grid=rows(PROJ/'HW-01/results/exit_grid.csv')
        actual=Counter(r['within_pp'] for r in grid if r['reversal']=='True')
        self.assertEqual(actual,{'-1':sum(range(1,10)),'1':45})

    def test_writer_order_and_calendar(self):
        a,b=[json.loads((PROJ/f'HI-05/results/bundle-{i}.json').read_text())['entry'] for i in 'AB']
        def types(entries):
            return [e['resource']['resourceType'] for e in entries]
        self.assertEqual(types(a),['Device']+['Observation']*12+['Provenance'])
        self.assertEqual(types(b),['Provenance','Device']+['Observation']*12)
        self.assertNotEqual(types(a)[::-1],types(b))
        self.assertEqual([o['fullUrl'] for o in a[1:-1]],[o['fullUrl'] for o in b[2:]][::-1])
        def by_time(entries):
            return {e['resource']['id']:datetime.fromisoformat(
                e['resource']['effectivePeriod']['start'].replace('Z','+00:00'))
                    for e in entries if 'effectivePeriod' in e['resource']}
        utc,local=map(by_time,[a,b])
        self.assertEqual(utc,local)
        self.assertEqual(sum(utc[k].day!=local[k].day for k in utc),7)

    def test_first_minute_residual_and_distinct_credits(self):
        r=rows(PROJ/'HI-03/clean.csv')[9]
        self.assertEqual(int(r['time_ms'])+54-57000,56)
        original=rows(PROJ/'HI-03/results/audit.csv')
        credits={r['rule']:int(r['credited']) for r in original if
                 (r['scenario'],r['device'],r['minute'])==('clock+gap+copy+unit','A','1')}
        self.assertEqual(credits,{'rows':10,'strict':6,'reconcile':8})
        # Neither a missing nor a valid-but-swapped unit label can be recovered from row count.
        self.assertTrue(any('unit' in r['truth'] and 'unit' not in r['alarms'] and r['rule']=='reconcile'
                            for r in original))

    def test_neighbor_cutoff_using_weekly_prefixes(self):
        data=rows(PROJ/'AI-01/demand.csv')
        ties=changes=0
        for name in ('Meadow','Harbor','Central','Market'):
            y=[int(r[name]) for r in data]
            cumulative=[0]
            for v in y:
                cumulative.append(cumulative[-1]+v)
            week=lambda t:cumulative[t]-cumulative[t-7]
            for t in range(63,len(y)):
                candidates=list(range(t-56,t,7))
                by_distance=lambda j:abs(week(t)-week(j))
                older=sorted(candidates,key=by_distance)
                newer=sorted(candidates[::-1],key=by_distance)
                ties+=by_distance(older[2])==by_distance(older[3])
                changes+=sum(y[i] for i in older[:3])!=sum(y[i] for i in newer[:3])
        self.assertEqual((ties,changes),(95,76))

    def test_lever_extrema_and_nonadjacency(self):
        data=rows(PROJ/'WR-01/traces.csv')
        self.assertAlmostEqual(float(data[0]['ax']),.18*pi,places=8)
        peak=next(r for r in data if r['motion']=='pulse' and r['sample']=='100')
        self.assertAlmostEqual(float(peak['az']),-.05*7.35**2)
        self.assertAlmostEqual(float(peak['wx']),.8*7.35*180/pi,places=8)
        mixed=next(r for r in data if r['motion']=='mixed' and r['sample']=='0')
        self.assertAlmostEqual(float(mixed['ay']),-.8*.05*7*pi,places=8)
        _,pairs,metrics=replay.measures([(0,0,0),(1,2,3),(3,0,0)],{1})
        self.assertEqual((pairs,metrics['step_rms']),(0,None))

    def test_clock_placement_and_boundary(self):
        table=rows(PROJ/'DH-01/results/sessions.csv')
        # Independently rotate the input vector forward. Use absolute end times for FIFO.
        boundary=0
        for r in table:
            name=r['pattern']
            v=[60]*60
            if name in {'scattered','partial'}:
                v[::10]=[0 if name=='scattered' else 55]*6
            if name in {'mixed','burst'}:
                v[:6]=[0]*6
            if name=='mixed':
                v[30:36]=[55]*6
            s=int(r['shift'])
            v=v[-s:]+v[:-s]
            w=int(r['width_min'])
            close=0
            count=0
            for t in range(0,60,w):
                holds=[j for j in range(t,t+w) if v[j]==0 or (v[j]==55 and r['threshold_pct']=='95')]
                close=max(close,60*(t+w))+int(r['setup_sec'])+5*w+25*len(holds)
                for j in holds:
                    boundary+=close==60*(j+4)
                    count+=close>60*(j+4)
            self.assertEqual(count,int(r['breaches']))
        self.assertEqual(boundary,495)

    def test_audit_changes_decision(self):
        rows4=rows(PROJ/'HQ-05/audit.csv')
        n,bad,num=[sum(int(r[c]) for r in rows4) for c in ['eligible','invalid_complete','complete']]
        self.assertEqual((n,bad,num),(120,3,116))
        self.assertLess(Fraction(num-bad,n),Fraction(19,20))
        self.assertGreater(Fraction(num,n),Fraction(19,20))


if __name__=='__main__':
    unittest.main()
