"""Independent arithmetic, witness and reconstruction tests."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import tempfile
import unittest

import run

OUT = run.HERE / 'results'
R = F(21, 20)


def enumerate_paid(q, rs, rp):
    # A billed block disappears whenever the released units plus unused
    # headroom cover it. Use threshold counting, without re-rounding.
    return {(min(40, ((rs+g)//q)*q), min(40, ((rp+g)//q)*q)) for g in range(q)}


def year_options(q, s, p, a, b):
    src = run.read(run.PREV / 'calendar.csv')
    def cells(adopt, mode):
        return {r['shift']: int(r['released_units']) for r in src if int(r['paid_units']) > 0
                and r['pattern'] == mode and int(r['adoption_pct']) == adopt}
    sub, buy = cells(a,s), cells(b,p)
    outcomes = {(0,0)}
    for k in sub:
        outcomes = {(x+ds,y+dp) for x,y in outcomes
                    for ds,dp in enumerate_paid(q,sub[k],buy[k])}
    return outcomes


def ledger(early, steady):
    # Per 10 shifts, one six-minute unit in each copy saves $125 annually.
    capitals = [5000, 88000]
    fees = [30000, 8000]
    v = []
    for i in range(2):
        # Compound to year five and then return to time zero.
        cash = -capitals[i]
        for y in range(1,6):
            cash = cash*R + 125*(early[i] if y == 1 else steady[i]) - fees[i] - 4000*(y==1)
        v.append(cash/R**5)
    return v[0], v[1]


def best(x,y):
    return 'manual' if max(x,y) <= 0 else ('purchase' if y>x else 'subscribe')


class Audit(unittest.TestCase):
    def test_block_identity_and_limits(self):
        for q in (1,5,10,20):
            for gap, released in product(range(q),range(37)):
                self.assertEqual(run.reduction(released,q,gap),
                                 min(40, sum(q for threshold in range(q,41,q) if gap+released>=threshold)))
        for args in [(1,5,5),(1,6,0),(37,5,0),(-1,10,0),(6,1,-1)]:
            self.assertRaises(ValueError,run.reduction,*args)
        self.assertEqual(run.policy(0,0),'manual')
        self.assertEqual(run.policy(1,1),'subscribe')

    def test_all_joint_outcomes_on_repeating_cycles(self):
        # An optimal cell assignment can repeat across each copy and year of
        # a given type, because discounted weights multiplying each are positive.
        # Enumerate all joint totals of one cycle rather than picking local extrema.
        grid = run.read(OUT/'blocks.csv')
        self.assertEqual(len(grid),16)
        for row in grid:
            q = int(row['block_minutes'])//6
            s,p = row['subscribe_pattern'],row['purchase_pattern']
            pairs = [ledger(f,t) for f,t in product(year_options(q,s,p,50,30),year_options(q,s,p,80,80))]
            sv,pv = zip(*pairs)
            delta = [y-x for x,y in pairs]
            for name,value in [('subscribe_low',min(sv)),('subscribe_high',max(sv)),
                               ('purchase_low',min(pv)),('purchase_high',max(pv)),
                               ('paired_low',min(delta)),('paired_high',max(delta)),
                               ('unpaired_low',min(pv)-max(sv)),('unpaired_high',max(pv)-min(sv))]:
                self.assertLess(abs(F(row[name])-value),F(1,200))
            winners = {best(x,y) for x,y in pairs}
            self.assertEqual(row['universal_choice'],winners.pop() if len(winners)==1 else 'depends')
            self.assertEqual(row['zero_choice'],best(min(sv),min(pv)))
            self.assertEqual(row['max_gap_choice'],best(max(sv),max(pv)))
        self.assertEqual(sum(r['universal_choice']=='depends' for r in grid),5)

    def test_all_endpoints_attained(self):
        cells = run.read(OUT/'witness.csv')
        self.assertEqual(len(cells),640)
        for row in run.read(OUT/'blocks.csv'):
            for mode,field in [('min','paired_low'),('max','paired_high')]:
                sub = [r for r in cells if r['endpoint']==mode and
                       all(r[k]==row[k] for k in ('block_minutes','subscribe_pattern','purchase_pattern'))]
                self.assertEqual(len(sub),20)
                totals = {1:[0,0],2:[0,0]}
                for r in sub:
                    b,w = int(r['block_minutes']),int(r['worked_minutes'])
                    self.assertTrue(240-b < w <= 240 and w%6==0)
                    self.assertEqual(int(r['paid_minutes']),240)
                    self.assertEqual(int(r['repeats_per_year']),25)
                    self.assertEqual(r['role'],'A' if int(r['shift'])%2 else 'B')
                    for i,k in enumerate(('subscribe','purchase')):
                        after = next(cost for cost in range(0,241,b) if cost>=w-int(r[k+'_released']))
                        self.assertEqual(int(r[k+'_paid_after']),after)
                        totals[int(r['year_start'])][i] += (240-after)//6
                s,p = ledger(totals[1],totals[2])
                self.assertLess(abs(F(row[field])-(p-s)),F(1,200))
                self.assertEqual(row[mode+'_witness_choice'],best(s,p))

    def test_hf02_all_timing(self):
        rows = run.read(OUT/'timing.csv')
        self.assertEqual(len(rows),336)
        self.assertEqual(len({tuple(list(r.values())[:6]) for r in rows}),336)
        for row in rows:
            a,m,d,c,h,y = [F(row[k]) for k in list(row)[:6]]
            work = 150*a*(1-d)
            avoided = [min(h,work*(12-m*(i==y))*c) for i in range(1,4)]
            self.assertEqual(F(row['released_h']),work*(36-m))
            self.assertEqual(F(row['avoided_h']),sum(avoided))
            cash = -18000
            signs = []
            for i,k in enumerate(('balance_y1','balance_y2','npv_usd')):
                cash = cash*R + 50*avoided[i] - (18000 if i==0 else 14000)
                self.assertLess(abs(F(row[k])-cash/R**(i+1)),F(1,200))
                signs.append(cash>=0)
            first = str(signs.index(True)+1) if any(signs) else 'none'
            last_loss = max([0]+[i+1 for i,positive in enumerate(signs) if not positive])
            sustained = str(last_loss+1) if last_loss<3 else 'none'
            self.assertEqual((row['first'],row['sustained']),(first,sustained))
            self.assertEqual(row['decision'],'invest' if cash>0 else 'retain')
        self.assertEqual(sum(r['loss_year'] in ('0','1') for r in rows),144)
        transient = [r for r in rows if r['transient']=='1']
        self.assertEqual(len(transient),5)
        self.assertEqual({(r['loss_year'],r['months'],r['first'],r['sustained']) for r in transient},
                         {('2','12','1','3')})
        self.assertFalse(any(r['changed']!='0' for r in rows))

    def test_byte_identical(self):
        with tempfile.TemporaryDirectory(dir=run.HERE) as d:
            run.build(Path(d))
            self.assertEqual({f.name:f.read_bytes() for f in OUT.glob('*.csv')},
                             {f.name:f.read_bytes() for f in Path(d).glob('*.csv')})

    def test_search_log(self):
        queries,urls = run.read(run.HERE/'search.csv'),run.read(run.HERE/'urls.csv')
        self.assertEqual(len(queries),56)
        self.assertEqual(len(urls),147)
        self.assertEqual(len(set(r['request'] for r in queries)),len(queries))
        for q in queries:
            records = [u for u in urls if u['request']==q['request']]
            self.assertEqual(len(records),int(q['urls_returned']))
            self.assertEqual([int(u['position']) for u in records],list(range(1,len(records)+1)))


if __name__ == '__main__':
    unittest.main()
