import unittest
import tempfile
from pathlib import Path
import run
import generate


class Queues(unittest.TestCase):
    def test_clean(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            generate.save(p)
            for key in generate.SIZES:
                raw = Path(key)/'inputs/requests.csv'
                self.assertEqual((p/raw).read_bytes(),(run.ROOT/raw).read_bytes())
            run.run(p/'results')
            files = list((p/'results').glob('*.csv'))
            self.assertEqual(len(files),8)
            for f in files:
                self.assertEqual(f.read_bytes(),(run.ROOT/'results'/f.name).read_bytes())

    def test_stages(self):
        a,b = run.stage({2:1,1:1},{1:2,2:5},1)
        self.assertEqual(a,{1:1,2:3})
        self.assertEqual(b,{1:3,2:8})
        with self.assertRaises(ValueError):
            run.stage({1:1},{1:-1},1)
        self.assertEqual(run.p95(list(range(1,81))),76)
        day = {i:[0,3,9,4] for i in range(1,81)}
        metrics, rows = run.laboratory(day,'spaced','none')
        self.assertEqual(metrics,[16,16,16,0,3,0,9,0,4])
        self.assertEqual(rows[2],[6,6,9,9,18,18,22])

    def test_notice(self):
        cohort = {i:[20,int(i!=1),48] for i in range(1,6)}
        self.assertEqual(run.reminders(cohort,20,48,48),[2,5,1,4,3])
        self.assertEqual(run.reminders(cohort,20,48,24),[5,5,1,4,0])
        self.assertEqual(run.reminders(cohort,20,48,72),[5,5,1,0,0])
        self.assertEqual(run.reminders(cohort,10,48,0),[0,0,0,0,0])

    def test_reentry(self):
        day = {1:[0,1,4,3,10],2:[0,0,5,3,10]}
        data, trace, waits = run.journeys(day,0,1,2)
        self.assertEqual(trace[1],[15,15,19,27,30,30,40])
        self.assertEqual(trace[2],[15,19,24,24,24,24,34])
        self.assertEqual(waits,{1:0,2:4})
        for day in run.read('PE-02'):
            _, log, waits = run.journeys(day,0,1,2)
            busy = set()
            for i, stamps in log.items():
                self.assertEqual(waits[i],stamps[-1]-stamps[0]-day[i][2]-day[i][-1]-day[i][1]*(8+day[i][3]))
                for j in (1,3):
                    block = set(range(stamps[j],stamps[j+1]))
                    self.assertFalse(busy&block)
                    busy.update(block)
