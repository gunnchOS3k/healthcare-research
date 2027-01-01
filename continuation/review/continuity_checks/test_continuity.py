"""Separate independent verification of each fictional population."""
import csv
import tempfile
import unittest
from pathlib import Path

import staffing as w
import handoff as h
import run


def read(name):
    with (run.HERE/'results'/name).open() as f:
        return list(csv.DictReader(f))


def explicit_staffing(events,posts,action,delay,pool,until):
    # One line per vacancy-week. Each funded 40-hour assignment costs 500 or 1200.
    expenses = [0]*(until+1)
    claims = [[] for _ in expenses]
    for ident,(week,_,cost) in events.items():
        if ident in posts:
            if action=='avoid':
                continue
            week += int(action.split('_')[1])
        expenses[week] += cost
        expenses[week+delay] += 1800
        for day in range(week,week+delay):
            claims[day].append((week,ident))
    agency = 0
    for q,week in enumerate(claims):
        for rank,_ in enumerate(sorted(week)):
            if rank*40<pool:
                expenses[q] += 500
            else:
                expenses[q] += 1200
                agency += 40
    return expenses,agency


class Staffing(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(len(w.controls(w.openings())),64)

    def test_crossings(self):
        self.assertEqual(w.crossing([-1,-1,0]),(2,2,0))
        self.assertEqual(w.crossing([-1,0,1,-1]),(1,-1,1))
        self.assertEqual(w.crossing([-2,0,-1,2]),(1,3,1))
        self.assertEqual(w.crossing([-1,-1]),(-1,-1,0))

    def test_all_costs(self):
        data = read('HW-03.csv')
        posts = w.openings()
        self.assertEqual(len(data),600)
        seen = set()
        for row in data:
            ids,mode = row['posts'],row['action']
            n,p,price,end = [int(row[k]) for k in ('vacancy_weeks','relief_h','price_usd','last_week')]
            key = (ids,mode,n,p,price)
            self.assertNotIn(key,seen)
            seen.add(key)
            before,old = explicit_staffing(posts,'','avoid',n,p,end)
            after,new = explicit_staffing(posts,ids,mode,n,p,end)
            cumulative = [-price]
            for delta in (a-b for a,b in zip(before[1:],after[1:])):
                cumulative.append(cumulative[-1]+delta)
            self.assertEqual([int(row[k]) for k in ('base52_usd','changed52_usd','base_final_usd',
                                                    'changed_final_usd','base_agency_h','changed_agency_h')],
                            [sum(before[:53]),sum(after[:53]),sum(before),sum(after),old,new])
            self.assertEqual((int(row['net52_usd']),int(row['net_final_usd'])),
                             (cumulative[52],cumulative[-1]))
            first = next((i for i,x in enumerate(cumulative) if x>=0),-1)
            lasting = next((i for i in range(end+1) if min(cumulative[i:])>=0),-1)
            self.assertEqual([int(row[k]) for k in ('first_week','stable_week','reversal')],
                             [first,lasting,int(first>=0 and min(cumulative[first:])<0)])
            self.assertEqual(int(row['lost_coverage']),int(cumulative[52]>=0>cumulative[-1]))

    def test_ab_trace(self):
        path = {int(r['week']):int(r['net_usd']) for r in read('HW-trace.csv')
                if (r['posts'],r['action'])==('AB','defer_52')}
        baseline8 = 3200*2 + 2600 + 1800 + 2*500 + 3*1700 + 2*2900
        changed8 = 2600 + 3*500
        self.assertEqual([path[x] for x in (0,8,52,55,56,62)],
                         [-16000,baseline8-changed8-16000,5600,0,-5600,-15300])

    def test_errors(self):
        with self.assertRaises(ValueError):
            w.changed(w.openings(),'AA','avoid')
        with self.assertRaises(ValueError):
            w.calendar(w.openings(),6,25,52)


def minute_queue(legs,n,policy,duration,resolution):
    left = list(legs)
    ends = [0]*n
    assigned = {}
    for t in range(500):
        for server in range(n):
            if ends[server]>t:
                continue
            eligible = sorted([leg for leg in left if leg.available<=t],
                              key=lambda r:(r.available,r.case,r.unit))
            if policy=='deadline':
                eligible.sort(key=lambda r:r.deadline)
            if not eligible:
                continue
            x = eligible[0]
            left.remove(x)
            bad = bool(x.absent or x.conflict)
            extra = int(resolution.split('_')[1]) if bad and resolution!='hold' else 0
            finish = t+duration+extra
            ends[server] = finish
            assigned[x.case,x.unit] = (server,t,finish,int(extra>0),
                                      int((not bad or extra>0) and finish<=x.deadline))
        if not left:
            return assigned
    raise ArithmeticError('Unexpected queue length')


class Handoffs(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(len(h.controls(h.load()[1])),5)

    def test_all_reviewers_and_owners(self):
        source,legs = h.load()
        measures = read('HQ-04.csv')
        self.assertEqual(len(measures),48)
        for r in measures:
            n,minutes,duration = [int(r[k]) for k in ('reviewers','review_min','followup_min')]
            args = n,r['dispatch'],minutes,r['resolution']
            true = minute_queue(legs,*args)
            self.assertEqual(h.dispatch(legs,*args),true)
            eligible = {k for k in source if all(true[k,unit][-1] for unit in 'BC')}
            waiting = sorted((max(true[k,'B'][2],true[k,'C'][2]),k) for k in eligible)
            completed = {}
            for role in ('C1','C2'):
                staff = [item for item in waiting if source[item[1]]['owner_C']==role]
                available = 0
                for now in range(500):
                    if not staff:
                        break
                    if available<=now and staff[0][0]<=now:
                        release,case = staff.pop(0)
                        available = now+duration
                        completed[case] = (release,now,available,int(available<=int(source[case]['due'])))
                self.assertFalse(staff)
            self.assertEqual(h.followups(source,h.dispatch(legs,*args),duration),completed)
            successful = sum(x[-1] for x in completed.values())
            self.assertEqual((len(eligible),successful,len(eligible)-successful,8-successful),
                             tuple(int(r[k]) for k in ('timely_chains','timely_finishes',
                                                       'late_finishes','without_timely_finish')))
            self.assertEqual(sum(x[2]-x[1] for x in true.values()),int(r['active_review_min']))
            self.assertEqual(8-len(eligible),int(r['failed_chains']))

    def test_missing_and_premature(self):
        s,legs = h.load()
        by = {(x.case,x.unit):x for x in legs}
        self.assertEqual(by['T6','C'].absent,('ack',))
        self.assertEqual(by['T7','C'].conflict,('premature',))
        self.assertEqual(by['T7','C'].available,75)
        completed = h.dispatch(legs,2,'deadline',5,'fresh_5')
        self.assertFalse(completed['T5','C'].valid)
        self.assertEqual(h.followups(s,completed,10)['T3'],(75,75,85,1))
        self.assertEqual(h.followups(s,completed,10)['T7'],(85,85,95,0))
        self.assertEqual(by['T6','C'].acknowledgment,-1)
        with self.assertRaises(ValueError):
            h.dispatch(legs,0,'fifo',5,'hold')

    def test_deadline_boundary(self):
        e = h.Leg('X','B',1,5,5,10,(),())
        self.assertTrue(h.dispatch([e],1,'fifo',5,'hold')['X','B'].valid)
        self.assertFalse(h.dispatch([e],1,'fifo',6,'hold')['X','B'].valid)

    def test_all_saved_jobs(self):
        legs = read('HQ-legs.csv')
        cases = read('HQ-followup.csv')
        self.assertEqual((len(legs),len(cases)),(768,384))
        busy = {}
        for row in legs+cases:
            if row.get('start')=='':
                self.assertEqual(row['finish'],'')
                self.assertEqual(row['timely'],'0')
                continue
            k = tuple(row[x] for x in run.HQ.split())+(row.get('owner',row.get('reviewer')),)
            start,finish = int(row['start']),int(row['finish'])
            release = int(row.get('available',row.get('release')))
            self.assertGreaterEqual(start,release)
            minutes = set(range(start,finish))
            self.assertFalse(minutes&busy.setdefault(k,set()))
            busy[k].update(minutes)


class Rebuild(unittest.TestCase):
    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=run.HERE) as folder:
            dest = Path(folder)/'new'
            run.run(dest)
            self.assertEqual(len(list(dest.iterdir())),7)
            for path in dest.iterdir():
                self.assertEqual(path.read_bytes(),(run.HERE/'results'/path.name).read_bytes())
            with self.assertRaises(FileExistsError):
                run.run(dest)
