"""Separate time-step and calendar-search checks on the stored scenarios."""
import bisect
import csv
import math
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

import appointment as ap
import laboratory as lab
import run


def records(name):
    with (run.HERE/'results'/name).open() as f:
        return list(csv.DictReader(f))


def minute_sim(day,spacing,extra,start):
    # Separate dispatch by scanning integer minutes with an ordered waiting line.
    a = {i:60*((i-1)//10)+x[0] for i,x in day.items()}
    logs = {i:[a[i],a[i]+spacing*((i-1)%10)] for i in day}
    ready = {i:x[1] for i,x in logs.items()}
    for k,(label,n) in enumerate([('reception',1),('processing',2),('review',1)],1):
        jobs = sorted(ready,key=lambda i:(ready[i],i))
        clocks = [0]*(n+int(label==extra))
        for minute in range(2000):
            while jobs and ready[jobs[0]]<=minute:
                idx = jobs[0]
                dur = day[idx][k]
                possible = [j for j,t in enumerate(clocks) if t<=minute
                            and (j<n or (start<=minute and minute+dur<=start+120))]
                if not possible:
                    break
                j = possible[0]
                clocks[j] = minute+dur
                logs[idx].extend((minute,minute+dur,j))
                jobs.pop(0)
            if not jobs:
                break
        if jobs:
            raise ArithmeticError('Incomplete lab day')
        ready = {i:r[-2] for i,r in logs.items()}
    return logs


class Laboratory(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(len(lab.original(run.inputs('OR-02',80),run.read,run.check)),8)

    def test_partial_service_and_fifo(self):
        # First job blocks a shorter job even though the latter fits the expiring contract.
        r = lab.stage({1:0,2:1,3:1},{1:10,2:6,3:1},1,(0,6))
        self.assertEqual(r[1],(0,10,0))
        self.assertEqual(r[2],(10,16,0))
        self.assertEqual(r[3],(16,17,0))
        x = lab.stage({1:0,2:1},{1:10,2:5},1,(0,6))
        self.assertEqual(x[2],(1,6,1))
        with self.assertRaises(ValueError):
            lab.stage({1:0},{1:0},1)

    def test_all_first_days(self):
        day = run.inputs('OR-02',80)[1]
        archive = records('lab_example.csv')
        self.assertEqual(len(archive),3200)
        stored = defaultdict(dict)
        for x in archive:
            k = int(x['spacing_min']),x['extra_stage'],int(x['start_min'])
            stored[k][int(x['id'])] = list(map(int,list(x.values())[4:]))
        self.assertEqual(len(stored),40)
        for key,logs in stored.items():
            self.assertEqual(logs,minute_sim(day,*key))
            self.assertEqual(logs,lab.clock(day,*key)[0])

    def test_paired_limits(self):
        grouped = defaultdict(dict)
        for x in records('lab_days.csv'):
            key = tuple(x[k] for k in run.LKEY.split())
            grouped[key][int(x['day'])] = x
            self.assertAlmostEqual(float(x['request_mean_min'])-float(x['release_mean_min']),
                                   int(x['spacing_min'])*4.5)
            self.assertLessEqual(int(x['extra_busy_min']),120)
        summaries = records('OR-02.csv')
        self.assertEqual(len(summaries),40)
        for x in summaries:
            key = tuple(x[k] for k in run.LKEY.split())
            series = grouped[key]
            self.assertEqual(len(series),60)
            reference = grouped['0','none','-1']
            diffs = [int(v['request_p95_min'])-int(reference[i]['request_p95_min'])
                     for i,v in series.items()]
            avg = sum(diffs)/60
            se = math.sqrt(sum((v-avg)**2 for v in diffs)/(59*60))
            for col,v in [('diff_min',avg),('se_min',se),('lo_min',avg-lab.Z*se),
                          ('hi_min',avg+lab.Z*se)]:
                self.assertAlmostEqual(float(x[col]),v,places=7)
            for col in ('longer_count','tail_overlap'):
                self.assertEqual(int(x[col]),sum(int(y[col]) for y in series.values()))


class Appointment(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(len(ap.original(run.inputs('OR-03',40),run.read,run.check)),45)

    def test_day_zero(self):
        self.assertEqual(ap.block(1005,'weekday'),(1005,1020))
        self.assertEqual(ap.block(1006,'weekday'),(1980,1995))
        self.assertEqual(ap.block(-1440+540,'weekday'),(540,555))
        self.assertEqual(ap.block(-1440+540,'sun_thu'),(-900,-885))
        self.assertEqual(ap.appointment(6,1),10620)
        with self.assertRaises(ValueError):
            ap.appointment(0,1)

    def test_all_calendars(self):
        # Independent sorted list of legal minute starts including pre-week-one service.
        possible = {k:[d*1440+m for d in range(-7,100) if d%7 in weekdays
                       for m in range(540,1006)] for k,weekdays in
                    [('weekday',[0,1,2,3,4]),('sun_thu',[6,0,1,2,3])]}
        slots = []
        days = run.inputs('OR-03',40)
        dates = [i for i in range(84) if i%7<5]
        for n,date in enumerate(dates,1):
            for i,(risk,channel,window) in days[n].items():
                slots.append((date*1440+528+12*i,n,risk,channel,window))
        selections = defaultdict(list)
        saved = records('OR-03.csv')
        self.assertEqual(len(saved),432)
        for x in saved:
            risk,notice,lag,lead = [int(x[c]) for c in ('risk_pct','notice_h','reply_h','lead_h')]
            cal = x['calendar']
            empty = [0]*60
            used = [0]*60
            available = -12000
            replies = late = missed = overflow = 0
            for t,n,draw,channel,window in slots:
                if draw>risk:
                    continue
                empty[n-1] += 1
                if not channel or not lead or window<lead:
                    continue
                replies += 1
                release = t-60*lead+60*lag
                if cal=='instant':
                    done = release
                else:
                    times = possible[cal]
                    done = times[bisect.bisect_left(times,max(available,release))]+15
                    available = done
                if t-release<60*notice:
                    late += 1
                elif t-done<60*notice:
                    missed += 1
                elif used[n-1]>=3:
                    overflow += 1
                else:
                    empty[n-1] -= 1
                    used[n-1] += 1
            key = risk,notice,lag,cal
            selections[key].append((sum(empty),lead,int(x['selected'])))
            expected = (replies,late,missed,overflow,sum(used),sum(empty),sum(empty[::5]),sum(empty[4::5]))
            self.assertEqual(expected,tuple(int(x[k]) for k in ('replies','reply_late','review_late',
                               'above_cap','filled','empty','monday_empty','friday_empty')))
            self.assertEqual(int(x['empty']),sum(int(x[k]) for k in
                             ('unreachable','no_reply','reply_late','review_late','above_cap')))
        self.assertEqual(len(selections),54)
        for group in selections.values():
            self.assertEqual([item for item in group if item[-1]],[min(group)])

    def test_trace(self):
        considered = records('booking_example.csv')
        sample = next(x for x in considered if (x['calendar'],x['lead_h'],x['day'],x['id'])
                      ==('weekday','72','2','2'))
        self.assertEqual((sample['reply'],sample['cutoff'],sample['end'],sample['status']),
                         ('-2328','-888','555','review_late'))


class Replay(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory(dir=run.HERE) as tmp:
            out = Path(tmp)/'new'
            run.run(out)
            self.assertEqual(len(list(out.iterdir())),8)
            for path in out.iterdir():
                self.assertEqual(path.read_bytes(),(run.HERE/'results'/path.name).read_bytes())
            with self.assertRaises(FileExistsError):
                run.run(out)
