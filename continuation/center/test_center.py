import csv
from pathlib import Path
import tempfile
import unittest
import run


def rows(path):
    with path.open() as file:
        return list(csv.DictReader(file))


class Center(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as folder:
            run.run(Path(folder))
            for name in ('cash','decisions','tasks'):
                self.assertEqual((Path(folder)/(name+'.csv')).read_bytes(),
                                 (run.ROOT/'results'/(name+'.csv')).read_bytes())

    def test_ledger(self):
        base = run.ROOT/'results'
        episodes = {}
        for row in rows(run.WARD/'episodes.csv'):
            key = '-'.join(row[k] for k in ('early','roster','metres','reserve'))
            episodes.setdefault(key,{})[row['visit']] = int(row['ready'])
        trace = {}
        for row in rows(base/'tasks.csv'):
            trace.setdefault(row['setting'],[]).append(row)
        report = rows(base/'decisions.csv')
        self.assertEqual(len(report),256)
        self.assertEqual(len(set((r['setting'],r['lag_days']) for r in report)),256)
        for r in report:
            key = r['setting']
            ward, active, extend, outage = key.rsplit('-',3)
            source = episodes[ward]
            occupied = set()
            done = {'post':set(),'teach':set(),'audit':set()}
            for record in trace[key]:
                v, job = record['visit'],record['job']
                start, end = int(record['start']),int(record['end'])
                self.assertEqual(end-start,dict(post=15,teach=60,audit=30)[job])
                for minute in range(start,end):
                    day,t = divmod(minute,1440)
                    self.assertTrue(0<=day<=1 and 480<=t<960+60*int(extend))
                    self.assertFalse(720<=t<750 or (day==1 and 540<=t<540+int(outage)))
                    self.assertNotIn(minute,occupied)
                    occupied.add(minute)
                self.assertNotIn(v,done[job])
                self.assertLessEqual(source[v],start)
                if job!='post':
                    self.assertIn(v,done['post'])
                done[job].add(v)
            n,t,a = [len(done[k]) for k in done]
            self.assertEqual(len(occupied),int(r['busy_min']))
            cost = 16*32+2*int(extend)*48+50+90*int(active)+40*t+8*a
            amount = 2*(2*8*30+2*20)+len(source)*5
            self.assertEqual(cost,int(r['office_usd']))
            self.assertEqual(amount,int(r['turnover_usd']))
            self.assertEqual(int(r['settled_usd']),1800+n*100-cost-amount)
            self.assertEqual(int(r['pending'])+n,len(source))
            self.assertEqual(int(r['unpaid_usd']),100*n if int(r['lag_days']) else 0)

    def test_reject(self):
        with self.assertRaises(ValueError):
            run.office({},1,-2,0)
        with self.assertRaises(ValueError):
            run.cash({},[1,1],-1)
        key = (9,'standard',300,0)
        parts = [run.load(f+'.csv')[key] for f in ('episodes','census','accounts')]
        parts[2][0][1]='961'
        with self.assertRaises(ValueError):
            run.ward(key,*parts)
        parts[0][0] = parts[0][1]
        with self.assertRaisesRegex(ValueError,'duplicate'):
            run.ward(key,*parts[:-1],run.load('accounts.csv')[key])
