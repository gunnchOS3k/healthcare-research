"""Rebuild the dispatch clock minute by minute, without using the source implementation."""
import csv
import itertools
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(newline='') as f:
        return list(csv.DictReader(f))


def table(name):
    return read('results/' + name + '.csv')


def desk_clock(rows, timer, spacing, workers, rule):
    pending, schedule, primary, deadlines = {}, {}, {}, {}
    for task in rows:
        task_id = int(task['task'][1:])
        arrival = spacing*(int(task['case'][1:])-1)
        deadlines[task_id] = arrival + int(task['due'])
        response = int(task['delay'] or 9999)
        if task['reply'] == 'yes' and task['owner'] and '+' not in task['owner']:
            primary[task_id] = arrival + response
            if response <= timer:
                continue
            response = timer
        if task['backup_owner']:
            pending[task_id] = (task['backup_owner'], arrival + min(response,timer), int(task['backup_delay']))
    pool = {d:[0]*workers for d in ('Desk1','Desk2')}
    for t in range(501):
        if not pending:
            break
        for jid in list(pending):
            if primary.get(jid) == t:
                del pending[jid]
        for d, shifts in pool.items():
            for worker, free in sorted(enumerate(shifts),key=lambda p:(p[1],p[0])):
                if free > t:
                    continue
                choices = []
                for jid,(desk,release,duration) in pending.items():
                    if d == desk and release <= t:
                        priority = () if rule == 'fifo' else (t+duration > deadlines[jid],deadlines[jid])
                        choices.append(priority + (release,jid))
                if choices:
                    job = min(choices)[-1]
                    _, _, work = pending.pop(job)
                    schedule[job] = (t,t+work)
                    shifts[worker] = t+work
    if pending:
        raise AssertionError('unfinished dispatch audit')
    return primary, schedule, deadlines


def ids(v):
    return set(v.split('|')) if v else set()


class Evidence(unittest.TestCase):
    def test_original_sources_and_blind_clock(self):
        fixture = read('../../coordination/SP-03/inputs/tasks.csv')
        self.assertEqual([int(x['deadline_gaps']) for x in read('../../labs/SP-03/comparison.csv')],[7,2,4,2,5])
        entries = read('../care_coordination/results/transition_map.csv')
        self.assertEqual(480,len(entries))
        checked = {}
        for r in entries:
            key = (int(r['fallback']), int(r['stagger']), int(r['workers_per_desk']), r['rule'])
            if key not in checked:
                checked[key] = desk_clock(fixture,*key)
            pri, schedule, due = checked[key]
            j = int(r['task'][1:])
            self.assertEqual((r['started'],r['reply']),tuple(map(str,schedule.get(j,('','')))))
            self.assertEqual(r['primary_at'],str(pri.get(j,'')))
            self.assertEqual(int(r['due']),due[j])
        self.assertEqual(len(checked),48)
        rows = table('deadlines')
        self.assertEqual(len(rows),288)
        for r in rows:
            k = (int(r['fallback']), int(r['stagger']), int(r['workers_per_desk']), r['rule'])
            pri,schedule,due = checked[k]
            open_ids, dual = set(),set()
            for job,deadline in due.items():
                a = pri.get(job,999)
                b = schedule.get(job,(999,999))[1]
                if min(a,b)>deadline:
                    open_ids.add('J'+str(job))
                if 0 <= deadline-max(a,b) < int(r['release_minutes']):
                    dual.add('J'+str(job))
            self.assertEqual(open_ids|dual,ids(r['gap_ids']))
            self.assertEqual(dual,ids(r['pending_ids']))
            self.assertEqual(len(open_ids|dual),int(r['all_gaps']))
            self.assertEqual(sum(b-a for a,b in schedule.values()),int(r['desk_minutes']))
            self.assertEqual(len({(int(j[1:])+1)//2 for j in open_ids|dual}),int(r['affected_cases']))

    def test_releases_and_partial_ledger(self):
        example = [r for r in table('deadlines') if r['fallback']=='30' and r['stagger']=='0'
                   and r['rule']=='fifo' and r['workers_per_desk']=='4']
        self.assertEqual([(int(r['release_minutes']),r['pending_ids']) for r in example],
                         [(0,''),(1,'J10'),(5,'J10'),(6,'J5|J10'),(15,'J5|J10'),(30,'J5|J10')])
        errors = table('incomplete')
        self.assertEqual(len(errors),96)
        for r in errors:
            self.assertEqual(int(r['actual_gaps'])+len(ids(r['loss_ids']))-len(ids(r['gain_ids'])),
                             int(r['apparent_gaps']))
        a = next(r for r in errors if r['fallback']=='30' and r['stagger']=='0'
                 and r['rule']=='fifo' and r['workers_per_desk']=='4' and r['hidden']=='primary')
        self.assertEqual((a['actual_gaps'],a['apparent_gaps'],a['loss_ids'],a['gain_ids']),
                         ('4','3','J1','J5|J10'))
        change = table('adjacent')
        self.assertEqual(len(change),216)
        self.assertEqual(sum(int(r['reversal']) for r in change),0)
        self.assertEqual(sum(1 for r in change if r['release_minutes']=='15'
                             and int(r['verified_change']) > 0),3)

    def test_dalal_by_assigning_the_single_unacknowledged_action(self):
        # Enumerate which arm contains the sole action without acknowledgment.
        candidates = set()
        for out in (0,1):
            candidates.add(((91-out, out, out, 59-out), (57+out, 4-out, 1-out, 41+out)))
        rows = table('joint')
        self.assertEqual(4,len(rows))
        def cells(row):
            return tuple(map(int,(row['both'],row['ack_only'],row['action_only'],row['neither'])))
        self.assertEqual({(cells(a),cells(b)) for a,b in zip(rows[::2], rows[1::2])},candidates)
        total = sum((127,122,76,72,69,50,20))
        check = table('type_check')[0]
        self.assertEqual(total, int(check['arm_sum']))
        self.assertEqual(int(check['table_heading'])-total,2)
        self.assertEqual(check['implied_simple_mean'],format(total/149,'.2f'))

    def test_simpson_threshold_integer_arithmetic(self):
        obs = table('attendance')
        self.assertEqual(obs[0]['selected_pct'],'44.08')
        for r,n,a,d in zip(obs[1:],(820,1000),(132,26),(210,73)):
            extra = (592*n)//1343 + 1 - a
            self.assertEqual(int(r['more_to_exceed']),extra)
            self.assertLessEqual((a+extra-1)*1343,592*n)
            self.assertGreater((a+extra)*1343,592*n)
            self.assertEqual(r['lower_pct'],format(a*100/n,'.2f'))
            self.assertEqual(r['upper_pct'],format((a+n-d)*100/n,'.2f'))

    def test_fresh_output(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            out = Path(tmp)/'tables'
            subprocess.run([sys.executable,'-B',str(ROOT/'replay.py'),str(out)],check=True,capture_output=True)
            def image(p):
                return {f.name:f.read_bytes() for f in p.glob('*.csv')}
            self.assertEqual(image(ROOT/'results'), image(out))


if __name__ == '__main__':
    unittest.main()
