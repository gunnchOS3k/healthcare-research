import csv
import tempfile
from pathlib import Path
import unittest
import run
import generate


class Pilots(unittest.TestCase):
    def test_clinic(self):
        appointments = run.load('HS-02/inputs/appointments.csv')
        self.assertEqual(appointments, [list(map(str,r)) for r in list(generate.fixtures())[1:]])
        totals, months = run.clinic(appointments)
        self.assertEqual(months[0][2:], [88,78,18,0,18,10,60,-1020])
        self.assertEqual(len(totals),16)
        for record in totals:
            setting, count, seen, moved, refill, lost, missed, growth, margin, floor, fits, failures = record
            policy, standby, price, fixed = setting.split('-')
            self.assertEqual(margin, seen*(int(price)-30)-40*lost-12*int(fixed))
            self.assertLessEqual(count,1560)
            self.assertEqual(count,seen+missed)
            self.assertEqual(growth,seen-moved+refill)
            if policy=='protect':
                self.assertEqual(lost,0)
            self.assertEqual(fits,int(30*52*(int(price)-30)>=12*int(fixed)))
        with self.assertRaises(ValueError):
            run.clinic(appointments*2)

    def test_staff(self):
        self.assertEqual(run.ledger({'A':(1,'other',3200)},6,40,40,7), [3200,1800,240,0,8000])
        data = run.load('HW-03/inputs/openings.csv')
        posts = run.positions(data)
        totals,trace,bounds = run.staffing(posts)
        self.assertEqual(len(totals),64)
        self.assertEqual(totals[0][-4:],[2,3,-3800,5600])
        self.assertEqual(totals[0][1],sum(int(r[-1]) for r in data))
        for setting, week, internal, external, hires, *rest in trace:
            self.assertFalse(set(internal)&set(external))
            self.assertFalse(set(internal+external)&set(hires))
            self.assertEqual(rest[-2]+rest[-1],40*len(internal+external))
        with self.assertRaises(ValueError):
            run.positions(data+data[:1])

    def test_fresh(self):
        with tempfile.TemporaryDirectory() as name:
            dest = Path(name)
            run.run(dest)
            self.assertEqual(len(list(dest.glob('*.csv'))),5)
            for file in dest.glob('*.csv'):
                self.assertEqual(file.read_bytes(),(run.ROOT/'results'/file.name).read_bytes())
