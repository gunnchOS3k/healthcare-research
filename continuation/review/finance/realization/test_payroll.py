"""Independent finite checks. From this folder run python3 -B -m unittest -v."""
import csv
import itertools
import tempfile
import unittest
from pathlib import Path

import payroll as p


def table(name):
    with (p.HERE/'results'/name).open() as f:
        return list(csv.DictReader(f))


def reference_hours(rate, pattern, block, rule):
    # Independent minute representation. Each pair repeats twice for a role swap.
    counts = {30: ([13,13,14,13,14], [8,8,8,8,9]),
              50: ([22,22,23,22,23], [13,14,13,14,14]),
              80: ([36]*5, [21,22,21,22,22])}
    total = 0
    for high, low in zip(*counts[rate]):
        available = high + low if rule != 'exact' else (high if pattern == 'aligned' else low)
        # List all permitted cancellations from zero to four hours.
        best = max(m for m in range(0,241,block) if m <= available*6)
        total += 50*best
    return total/60


def cash(offer, avoided):
    # Roll flows forward to year 5 and discount the terminal balance once.
    capital, fee = (5000,30000) if offer == 'subscribe' else (88000,8000)
    balance = -capital
    for y in range(1,6):
        balance *= 1.05
        balance += 50*avoided[y-1] - fee - (4000 if y == 1 else 0)
    return balance / (1.05**5)


