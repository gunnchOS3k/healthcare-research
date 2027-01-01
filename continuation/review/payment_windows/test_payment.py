"""Independent deterministic checks for each separate finance exercise."""
import itertools
import tempfile
import unittest
from collections import Counter,defaultdict
from pathlib import Path

import claims
import outreach
import network
import run
from common import HERE,read


def rows(file):
    return read(HERE/'results'/file)


def independent_appeals(items,n,priority,limit,lag):
    filed = {}
    for day in range(1,max(x.day for x in items)+limit+1):
        eligible = [r for r in items if r.day<=day<=r.day+limit and r.code not in filed]
        eligible.sort(key=lambda r:r.code)
        if priority=='old':
            eligible.sort(key=lambda r:r.day)
        else:
            eligible.sort(key=lambda r:-r.amount)
            if priority=='guard':
                eligible.sort(key=lambda r:r.day if day-r.day>=limit-2 else 10000)
        filed.update((x.code,day) for x in eligible[:n])
    money = Counter()
    for r in items:
        if r.code not in filed:
            money['expired_count'] += 1
            money['expired_usd'] += r.amount
            money['foregone_usd'] += r.amount*r.success
        elif r.success:
            payment = filed[r.code]+r.delay+lag
            money['final_cash'] += r.amount
            money['cash_day90'] += r.amount*int(payment<=90)
            for age in (30,60,90):
                money['paid_age'+str(age)] += r.amount*int(payment<=r.day+age)
    return money


