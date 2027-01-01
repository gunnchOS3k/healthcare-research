import run as m
from tempfile import TemporaryDirectory
from unittest import TestCase
from pathlib import Path


class Checks(TestCase):
    def test_fixture(self):
        days=m.read(m.ROOT/'HA-02/inputs/days.csv')
        run=m.queue(days[0],0,0)
        self.assertEqual([h for j,a,h,d,w in run if j],[1,2,2,3,7,8,9,10])
        self.assertEqual(sum(w for j,a,h,d,w in run),14)
        with self.assertRaises(ValueError):
            m.queue(days[0],2,5)

    def test_independent_replay(self):
        # Independent ordering using sorted service slots and a task list.
        for day in m.read(m.ROOT/'HA-02/inputs/days.csv'):
            for start in (None,0,1,2,3,4):
                for surge in (0,2):
                    jobs=[(j,h) for j,k in enumerate(('priority','routine'))
                          for h,c in enumerate(day[k].split()) for _ in range(int(c))]
                    jobs.extend([(0,4)]*surge)
                    actual=m.queue(day,surge,start)
                    self.assertEqual(len(jobs),len(actual))
                    slots=sorted(list(range(8+len(jobs)))+([] if start is None else list(range(start,start+4))))
                    expected=[]
                    for h in slots:
                        possible=[z for z in jobs if z[1]<=h]
                        if possible:
                            j,a=min(possible)
                            jobs.remove((j,a))
                            expected.append((j,a,h,h-a))
                    self.assertEqual([(j,a,h,w) for j,a,h,d,w in actual],expected)

    def test_standardize(self):
        src=m.read(m.ROOT/'HA-05/inputs/units.csv')
        self.assertEqual(m.score(src[:1],50,'Known'),65)
        self.assertEqual(m.score(src[1:2],None,'Known'),60)
        with self.assertRaises(ValueError):
            m.score([dict(src[0],complex='0',complex_timely='0')],50,'Known')
        s=m.read(m.ROOT/'results/HA-05.csv')
        for r in s:
            self.assertTrue(float(r['min_gap_pp'])<=float(r['A_minus_B_pp'])<=float(r['max_gap_pp']))
        self.assertAlmostEqual(float(s[2]['A_pct']),50*(312/332+20/45),5)

    def test_clean(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)
            m.run(p)
            for r in (m.ROOT/'results').glob('*.csv'):
                self.assertEqual(r.read_bytes(),(p/r.name).read_bytes())
