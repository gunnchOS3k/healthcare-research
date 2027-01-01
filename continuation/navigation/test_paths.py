import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import run as m


def row(k,key):
    with (m.ROOT/'results'/(k+'.csv')).open() as f:
        return next(r[1:] for r in csv.reader(f) if r[0]==key)


class Cases(TestCase):
    def test_combined(self):
        self.assertEqual(row('PH-05','keyboard+zoom repair 24'),['1','3','2','0','1','4'])
        with self.assertRaises(ValueError):
            m.outcome(4,{5})

    def test_language(self):
        self.assertEqual(row('PE-03','arabic Scheduling One assist'),['2','0','1','5','4','0'])

    def test_recovery(self):
        self.assertEqual(row('PE-05','Descriptive Keyboard Clear interrupt 1 restore 0'),['0','1','3','2','0','0'])

    def test_clean(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            m.run(folder)
            for p in (m.ROOT/'results').glob('*.csv'):
                self.assertEqual(p.read_bytes(),(folder/p.name).read_bytes())
