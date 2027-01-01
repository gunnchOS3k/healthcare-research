"""Separate event, annual subset, weighted-rate, archive and workbook checks."""
from itertools import combinations,product
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import unittest
import xml.etree.ElementTree as ET
from common import ROOT,FILES,source,read,data
from run import run
from workbook import DEFAULT
import fleet
import options
import bids


def result(name):
    return read(ROOT/'results'/(name+'.csv'))


def cart_price(age,replace,value,install):
    # Integer cash-flow numerator with common denominator 21**5.
    rows = data('SC-03/costs')
    terms = data('SC-03/terms')[0]
    bid = int(terms['new_usd'])+int(terms['retirement_usd'])
    cost = 0
    for y in range(1,6):
        if y==replace:
            cost += bid*20**(y-1)*21**(6-y)
            age = 0
        end = int(rows[age]['repairs_usd'])+value*(int(rows[age]['downtime_h'])+install*(replace==y))
        age += 1
        if y==5:
            end -= int(rows[age]['resale_usd'])
        cost += end*20**y*21**(5-y)
    return cost


def subset_solver(annual,total,hour,install):
    """Choose sets of carts in year order. Preserve the best path per retired subset."""
    ages = [int(r['age']) for r in data('SC-03/fleet')]
    costs = [[cart_price(a,y,hour,install) for y in range(6)] for a in ages]
    best = {0:(sum(row[0] for row in costs),0)}
    for y in range(1,6):
        nxt = dict(best)
        for mask,(v,code) in best.items():
            left = [i for i in range(8) if not mask & (1<<i)]
            max_n = min(annual//3000,total//3000-8+len(left))
            for count in range(1,max_n+1):
                for bundle in combinations(left,count):
                    new = mask+sum(1<<i for i in bundle)
                    pair = (v+sum(costs[i][y]-costs[i][0] for i in bundle),
                            code+y*sum(10**(7-i) for i in bundle))
                    if new not in nxt or pair<nxt[new]:
                        nxt[new] = pair
        best = nxt
    pv,code = min(best.values())
    return pv/21**5,tuple(map(int,str(code).zfill(8)))


def weighted(months,floor,weight,a,b):
    rows = data('SC-04/bids')
    bundles = [[r for r in rows if int(r['month'])>12-months and r['vendor']==v] for v in 'ABC']
    prices = [int(part[0]['unit_usd']) for part in bundles]
    count = [sum(int(r['ordered']) for r in part) for part in bundles]
    on = [sum(int(r['on_time']) for r in part) for part in bundles]
    rates = [100*(t+x)/n for n,t,x in zip(count,on,(a,b,0))]
    scores = [(min(prices)/p*100+weight*r)/(1+weight) for p,r in zip(prices,rates)]
    eligible = [i for i in range(3) if rates[i]>=floor]
    leader = max(eligible,key=lambda i:scores[i]) if eligible else None
    return ('none' if leader is None else 'ABC'[leader]),rates,scores


class Audit(unittest.TestCase):
    def test_supply_conservation_and_independent_receipts(self):
        source_rows = data('SC-02/orders')
        cases = result('SC-02')
        self.assertEqual(len(cases),192)
        for row in cases:
            delay,shared,plan,b = list(row.values())[:4]
            delay,shared,b = map(int,(delay,shared,b))
            orders = [(d,int(r['shock'])) for d,r in enumerate(source_rows,1) if (d-1)%7==0]
            due = []
            for d,bad in orders:
                quota = b if plan=='standing' or bad else 0
                for j in range(70):
                    t = d+delay*bad
                    if j<quota:
                        t = max(d+int(plan.replace('option','')) if plan!='standing' else d,
                                t if shared else d)
                    due.append(t)
            counts = Counter(due)
            rows,orders = options.ledger(delay,shared,plan,b)
            filled = needed = received = 0
            for (d,arrivals,need,served,lost,stock,pipeline),r in zip(rows,source_rows):
                received += counts[d]
                self.assertEqual(arrivals,counts[d])
                self.assertEqual(need,int(r['need']))
                self.assertEqual(served,min(20+received-filled,need))
                filled += served
                needed += need
                self.assertEqual(20+received,stock+filled)
                self.assertEqual(pipeline+received,70*((d+6)//7))
                self.assertEqual(lost,need-served)
            self.assertEqual(needed-filled,int(row['lost_units']))
            self.assertEqual(int(row['extra_usd']),(12 if plan=='standing' else 4)*(2*b+50*bool(b)))
            if shared:
                self.assertLessEqual(int(row['avoided_units']),0)

    def test_subset_solver_and_caps(self):
        cases = result('SC-03')
        self.assertEqual(len(cases),54)
        for row in cases:
            k = tuple(map(int,list(row.values())[:4]))
            pv,plan = subset_solver(*k)
            self.assertAlmostEqual(pv,float(row['cost_pv_usd']),delta=0.00000051)
            self.assertEqual(plan,tuple(int(row[x]) for x in 'ABCDEFGH'))
            self.assertLessEqual(sum(bool(v) for v in plan)*3000,k[1])
            for y in range(1,6):
                self.assertLessEqual(plan.count(y)*3000,k[0])

    def test_cart_small_brute_force(self):
        for h in (0,60):
            ages = [2,4,6]
            price = [[cart_price(a,y,h,8) for y in range(6)] for a in ages]
            brute = min((sum(p[y] for p,y in zip(price,seq)),seq) for seq in product(range(6),repeat=3)
                        if 0 in seq and all(seq.count(y)<=1 for y in range(1,6)))
            pv,chosen = fleet.optimize(3000,6000,h,8,'AEH')
            self.assertEqual((pv*21**5,chosen),brute)

    def test_bid_math_all_grid_rows(self):
        rows = result('SC-04')
        self.assertEqual(len(rows),108)
        for row in rows:
            m,f,a,b,w = map(int,list(row.values())[:5])
            na,nb = (21,22) if m==12 else (5,5)
            winner,rates,scores = weighted(m,f,w,a*na/100,b*nb/100)
            self.assertEqual(winner,row['winner'])
            for v,rate,score in zip('ABC',rates,scores):
                self.assertAlmostEqual(float(row['rate_'+v]),rate,delta=0.00000051)
                self.assertAlmostEqual(float(row['score_'+v]),score,delta=0.00000051)

    def test_every_integer_completion(self):
        rows = result('support')
        for m,f,w in product((3,12),(85,95,100),(1,2)):
            na,nb = (21,22) if m==12 else (5,5)
            expected = Counter()
            examples = {}
            for a,b in product(range(na+1),range(nb+1)):
                winner,*_ = weighted(m,f,w,a,b)
                expected[winner]+=1
                examples.setdefault(winner,[str(a),str(b)])
            for r in rows:
                if list(map(int,list(r.values())[:3]))==[m,f,w]:
                    v = r['outcome']
                    self.assertEqual(expected[v],int(r['leading_combinations']))
                    self.assertEqual(examples.get(v,['','']),[r['first_a'],r['first_b']])

    def test_ties_and_inclusion(self):
        history = {k:(90,100,85,0) for k in 'CBA'}
        self.assertEqual(bids.rank(history,85,1)[:2],('A',3))
        self.assertEqual(bids.rank(history,86,1)[:2],('none',0))

    def test_exported_workbook(self):
        with ZipFile(DEFAULT) as z:
            self.assertIsNone(z.testzip())
            self.assertFalse(any('externalLinks' in p for p in z.namelist()))
            sheets = [ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%i)) for i in (1,2)]
            for root in sheets:
                self.assertFalse(root.findall('.//{*}c[@t="e"]'))
                self.assertFalse(any(x.find('{*}f') is not None and x.find('{*}v') is None for x in root.findall('.//{*}c')))
            values = {x.get('r'):x.findtext('{*}v') for x in sheets[0].findall('.//{*}c')}
            self.assertEqual(values['C10'],'Ready')
            for n,w in [(26,1),(27,2)]:
                winner,rates,scores=weighted(12,85,w,0,0)
                self.assertEqual(values['C'+str(n)],winner)
                self.assertAlmostEqual(float(values['D'+str(n)]),max(scores))
                for i in range(3):
                    self.assertAlmostEqual(float(values['I'+str(14+i)])*100,rates[i])
                    self.assertAlmostEqual(float(values[('G' if w==1 else 'H')+str(20+i)]),scores[i])
            self.assertEqual(len(sheets[0].findall('.//{*}dataValidation')),2)
            raw = {x.get('r'):x.findtext('{*}v') for x in sheets[1].findall('.//{*}c')}
            for n,r in enumerate(data('SC-04/bids'),8):
                for col,key in zip('CDEFG',list(r)[1:]):
                    self.assertEqual(int(raw[col+str(n)]),int(r[key]))

    def test_blind_archive(self):
        with ZipFile(ROOT/'results/inputs.zip') as z:
            self.assertEqual(z.namelist(),[k+'.csv' for k in FILES])
            for k in FILES:
                self.assertEqual(z.read(k+'.csv'),source(k).read_bytes())

    def test_byte_regeneration(self):
        with TemporaryDirectory(dir=ROOT) as tmp:
            out = Path(tmp)/'results'
            run(out)
            original = ROOT/'results'
            self.assertEqual(sorted(p.name for p in out.iterdir()),sorted(p.name for p in original.iterdir()))
            for p in out.iterdir():
                self.assertEqual(p.read_bytes(),(original/p.name).read_bytes(),p.name)
        self.assertEqual(sum(int(r['exact_matches']) for r in result('controls')),3642)


if __name__=='__main__':
    unittest.main()
