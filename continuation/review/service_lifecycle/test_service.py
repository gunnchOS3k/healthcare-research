"""Private controls, independent checks and clean byte rebuild."""
from collections import Counter
from itertools import combinations,product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile
import re
import unittest

from common import ROOT,INPUT,read
from run import build
import gates
import features


def table(name):
    return read(ROOT/'results'/(name+'.csv'))


def ints(r,fields):
    return tuple(int(r[k]) for k in fields.split())


def matching(rows,head,n):
    return [r for r in rows if list(r.values())[:n]==list(head.values())[:n]]


DEMAND = (85,80,70,75,65,45,40)*3
FREE = (195,210,180,210,180,210,225)*3


def simulate(m,outage,feed,relief,ages=False):
    # Individual reports for trace assertions, scalar accounting to check every shift subset.
    queue,held,ledger = [],[],[]
    total = pending = hidden = work = 0
    for d,(n,minutes) in enumerate(zip(DEMAND,FREE),1):
        slots = (2+int(d in relief))*(minutes//m) if d>outage else 0
        if d<=outage and feed!='intact':
            hidden += n//4
            if ages:
                held += [d]*(n//4)
                queue += [d]*(n-n//4)
        elif ages:
            queue += [d]*n
        if feed=='reconciled' and d==outage+3:
            work = hidden
            hidden = 0
            if ages:
                queue = sorted(held+queue)
                held = []
        pending += n
        spent = min(work,slots)
        work -= spent
        done = min(pending-hidden,slots-spent)
        pending -= done
        total += pending
        if ages:
            wait = d-queue[0] if done else -1
            queue = queue[done:]
            age = d-min(queue+held) if queue or held else -1
            ledger.append((d,slots,spent,done,pending,len(queue),len(held),wait,age))
    return pending,total,relief,ledger


class Queue(unittest.TestCase):
    def test_all_calendars_and_traces(self):
        rows,daily = table('DH-03'),table('daily')
        self.assertEqual((len(rows),len(daily)),(96,2016))
        self.assertEqual(sum(DEMAND),1380)
        for r in rows:
            m,o,k = ints(r,'minutes outage shifts')
            options = combinations(range(o+1,o+8),k)
            end,area,days,_ = min(simulate(m,o,r['feed'],s) for s in options)
            self.assertEqual(r['relief_days'],'+'.join(map(str,days)) or 'none')
            self.assertEqual(ints(r,'pending report_days handled relief_minutes'),
                             (end,area,1380-end,sum(FREE[d-1] for d in days)))
            expected = simulate(m,o,r['feed'],days,True)[-1]
            selected = matching(daily,r,4)
            self.assertEqual([ints(t,'day slots clerical handled actual visible missing wait age')
                              for t in selected],expected)
            clear = next((d-o for d,s,x,h,p,v,g,w,a in expected if d>o and not p),-1)
            screen = next((d-o for d,s,x,h,p,v,g,w,a in expected if d>o and not v),-1)
            later = sum(t[4]>0 for t in expected[o+clear:]) if clear>0 else -1
            self.assertEqual(ints(r,'screen_clear actual_clear later_positive'),(screen,clear,later))
            self.assertEqual(ints(r,'peak max_completed_wait clerical_slots'),
                             (max(t[4] for t in expected),max(t[7] for t in expected),sum(t[2] for t in expected)))

    def test_minimum_and_visible_discrepancy(self):
        rows = table('DH-03')
        for threshold in table('minimum'):
            choices = [int(r['shifts']) for r in matching(rows,threshold,3) if r['pending']=='0']
            self.assertEqual(threshold['shifts_for_empty_day21'],str(min(choices)) if choices else '')
            self.assertEqual(int(threshold['feasible']),int(bool(choices)))
        cases = {r['feed']:r for r in rows if ints(r,'minutes outage shifts')==(6,2,7)}
        self.assertEqual(ints(cases['unmatched'],'pending visible missing screen_clear actual_clear'),(41,0,41,4,-1))
        self.assertEqual(ints(cases['reconciled'],'pending actual_clear later_positive clerical_slots'),(0,5,9,41))


def catalogue(a,b,t):
    jobs = {'P1':('Data',7,12)}
    if t==30:
        jobs['P6']=('Desk',30,6)
    if a:
        jobs.update({'P2':('Desk',14,5),'P4':('Data',14,10)})
    if b:
        jobs['P5']=('Design',14,6)
        if t==30:
            jobs['P3']=('Design',21,8)
    return jobs


def feasible(jobs,ids,routing,c):
    # Assign one case at a time to the latest available week before each deadline.
    capacities = {(k,d):c*(3 if routing=='pool' else 1) for k in ('pool','Data','Desk','Design')
                  for d in (7,14,21,28)}
    for feature in sorted(ids,reverse=True):
        owner,due,n = jobs[feature]
        key = owner if routing=='owner' else 'pool'
        for _ in range(n):
            day = next((d for d in (28,21,14,7) if d<=due and capacities[key,d]),None)
            if day is None:
                return False
            capacities[key,day] -= 1
    return True


class Scheduling(unittest.TestCase):
    def test_enumeration_and_milestones(self):
        grid,trace,work = table('DH-05'),table('matrix'),table('assignments')
        self.assertEqual((len(grid),len(trace)),(64,384))
        for r in grid:
            a,b,t,c = ints(r,'owners verification limit capacity')
            jobs = catalogue(a,b,t)
            ids = sorted(jobs)
            rule = r['routing']
            options = [(-n,-sum(jobs[i][2] for i in chosen),chosen) for n in range(len(ids)+1)
                       for chosen in combinations(ids,n) if feasible(jobs,chosen,rule,c)]
            count,cases,selected = min(options)
            required = next(x for x in range(13) if feasible(jobs,ids,rule,x))
            self.assertEqual(ints(r,'traceable scheduled capacity_misses total_open cases min_capacity'),
                             (len(ids),-count,len(ids)+count,6+count,-cases,required))
            self.assertEqual(r['selected'],'+'.join(selected) or 'none')
            records = matching(trace,r,5)
            self.assertEqual(sorted(x['id'] for x in records if x['traceable']=='1'),ids)
            self.assertEqual(sorted(x['id'] for x in records if x['scheduled']=='1'),list(selected))
            by_day,by_id = Counter(),Counter()
            delegated = 0
            for task in matching(work,r,5):
                owner,due,expected = jobs[task['id']]
                d,n = ints(task,'day cases')
                self.assertLessEqual(d,due)
                self.assertIn(d,(7,14,21,28))
                self.assertEqual(task['owner'],owner)
                if rule=='owner':
                    self.assertEqual(task['executor'],owner)
                if task['executor']!=owner:
                    delegated += n
                by_day[d,task['executor']] += n
                by_id[task['id']] += n
            self.assertEqual(delegated,int(r['delegated']))
            self.assertEqual(dict(by_id),{i:jobs[i][2] for i in selected})
            self.assertLessEqual(max(by_day.values(),default=0),c)

    def test_reused_script_is_invalid(self):
        rows = features.source('DH-05/features.csv')
        rows[1]['script'] = rows[0]['script']
        with patch.object(features,'source',side_effect=[rows,[]]):
            with self.assertRaises(ValueError):
                list(features.matrix(0,0,30))


def valid_set(age,lead,horizon):
    # Each confirmed document supports an interval of potential dates. Intersect gate unions.
    days = set(range(15,91))
    for dates in ((0,45),(20,),(5,45),(7,45),(25,),(15,45)):
        coverage = set()
        for d in dates:
            coverage.update(range(d+lead,d+age-horizon+1))
        days &= coverage
    return days


class Dossier(unittest.TestCase):
    def test_all_windows_and_calendar_intersections(self):
        grid,windows,calendar = table('RA-05'),table('windows'),table('calendar')
        self.assertEqual((len(grid),len(calendar)),(54,1368))
        for r in grid:
            limit,lead,horizon,cadence = ints(r,'valid_days lead_days horizon cadence')
            days = valid_set(limit,lead,horizon)
            zero = valid_set(limit,lead,0)
            meeting = set(range(15,91,cadence))
            valid = days&meeting
            eligible = zero&meeting
            segments = matching(windows,r,3)
            spans = set()
            for w in segments:
                a,b,n = ints(w,'first_day last_day length')
                self.assertEqual(n,b-a+1)
                self.assertNotIn(a-1,days)
                self.assertNotIn(b+1,days)
                spans.update(range(a,b+1))
            self.assertEqual(spans,days)
            self.assertEqual(ints(r,'meetings eligible_days windows eligible_meetings first_day last_day '
                                    'date_only horizon_losses'),
                             (len(meeting),len(days),len(segments),len(valid),min(valid,default=-1),
                              max(valid,default=-1),len(eligible),len(eligible-valid)))
            self.assertEqual({int(x['meeting']) for x in matching(calendar,r,3) if x['discussion_only']=='1'},days)

    def test_dossier_cutoffs_ages_and_inclusive_limits(self):
        merged = gates.source('RA-05/dossier.csv')+gates.source('RA-05/additions.csv')
        for row in table('dossier'):
            cutoff,end,limit = ints(row,'cutoff required_through valid_days')
            refs = [r for r in merged if r['gate']==row['gate'] and int(r['review_day'])<=cutoff]
            if not refs:
                self.assertEqual((row['passed'],row['reason']),('0','absent'))
            else:
                ref = sorted(refs,key=lambda x:int(x['review_day']))[-1]
                age = end-int(ref['review_day'])
                self.assertEqual((row['record'],int(row['age_at_end'])),(ref['record'],age))
                self.assertEqual(int(row['passed']),int(ref['result']=='verified' and age<=limit))
        self.assertEqual(valid_set(30,5,0),{30,50})
        self.assertEqual(valid_set(30,0,7),set())

    def test_duplicate_timestamp_rejected(self):
        rows = gates.source('RA-05/dossier.csv')
        with patch.object(gates,'source',return_value=rows+rows[:1]):
            with self.assertRaises(ValueError):
                gates.index(False)


class Packaging(unittest.TestCase):
    def test_controls_and_clean_regeneration(self):
        refs = table('controls')
        self.assertEqual(len(refs),6)
        self.assertEqual(sum(int(r['rows']) for r in refs),564)
        self.assertTrue(all(r['rows']==r['exact_matches'] for r in refs))
        with TemporaryDirectory(dir=ROOT) as folder:
            temp = Path(folder)/'rebuild'
            build(temp)
            expected = ROOT/'results'
            self.assertEqual(sorted(p.name for p in temp.iterdir()),sorted(p.name for p in expected.iterdir()))
            for p in temp.iterdir():
                self.assertEqual(p.read_bytes(),(expected/p.name).read_bytes(),p.name)
            with self.assertRaises(FileExistsError):
                build(temp)

    def test_only_supplied_inputs(self):
        with ZipFile(ROOT/'results/inputs.zip') as z:
            expected = {f'{p.parents[1].name}/{p.name}':p for p in INPUT.glob('*/inputs/*.csv')}
            self.assertEqual(len(expected),5)
            self.assertEqual(sorted(z.namelist()),sorted(expected))
            for name,p in expected.items():
                self.assertEqual(z.read(name),p.read_bytes())

    def test_chart_and_links(self):
        root = ElementTree.parse(ROOT/'results/recovery.svg').getroot()
        self.assertEqual([len(x.attrib['points'].split()) for x in root.findall('.//{*}polyline')],[21,19,21,19])
        for f in ROOT.glob('*.md'):
            for link in re.findall(r'\]\(([^)]+)\)',f.read_text()):
                self.assertTrue((ROOT/link).is_file(),link)


if __name__=='__main__':
    unittest.main()
