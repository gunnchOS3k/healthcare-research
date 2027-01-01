"""Independent control totals, closed forms, transaction order and exact boundaries."""
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

import renewal as r
import curve
import practice

HERE=Path(__file__).resolve().parent
RESULTS=HERE/'results'


def read(file):
    with file.open(newline='') as f:
        return list(csv.DictReader(f))


def flags(row):
    return (int(row['renew_units']),int(row['conversion_pct']),int(row['lag_years']),
            row['prior'],row['order'])


def independent(n,p,lag,b,prior,order):
    # Price equals percent numerically only for the source $100 unit.
    q=F(20,21)
    value=(1+q)*((n-b)*p*q**(1+lag)-2000)
    by_year=[2000,2000-(n-b)*p,-(n-b)*p] if lag else [2000-(n-b)*p]*2+[0]
    first=0 if order=='fee_first' or (lag and prior=='parent') else n*p
    return value,by_year,max(2000,4000-first)


class Independent(unittest.TestCase):
    def test_all_decisions(self):
        table=read(RESULTS/'decisions.csv')
        self.assertEqual(len({flags(row)+(row['stop_units'],) for row in table}),240)
        for row in table:
            n,p,lag,prior,order=flags(row)
            b=int(row['stop_units'])
            q,annual,need=independent(n,p,lag,b,prior,order)
            self.assertEqual(int(row['added_units']),2*(n-b))
            self.assertEqual(q,F(int(row['value_num']),int(row['value_den'])))
            self.assertEqual(int(row['opening_required_usd']),need)
            self.assertEqual(annual,[int(row[f'budget_y{i}_usd']) for i in [4,5,6]])
            self.assertEqual(int(row['budget_total_usd']),4000-2*(n-b)*p)
            self.assertEqual(F(row['net_to_y6_usd']),F(round(100*q),100))
            until5=q-((n-b)*p*F(20,21)**3 if lag else 0)
            self.assertEqual(F(row['net_to_y5_usd']),F(round(100*until5),100))
            for limit in [1000,2000]:
                self.assertEqual(int(row['screen_'+str(limit)]),q>0 and max(annual)<=limit and need<=2000)

    def test_all_boundaries_and_ties(self):
        data=read(RESULTS/'bounds.csv')
        self.assertEqual(len(data),96)
        for row in data:
            n,p,lag,prior,order=flags(row)
            cap=int(row['annual_limit_usd'])
            v,b,c=[],[],[]
            for k in range(81):
                score,annual,need=independent(n,p,lag,k,prior,order)
                if score>0:
                    v.append(k)
                if max(annual)<=cap:
                    b.append(k)
                if score>0 and max(annual)<=cap and need<=2000:
                    c.append(k)
            self.assertEqual([int(row['max_stop_'+x]) for x in ['value','budget','joint']],
                             [max(group,default=-1) for group in (v,b,c)])
            self.assertEqual(row['first_failed_stop'],str(max(c,default=-1)+1))
        self.assertEqual(independent(40,100,0,19,'available','receipt_first')[0],0)
        self.assertTrue(all(int(row['max_stop_value'])==18 for row in data
                            if flags(row)[:3]==(40,100,0)))

    def test_historical_contrast_with_residual_zero(self):
        original=read(r.EARLY/'VC-05.csv')
        controls={(row['profile'],int(row['conversion_pct']),int(row['lag_years'])):row for row in original
                  if row['annual_cost_usd']=='2000' and row['discount_pct']=='5'}
        for row in read(RESULTS/'decisions.csv'):
            if row['stop_units']!='0':
                continue
            n,p,lag,_,_=flags(row)
            end='net_at_40_usd' if n==40 else 'net_at_cap_usd'
            self.assertEqual(row['inception_five_renew_usd'],controls['full',p,lag][end])
            self.assertEqual(row['inception_five_stop_usd'],controls['short',p,lag][end])

    def test_cash_conservation_and_order(self):
        events=read(RESULTS/'transactions.csv')
        cases={flags(row) for row in events}
        self.assertEqual(len(cases),48)
        for key in cases:
            n,p,lag,prior,order=key
            lines=[e for e in events if flags(e)==key]
            self.assertEqual(len(lines),5)
            kinds=[e['kind'] for e in lines if e['time']=='4']
            self.assertEqual(kinds,['fee','credit'] if order=='fee_first' else ['credit','fee'])
            self.assertEqual(sum(int(e['parent_retained_usd']) for e in lines),lag*(prior=='parent')*p*n)
            self.assertEqual(sum(int(e['account_change_usd'])+int(e['parent_retained_usd'])
                                 for e in lines),(2+lag)*p*n-4000)
            self.assertEqual(2000-min(int(e['balance_at_2000_usd']) for e in lines),
                             independent(n,p,lag,0,prior,order)[2])

    def test_historical_cost_threshold(self):
        profiles={'none':[],'short':[1,2,3],'delayed':[3,4,5],'full':[1,2,3,4,5]}
        rows=read(RESULTS/'controls.csv')
        self.assertEqual((len(rows),sum(int(s['pilot_compared']) for s in rows)),(216,36))
        for row in rows:
            years=profiles[row['profile']]
            discount=F(100,100+int(row['discount_pct']))
            cost=20000+sum(int(row['annual_cost_usd'])*discount**(i-1) for i in years)
            for t,field in ((5,'threshold_y5'),(6,'threshold_all')):
                factor=sum(int(row['conversion_pct'])*discount**(i+int(row['lag_years']))
                           for i in years if i+int(row['lag_years'])<=t)
                a=int(row[field])
                if factor:
                    self.assertLess((a-1)*factor,cost)
                    self.assertGreaterEqual(a*factor,cost)
                else:
                    self.assertEqual(a,-1)

    def test_negative_cases(self):
        data=r.inputs()[0]
        for args in [(40,-1,100,1),(40,81,100,1),(40,0,100,2),(40,0,101,1),(40,0,100,True)]:
            with self.assertRaises(ValueError):
                r.increments(data,*args)
        with self.assertRaises(ValueError):
            r.account([], 'available','receipt_first')
        with self.assertRaises(ValueError):
            r.frontier([True,False,True],2)
        with self.assertRaises(ValueError):
            r.index([{'year':4}]*2,['year'])
        _,loss,zero=r.increments(data,40,0,0,0)
        self.assertLess(loss,0)
        self.assertEqual(zero['budget_total_usd'],4000)
        _,bad,report=r.increments(data,80,80,100,0)
        self.assertLess(bad,0)
        self.assertEqual(report['inception_five_renew_usd'],'5543.91')
        self.assertEqual(report['added_units'],0)

    def test_curve_rebuild(self):
        svg=curve.draw()
        self.assertEqual((RESULTS/'renewal.svg').read_bytes(),svg.encode())
        root=ElementTree.fromstring(svg)
        series=root.findall('.//{*}polyline')
        self.assertEqual(len(series),2)
        for path in series:
            points=[list(map(float,item.split(','))) for item in path.get('points').split()]
            self.assertEqual(len(points),41)
            for b,(x,y) in enumerate(points):
                dollar=independent(40,100,1,b,'available','fee_first')[0]
                if path.get('id')=='net_to_y5_usd':
                    dollar-=(40-b)*100*F(20,21)**3
                self.assertEqual(x,112+20*b)
                self.assertAlmostEqual(y,298-.039*float(dollar),delta=.001)

    def test_byte_rebuild_and_kit(self):
        with TemporaryDirectory(dir=HERE) as folder:
            out=Path(folder)
            counts=r.build(out)
            self.assertEqual(counts,{'decisions':240,'budgets':180,'transactions':240,'bounds':96,'controls':216})
            for name in counts:
                f=name+'.csv'
                self.assertEqual((out/f).read_bytes(),(RESULTS/f).read_bytes())
            practice.build(out/'Practice.zip')
            self.assertEqual((out/'Practice.zip').read_bytes(),(HERE/'Practice.zip').read_bytes())
            with ZipFile(out/'Practice.zip') as z:
                self.assertEqual(sorted(z.namelist()),['assumptions.csv','learn.md','profiles.csv'])
                self.assertEqual(z.read('learn.md').count(b'## '),7)


if __name__=='__main__':
    unittest.main()