class Claims(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(len(claims.controls(claims.inputs())),8)

    def test_expiry_edge_and_hidden_labels(self):
        data = [claims.Claim(str(i),1,'coding',10,1,1) for i in range(3)]
        events = claims.schedule(data,1,'old',1,7)
        self.assertEqual([(e.filed,e.paid,e.status) for e in events],
                         [(1,9,'paid'),(2,10,'paid'),(0,0,'expired')])
        raw = claims.inputs()
        swapped = [x._replace(success=1-x.success,delay=100-x.delay) for x in raw]
        dates = lambda source:[(x.claim.code,x.filed) for x in claims.schedule(source,3,'guard',30,7)]
        self.assertEqual(dates(raw),dates(swapped))

    def test_replay_and_buckets(self):
        claims_raw = claims.inputs()
        audit = defaultdict(list)
        for x in rows('waterfall.csv'):
            keys = tuple(x[k] for k in claims.KEY.split())
            self.assertEqual(sum(int(x[f]) for f in ('expired','pending','due','failure')),int(x['unpaid']))
            self.assertEqual(int(x['unpaid'])+int(x['paid']),int(x['denied']))
            audit[keys].append(x)
        self.assertEqual(len(audit),36)
        for x in rows('HF-03.csv'):
            k = tuple(x[c] for c in claims.KEY.split())
            money = independent_appeals(claims_raw,int(k[0]),k[1],int(k[2]),int(k[3]))
            for field in ('expired_count','expired_usd','foregone_usd','paid_age30','paid_age60',
                          'paid_age90','final_cash','cash_day90'):
                self.assertEqual(int(x[field]),money[field])
            self.assertEqual(sum(int(y['paid']) for y in audit[k]),money['paid_age60'])
            self.assertEqual(len(audit[k]),3)


def direct_actions(row,code,scale,case,txt,call):
    _,b,bm,p,pm,_,_ = row
    text_now = code in (2,3)
    calls_now = code in (1,3,4,5)
    people = (b if code in (4,5) else 0)+(p if code in (1,3,5) else 0)
    missed = (bm if code in (4,5) else 0)+(pm if code in (1,3,5) else 0)
    price = (b*int(text_now)+4*people)*scale + 240*int(text_now and not txt) + 480*int(calls_now and not call)
    # Gain in tenths. Primary solver instead stores hundredths.
    gain = scale*((2*bm if text_now and case!='null' else 0)+
                  missed*{'high':5,'low':1,'null':0}[case])
    return txt or text_now,call or calls_now,price,gain


def dual(data,scale,case,cap,funding):
    # Minimize expenditure for an exact gain by activation and coverage.
    labels = {(False,False,0,0):0}
    for row in data:
        m = row[0]
        authorized = 2*cap if funding=='annual' else ((m+2)//3)*cap//2
        cand = {}
        choices = {(t,c):[direct_actions(row,k,scale,case,t,c) for k in range(6)]
                   for t,c in itertools.product([True,False],repeat=2)}
        for (txt,call,count,old_gain),spent in labels.items():
            for code,(t,c,price,gain) in enumerate(choices[txt,call]):
                total = spent+price
                if total<=authorized:
                    key = t,c,count+(code%2),gain+old_gain
                    if total<cand.get(key,10**9):
                        cand[key] = total
        labels = cand
    return labels


class Outreach(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(len(outreach.controls(outreach.inputs())),12)

    def test_annual_optima(self):
        data = outreach.inputs()
        groups = defaultdict(list)
        for x in rows('HF-04.csv'):
            groups[int(x['scale']),x['response'],int(x['budget']),x['funding']].append(x)
        self.assertEqual(len(groups),24)
        for (scale,case,cap,funding),trials in groups.items():
            scores = dual(data,scale,case,cap,funding)
            for r in trials:
                floor = int(r['phone_months'])
                best = min(((-g,c) for (t,p,n,g),c in scores.items() if n>=floor),default=None)
                self.assertEqual(best is not None,bool(int(r['feasible'])))
                if best is None:
                    self.assertEqual(r['plan'],'')
                    continue
                self.assertEqual(best,(-round(10*float(r['gain'])),round(2*float(r['cost_usd']))))
                self.assertEqual(len(r['plan']),12)
                txt = call = False
                cost = gain = 0
                for row,code in zip(data,map(int,r['plan'])):
                    txt,call,p,g = direct_actions(row,code,scale,case,txt,call)
                    cost += p
                    gain += g
                    limit = 2*cap if funding=='annual' else ((row[0]+2)//3)*cap//2
                    self.assertLessEqual(cost,limit)
                self.assertEqual((-gain,cost),best)

    def test_small_exhaustive_and_quarter_boundary(self):
        data = outreach.inputs()[:4]
        for case in ('high','low','null'):
            all_paths = outreach.frontier(data,1,case,2000,'quarterly')
            brute = []
            for codes in itertools.product(range(6),repeat=4):
                txt = call = False
                cost = gain = 0
                for row,code in zip(data,codes):
                    txt,call,price,g = direct_actions(row,code,1,case,txt,call)
                    cost += price
                    gain += g
                    if cost>(1000 if row[0]<=3 else 2000):
                        break
                else:
                    brute.append((-10*gain,cost,''.join(map(str,codes)),sum(i%2 for i in codes)))
            for floor in range(5):
                choose = lambda items:min((x for x in items if x[3]>=floor),default=None)
                self.assertEqual(choose(all_paths),choose(brute))
        self.assertEqual(outreach.ledger(data,1,'high',2000,'quarterly','1111')[2][4],522)
        self.assertEqual(outreach.ratio(0,0),-1)


class Network(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(len(network.controls(network.inputs())),128)

    def test_thresholds_and_cash(self):
        data = network.inputs()
        summary = rows('VC-02.csv')
        self.assertEqual(len(summary),288)
        for x in summary:
            gate,pct,fee,revision = map(int,(x['gate'],x['withhold_pct'],x['fee'],x['revision_usd']))
            def signed(s):
                if s<0:
                    return s/4
                if x['structure']=='excess':
                    return max(s-gate,0)/2
                return s/2 if s>=gate else 0
            preliminary = signed(90000)*(1-pct/100)
            final = signed(90000-revision)
            need = int(x['savings_needed'])
            self.assertLess(signed(need-1)+12000*fee,40000)
            self.assertGreaterEqual(signed(need)+12000*fee,40000)
            self.assertEqual(float(x['true_up_usd']),final-preliminary)
            self.assertEqual(float(x['margin_usd']),final+12000*fee-40000)
            # Cumulative formula independent of sequential ledger.
            values = []
            for m in range(1,16):
                prior = sum(r[1] for r in data[:max(0,m-2)])*fee
                expenses = min(40000,3333*m) if m<12 else 40000
                before = 20000+prior-expenses+(preliminary if m>12 else 0)
                close = 20000+fee*sum(r[1] for r in data[:m-1])-expenses
                close += final if m==15 else preliminary if m>=12 else 0
                values.extend([before,close])
            self.assertEqual(float(x['lowest_cash']),min(values))
            self.assertEqual(float(x['final_cash']),values[-1])

    def test_gate_edges(self):
        self.assertEqual(network.entitlement(90000,90000,'whole'),4500000)
        self.assertEqual(network.entitlement(89999,90000,'whole'),0)
        self.assertEqual(network.entitlement(90000,90000,'excess'),0)
        self.assertEqual(network.entitlement(-1,90000,'excess'),-25)
        self.assertEqual(network.threshold(12000,12000,90000,'whole'),0)


class Rebuild(unittest.TestCase):
    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            output = Path(tmp)/'new'
            run.run(output)
            self.assertEqual(len(list(output.iterdir())),10)
            for file in output.iterdir():
                self.assertEqual(file.read_bytes(),(HERE/'results'/file.name).read_bytes())
            with self.assertRaises(FileExistsError):
                run.run(output)
