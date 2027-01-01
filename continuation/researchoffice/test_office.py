import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import run


class TestOffice(unittest.TestCase):
    def test_files(self):
        files = run.read('RA-04/inputs/documents.csv')
        status = list(run.docs(files,10,0))
        self.assertEqual(status[0],['P01',2,0,1,1,2,1])
        self.assertEqual(sum(x[5]==0 for x in status),7)
        with self.assertRaises(ValueError):
            list(run.docs(files+files[:1],5,0))

    def test_schedule(self):
        jobs = run.read('RA-01/inputs/startups.csv')
        for n in (1,2):
            for key in ('target','ready'):
                for option in ('base','docs','funds'):
                    for outage in (0,1):
                        tracks = run.setup(jobs,n,key,option,outage)
                        busy = set()
                        self.assertEqual(len(tracks),12)
                        for row in tracks:
                            if row[1]=='hold':
                                self.assertEqual(row[0],'P06')
                                continue
                            actual = {(row[4],d) for d in range(row[5],row[6]+1) if not (outage and d==9)}
                            self.assertEqual(len(actual),row[12])
                            self.assertFalse(busy&actual)
                            busy.update(actual)
                        self.assertEqual(len(busy),28)
        with self.assertRaises(ValueError):
            run.setup(jobs,0,'ready','base',0)

    def test_week(self):
        data = run.read('RA-03/inputs/quarter.csv')
        weeks = list(run.quarter(data,8,0,0))
        self.assertEqual(weeks[3][5],4)
        tasks = 0
        for row, raw in zip(weeks,data):
            tasks += raw[-1]-row[7]//4
            self.assertEqual(tasks,row[10])
            self.assertEqual(row[1],row[2]+row[4]+row[7]+row[8]+4*row[9])
        with self.assertRaises(ValueError):
            list(run.quarter(data[:-1],16,12,1))

    def test_repeat(self):
        with TemporaryDirectory() as path:
            run.run(Path(path))
            rows = list(Path(path).glob('*.csv'))
            self.assertEqual(len(rows),6)
            for p in rows:
                self.assertEqual(p.read_bytes(),(run.ROOT/'results'/p.name).read_bytes())
