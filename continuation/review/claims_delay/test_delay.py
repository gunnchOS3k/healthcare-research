"""Independent checks of finite bounds, witnesses, historical results and saved bytes."""
import csv
import hashlib
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import solve
import stress
from kit import package

HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parents[2]/'projects/VC-01'
RESULTS=HERE/'results'


def cents(amount):
    return int(Decimal(amount)*100)


def read(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def replay(code):
    """Reconstruct from earned amounts without the solver's transfer calendar."""
    word=tuple(map(int,code.removeprefix('L')))
    assert len(word)==12
    totals=tuple(sum(x for lag,x in zip(word,stress.EARN) if lag==d) for d in (0,1,3))
    count=tuple(word.count(d) for d in (0,1,3))
    path=tuple(3000000+sum(a for i,a in enumerate(stress.EARN) if i+word[i]<t)
               -sum(stress.COST[:t])+300000*(t==16) for t in range(1,17))
    return (count,totals,path[2:12:3]),path


class TestDisclosure(unittest.TestCase):
    def test_freeze_and_saved_totals(self):
        solve.check_freeze()
        for line in (HERE/'primary.sha256').read_text().splitlines():
            expected,rel=line.split('  ',1)
            self.assertEqual(hashlib.sha256((HERE/rel).read_bytes()).hexdigest(),expected)
        self.assertEqual((sum(stress.EARN),sum(stress.COST)),(16913120,16200000))
        self.assertEqual(solve.source(),(stress.EARN,stress.COST+(0,)*4,300000))

    def test_original_and_adjusted_controls(self):
        for plan,lag in [('visit',1),('linked',0),('linked',1),('linked',3)]:
            share='0' if plan=='visit' else '50'
            def match(row):
                return (row['plan'],row['lag'],row['share_pct'],row['outside_pct'])==(plan,str(lag),share,'100')
            summary,=filter(match,read(ORIGINAL/'results/summary.csv'))
            base=[r for r in read(ORIGINAL/'results/cash.csv') if match(r)]
            self.assertEqual(len(base),16)
            if plan=='visit':
                amounts=tuple(int(x['visits'])*14000 for x in stress.RAW)
                params=amounts,stress.COST+(0,)*4,0
            else:
                params=solve.source()
            x=solve.collect([lag]*12,*params)
            for t,r in enumerate(base,1):
                original_settlement=params[2] if t>=13+lag else 0
                aligned=params[2] if t==16 else 0
                self.assertEqual(cents(r['closing'])-original_settlement+aligned,x.cash[t-1])
                self.assertEqual(cents(r['cost']),params[1][t-1])
            for k,v in {'close12':x.cash[11],'low_cash':x.low,'close16':x.cash[-1],
                        'margin':x.cash[-1]-3000000,'ordinary':sum(params[0]),'adjustment':params[2]}.items():
                self.assertEqual(cents(summary[k]),v)
            self.assertEqual(int(summary['low_month']),x.cash.index(x.low)+1)
        prior=[r for r in read(HERE/'../payment_timing/tables/extremes.csv')
               if (r['plan'],r['lag'],r['outside_pct'],r['settlement_month'])==('linked','3','100','16')]
        self.assertEqual(len(prior),4)
        self.assertEqual({cents(r['minimum_month_end']) for r in prior},{x.low})
        wb,=(HERE/'../payment_workbook/outputs').glob('*/VC-01.xlsx')
        with ZipFile(wb) as z:
            root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
            for address,expected in [('D12',x.cash[-1]-3000000),('D14',x.cash[11]),('D17',x.low),('D18',x.cash[-1])]:
                node=root.find('.//{*}c[@r="'+address+'"]')
                self.assertEqual(cents(node.findtext('{*}v')),expected)

    def test_dp_extremes_all_profiles(self):
        bounds=read(RESULTS/'bounds.csv')
        self.assertEqual(len(bounds),182)
        for name in ['any','ordered']:
            derived=stress.dp(name=='ordered')
            self.assertEqual(len(derived),91)
            for r in bounds:
                if r['order']!=name:
                    continue
                count=tuple(int(r[k]) for k in ['n0','n1','n3'])
                vals=tuple(cents(r[k]) for k in ['low_minimum_usd','high_minimum_usd','low_close12_usd','high_close12_usd'])
                self.assertEqual(derived.pop(count),(int(r['schedules']),*vals))
                self.assertEqual(int(r['crosses_zero']),int(vals[0]<0<=vals[1]))
            self.assertFalse(derived)

    def test_endpoints_and_disclosed_fields(self):
        rows=read(RESULTS/'paths.csv')
        self.assertEqual(len(rows),256)
        for group in read(RESULTS/'summary.csv'):
            a=group['order']
            k=group['disclosure']
            anchors=[]
            for label in ('lower','upper'):
                code=group[label+'_word']
                (count,dollars,quarters),cash=replay(code)
                self.assertEqual(cents(group[label+'_minimum_usd']),min(cash))
                detail=[r for r in rows if (r['order'],r['disclosure'],r['endpoint'])==(a,k,label)]
                self.assertEqual([cents(r['close_usd']) for r in detail],list(cash))
                self.assertEqual([int(r['month']) for r in detail],list(range(1,17)))
                anchors.append((count,dollars,quarters[-1],quarters)[:solve.LEVELS.index(k)+1])
            self.assertEqual(*anchors)
        self.assertEqual(stress.quotient(-5000,10000),-1)
        self.assertEqual(stress.quotient(5000,10000),1)
        self.assertEqual(stress.quotient(4999,10000),0)

    def test_exact_pair_by_independent_filter(self):
        a,b='L003310000000','L030310000000'
        signature,path=replay(a)
        matches=[]
        for first,second in combinations(range(12),2):
            for single in set(range(12))-{first,second}:
                word='L'+''.join('3' if j in (first,second) else '1' if j==single else '0' for j in range(12))
                if replay(word)[0]==signature:
                    matches.append(word)
        self.assertEqual(sorted(matches),[a,b])
        self.assertEqual((min(path),min(replay(b)[1])),(-916440,471060))
        self.assertEqual(path[4],471060-1387500)
        self.assertEqual(replay(b)[1][4],471060+1441440-1387500)

    def test_exact_dates_are_necessary_and_sufficient(self):
        masks=set()
        for r in read(RESULTS/'differences.csv'):
            k,p=replay(r['below_word'])
            other,q=replay(r['nonnegative_word'])
            self.assertEqual(k,other)
            self.assertTrue(min(p)<0<=min(q))
            ds=frozenset('M'+str(t) for t,(x,y) in enumerate(zip(p,q),1) if x!=y)
            self.assertEqual(ds,frozenset(r['distinct_dates'].split()))
            masks.add(ds)
        self.assertEqual(len(masks),3)
        rows=read(RESULTS/'subsets.csv')
        self.assertEqual(len(rows),512)
        for r in rows:
            valid=(r['order']=='ordered' or all(m.intersection(r['months'].split()) for m in masks))
            self.assertEqual(int(r['sufficient']),int(valid))
        exact=read(HERE/'stress.csv')
        for name in ['any','ordered']:
            extra,=[r for r in exact if r['order']==name and r['allowed_lags']=='0 1 3' and r['precision_cents']=='1']
            summary,=[r for r in read(RESULTS/'summary.csv') if r['order']==name and r['disclosure']=='quarters']
            for j,k in [('groups','groups'),('ambiguous','ambiguous_groups'),('in_ambiguous','schedules_in_ambiguous_groups')]:
                self.assertEqual(extra[j],summary[k])
            dates={r['months'].replace('M','').replace(' ','+') for r in read(RESULTS/'minimum.csv') if r['order']==name}
            self.assertEqual(dates,set(extra['smallest_lists'].split(' or ')))
        self.assertEqual([int(r['schedules']) for r in exact],[3**12]*3+[2**13-1,(3**13-1)//2])

    def test_lag_two_counterexample(self):
        observations=[]
        for code in ['002210000032','003210000022']:
            w=tuple(map(int,code))
            dates=[i+d for i,d in enumerate(w,1)]
            self.assertEqual(dates,sorted(dates))
            totals=tuple((w.count(d),sum(a for a,b in zip(stress.EARN,w) if b==d)) for d in range(4))
            _,money=replay(code)
            self.assertEqual(money[:12],stress.balance(w))
            observations.append((totals,money))
        (left,a),(right,b)=observations
        self.assertEqual(left,right)
        # The exchanged service-11 payment also moves during runoff, outside the target dates.
        self.assertEqual([i for i,(x,y) in enumerate(zip(a,b),1) if x!=y],[5,13])
        self.assertEqual((min(a),min(b)),(471060,-916440))

    def test_ordering_and_disclosure(self):
        for r in read(RESULTS/'bounds.csv'):
            if r['order']=='ordered':
                self.assertEqual(cents(r['low_minimum_usd'])<0,int(r['n3'])>=3)
                self.assertEqual(cents(r['high_minimum_usd'])<0,int(r['n3'])>=3)
        for code in ['ordered','any']:
            lines=[r for r in read(RESULTS/'summary.csv') if r['order']==code]
            for a,b in zip(lines,lines[1:]):
                self.assertGreaterEqual(int(b['groups']),int(a['groups']))
                self.assertLessEqual(int(b['schedules_in_ambiguous_groups']),int(a['schedules_in_ambiguous_groups']))
                self.assertLessEqual(cents(b['widest_minimum_usd']),cents(a['widest_minimum_usd']))

    def test_regenerate_all(self):
        with TemporaryDirectory(dir=HERE) as d:
            output=Path(d)
            solve.write_tables(output/'results')
            stress.main(output/'stress.csv')
            package(output/'practice.zip')
            for target in [HERE/'practice.zip',HERE/'stress.csv',*RESULTS.glob('*.csv')]:
                self.assertEqual((output/target.relative_to(HERE)).read_bytes(),target.read_bytes())
            with ZipFile(output/'practice.zip') as z:
                self.assertEqual(z.namelist(),['learn.md','months.csv'])
                self.assertEqual(z.read('months.csv'),(ORIGINAL/'months.csv').read_bytes())


if __name__=='__main__':
    unittest.main()