class Payroll(unittest.TestCase):
    def test_distributions(self):
        self.assertEqual(len(table('calendar.csv')), 120)
        for pct in (30,50,80):
            aligned, crossed = [p.cycle(pct, pat) for pat in ('aligned', 'crossed')]
            for calendar in (aligned, crossed):
                self.assertEqual(len(set((r.shift, r.role) for r in calendar)), 20)
                self.assertEqual(sum(c.paid for c in calendar), 400)
                for role in 'AB':
                    cells = [c for c in calendar if c.role == role]
                    self.assertEqual(sum(c.released for c in cells), 360*pct//100)
                    self.assertEqual(sum(c.paid for c in cells), 200)
                    self.assertTrue(all(0 <= c.released <= 36 for c in cells))
            for shift in range(1,11):
                a,b = [[c for c in cal if c.shift == shift] for cal in (aligned, crossed)]
                self.assertEqual([c.released for c in a], [c.released for c in reversed(b)])
                self.assertEqual([c.paid for c in a], [c.paid for c in b])

    def test_micro_enumeration(self):
        # Exhaustively enumerate possible whole-block cancellations in two cells.
        for a,b,r,s in itertools.product(range(5), repeat=4):
            cells = [p.Cell(1,'A',a,r), p.Cell(1,'B',b,s)]
            for q in (1,2,3):
                candidates = [(x,y) for x,y in itertools.product(range(0,5,q),repeat=2)
                              if x <= r and y <= s and x <= a and y <= b]
                self.assertEqual(p.max_cancel(cells,'exact',q), max(x+y for x,y in candidates))

    def test_distinct_relaxations(self):
        first = p.Cell(1,'A',0,20)
        # Role B can cover A in the same shift only with role pooling.
        # Role A can cover A across adjacent shifts only with time pooling.
        for other, expected in [(p.Cell(1,'B',12,0), (0,12,0)),
                                (p.Cell(2,'A',12,0), (0,0,12)),
                                (p.Cell(3,'A',12,0), (0,0,0))]:
            self.assertEqual(tuple(p.max_cancel([first,other],rule,1) for rule in
                             ['exact','same_shift','same_role_pair']), expected)

    def test_annual(self):
        data = table('annual.csv')
        self.assertEqual(len(data), 48)
        for x in data:
            rate, q = int(x['adoption_pct']), int(x['block_minutes'])
            h = reference_hours(rate, x['pattern'], q, x['rule'])
            self.assertEqual(h, float(x['cancelled_h']))
            self.assertEqual(50*h, float(x['avoided_usd']))
            self.assertEqual(18*rate, float(x['freed_h']))
            self.assertEqual(min(1000, 18*rate), float(x['pooled_cap_h']))
            self.assertEqual(float(x['pooled_cap_h'])-float(x['matching_loss_h'])-
                             float(x['block_loss_h']), h)
            self.assertAlmostEqual(h/(18*rate), float(x['annual_share']), places=9)
        for cal in [p.cycle(i,j) for i in (30,50,80) for j in p.PATTERNS]:
            h = [p.max_cancel(cal,'exact',q) for q in (1,5,10,20)]
            self.assertEqual(h, sorted(h, reverse=True))
            for rule in ['same_shift', 'same_role_pair']:
                self.assertGreaterEqual(p.max_cancel(cal,rule,1), h[0])

    def test_npv_and_permissions(self):
        archive = table('values.csv')
        self.assertEqual(len(archive), 24)
        by_case = {}
        for x in archive:
            a = x['offer']
            release = [50 if a == 'subscribe' else 30]+[80]*4
            hours = [reference_hours(i,x['pattern'],int(x['block_minutes']),x['rule'])
                     for i in release]
            npv = cash(a, hours)
            by_case[x['rule'],x['block_minutes'],a,x['pattern']] = npv
            self.assertAlmostEqual(npv, float(x['npv_usd']), delta=.005)
            zero = cash(a,[0]*5)
            if_full = cash(a,[18*i for i in release])
            self.assertAlmostEqual((npv-zero)/(if_full-zero), float(x['effective_share']), places=9)
            self.assertAlmostEqual(-zero/(if_full-zero), float(x['break_even_share']), places=9)
        self.assertEqual(len(by_case), 24)
        choices = table('choices.csv')
        self.assertEqual(len(choices), 96)
        for x in choices:
            cap, op = int(x['capital']), int(x['annual'])
            eligible = {'manual': 0.}
            for a, permitted in [('subscribe', cap>=5000 and op>=34000),
                                  ('purchase', cap>=88000 and op>=12000)]:
                v = by_case[x['rule'],x['block_minutes'],a,x[a+'_pattern']]
                self.assertAlmostEqual(v, float(x[a+'_usd']), delta=.005)
                self.assertEqual(int(x[a+'_permitted']), permitted)
                if permitted:
                    eligible[a] = v
            self.assertEqual(max(eligible, key=eligible.get), x['choice'])
            self.assertAlmostEqual(max(eligible.values()), float(x['choice_usd']), delta=.005)

    def test_controls_and_ties(self):
        t = p.frozen_terms()
        self.assertEqual(len(p.controls(t)), 16)
        for x in table('controls.csv'):
            rate = int(x['conversion_pct'])/100
            for a, y1 in [('subscribe',900), ('purchase',540)]:
                expected = cash(a,[y1*rate]+[min(1000,1440*rate)]*4)
                self.assertAlmostEqual(expected, float(x[a+'_usd']), delta=.005)
        for cap, annual, exp in ((88000,34000,'subscribe'), (87999,33999,'manual'),
                                  (88000,33999,'purchase')):
            self.assertEqual(p.choose(t,dict(subscribe=10,purchase=10),cap,annual)[2], exp)
        self.assertEqual(p.choose(t,dict(subscribe=0,purchase=0),90000,35000)[2], 'manual')

    def test_reject_bad_inputs(self):
        for args in [(10,'aligned'), (30,'unknown')]:
            with self.assertRaises(ValueError):
                p.cycle(*args)
        for cell,q in [(p.Cell(1,'A',-1,2),1), (p.Cell(1,'A',2,2),0)]:
            with self.assertRaises(ValueError):
                p.max_cancel([cell],'exact',q)
        for h in [(-1,0), (541,900), (500,1001)]:
            with self.assertRaises(ValueError):
                p.value(p.frozen_terms(),'purchase',h)

    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=p.HERE) as tmp:
            out = Path(tmp)/'fresh'
            p.experiment(out)
            self.assertEqual(sorted(x.name for x in out.iterdir()),
                ['annual.csv','calendar.csv','choices.csv','controls.csv','values.csv'])
            for file in out.iterdir():
                self.assertEqual(file.read_bytes(), (p.HERE/'results'/file.name).read_bytes())
            with self.assertRaises(FileExistsError):
                p.experiment(out)

    def test_post_run_first_year_boundary(self):
        # Reduce only the aligned purchase plan by k one-hour cancellations.
        t = p.frozen_terms()
        s = p.value(t, 'subscribe', (500,750)).npv_usd
        for lost in range(251):
            gap = p.value(t,'purchase',(250-lost,750)).npv_usd-s
            self.assertEqual(gap > 0, lost <= 7)
            separate = cash('purchase',[250-lost]+[750]*4)-cash('subscribe',[500]+[750]*4)
            self.assertAlmostEqual(separate,float(gap),places=7)
