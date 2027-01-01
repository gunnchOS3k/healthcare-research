"""Run in the workflow_timing folder with python3 -B -m unittest -v."""
import itertools
import tempfile
import unittest
from pathlib import Path

import capacity
import timing as t


def backward(rev, tasks):
    # Independent latest-start recurrence for each suffix and a separate labor check.
    if sum(x.work for x in rev+tasks)>3600:
        return False
    r, a = len(rev), len(tasks)
    latest = {(r,a):3960}
    for i in reversed(range(r+1)):
        for j in reversed(range(a+1)):
            if (i,j)==(r,a):
                continue
            times = [-1]
            if i<r:
                x = rev[i]
                when = min(x.due, latest[i+1,j])-x.work
                if when>=x.ready:
                    times.append(when)
            if j<a:
                x = tasks[j]
                when = min(x.due, latest[i,j+1])-x.work
                if when>=x.ready:
                    times.append(when)
            latest[i,j] = max(times)
    return latest[0,0]>=0


def tiny_oracle(first, second, end, budget):
    if sum(x.work for x in first+second)>budget:
        return False
    slots = range(len(first)+len(second))
    for selected in itertools.combinations(slots,len(first)):
        r,a,now = iter(first),iter(second),0
        for i in slots:
            job = next(r if i in selected else a)
            now = max(now,job.ready)+job.work
            if now>job.due or now>end:
                break
        else:
            return True
    return False


class Timing(unittest.TestCase):
    def test_controls(self):
        t.verify_inputs()
        self.assertEqual(len(t.controls()),27)
        self.assertEqual((t.HERE/'results/controls.csv').read_bytes(), t.PRIOR.read_bytes())

    def test_holds(self):
        for w in t.WIDTHS:
            for p in range(60):
                batches = t.reviews(w,p)
                self.assertEqual(len(batches)*w,60)
                self.assertEqual(sum(x.work for x in batches),600+900//w)
                held = {m//60 for b in batches for m in b.held}
                expected = {m for m in range(1,61) if (m-1-p)%60 in (*range(6),*range(30,36))}
                self.assertEqual(held,expected)

    def test_trace(self):
        r = t.reviews(2,0)
        a = t.schedule(r,t.assignments(120,120),'fifo',0)
        self.assertEqual([(x.job.kind,x.start,x.finish) for x in a[2:4]],
                         [('task',360,480),('review',480,555)])
        b = t.schedule(r,t.assignments(120,30),'review',5)
        self.assertEqual([(x.start,x.restart,x.finish) for x in b[2:8]],
                         [(360,0,435),(435,0,465),(465,0,495),
                          (495,0,520),(520,5,555),(555,0,585)])

    def test_small_exact_search(self):
        for delay,limit,dur,cap in itertools.product(range(5),range(3,11),(1,3),(6,12)):
            r = [t.Job('review',1,0,2,limit),t.Job('review',2,delay,2,limit+2)]
            a = [t.Job('task',1,1,dur,9),t.Job('task',1,1,dur,9)]
            self.assertEqual(t.possible(r,a,cap,11),tiny_oracle(r,a,11,cap))
        boundary = [t.Job('review',1,3,5,8)]
        self.assertTrue(t.possible(boundary,[],5,8))
        self.assertFalse(t.possible(boundary,[],4,8))
        self.assertFalse(t.possible(boundary,[],5,7))

    def test_all_oracles(self):
        data = t.read(t.HERE/'results/phases.csv')
        oracle = {(int(x['width_min']),int(x['task_s']),int(x['checkpoint_s']),int(x['phase'])):
                  int(x['oracle']) for x in data}
        self.assertEqual(len(oracle),1080)
        for (w,d,q,p),expected in oracle.items():
            self.assertEqual(backward(t.reviews(w,p),t.assignments(d,q)),expected)
            self.assertEqual(t.possible(t.reviews(w,p),t.assignments(d,q)),expected)

    def test_work_and_deadlines(self):
        rows = t.read(t.HERE/'results/phases.csv')
        self.assertEqual(len(rows),2880)
        for row in rows:
            w,d,q,p,cost = [int(row[k]) for k in ('width_min','task_s','checkpoint_s',
                                                 'phase','resume_s')]
            r,a = t.reviews(w,p),t.assignments(d,q)
            seq = t.schedule(r,a,row['policy'],cost)
            self.assertEqual([e.job for e in seq if e.job.kind=='review'],r)
            self.assertEqual([e.job for e in seq if e.job.kind=='task'],a)
            self.assertTrue(all(x.finish<=y.start for x,y in zip(seq,seq[1:])))
            self.assertTrue(all(e.start>=e.job.ready for e in seq))
            fragments = {}
            interruptions = 0
            for i,e in enumerate(seq):
                key = e.job.key
                if e.job.kind=='task':
                    interrupted = key in fragments and seq[i-1].job.kind=='review'
                    self.assertEqual(e.restart,cost*interrupted)
                    interruptions += interrupted
                    fragments[key] = e.finish
            self.assertEqual(interruptions,int(row['restarts']))
            self.assertEqual(sum(x.finish-x.start for x in seq),int(row['active_s']))
            lags = [e.finish-m for e in seq for m in e.job.held]
            late_h = sum(x>180 for x in lags)
            late_t = sum(f>360*(i+1) for i,f in fragments.items())
            self.assertEqual((late_h,late_t),(int(row['late_holds']),int(row['late_tasks'])))
            ok = (not late_h and not late_t and seq[-1].finish<=3960 and
                  sum(e.job.work+e.restart for e in seq)<=3600)
            self.assertEqual(int(row['passed']),ok)

    def test_window_evidence(self):
        rows = t.read(t.HERE/'demand_windows.csv')
        self.assertEqual(len(rows),360)
        for row in rows:
            w,d,p,a,b = [int(row[k]) for k in ('width_min','task_s','phase','start_s','end_s')]
            jobs = t.reviews(w,p) + t.assignments(d,d)
            req = [j for j in jobs if a<=j.ready and j.due<=b]
            self.assertEqual(sum(j.work for j in req),int(row['required_s']))
            self.assertEqual(sum(j.work for j in req)-(b-a),int(row['excess_s']))
            if d==240:
                self.assertGreater(int(row['excess_s']),0)

    def test_failures(self):
        with self.assertRaises(ValueError):
            t.reviews(1,60)
        with self.assertRaises(ValueError):
            t.assignments(120,50)
        with self.assertRaises(ValueError):
            t.evaluate(t.schedule(t.reviews(1,0),[], 'review',0))
        with self.assertRaises(ValueError):
            t.schedule([],[],'unknown',0)

    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=t.HERE) as tmp:
            folder = Path(tmp)/'new'
            t.run(folder)
            capacity.run(Path(tmp)/'demand_windows.csv')
            self.assertEqual(sorted(x.name for x in folder.iterdir()),
                             ['controls.csv','examples.csv','oracle.csv','phases.csv','summary.csv'])
            for path in Path(tmp).rglob('*.csv'):
                expected = t.HERE/'results'/path.name if path.parent==folder else t.HERE/path.name
                self.assertEqual(path.read_bytes(),expected.read_bytes())
