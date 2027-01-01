"""Offline source checks for the executive review. No original solution imports."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv
import unittest
import review_board as b
import sheets

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]


def read(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def lab(key):
    return read(BASE / f'labs/{key}/comparison.csv')


class TestEvidence(unittest.TestCase):
    def test_reviewed_entries(self):
        rows = read(HERE/'evidence.csv')
        self.assertEqual(len(rows),120)
        self.assertEqual(len(set(r['decision_check'] for r in rows)),120)
        self.assertEqual(len(set(r['resource_to_price'] for r in rows)),120)
        self.assertEqual(Counter(r['priority'] for r in rows), {'S':43,'C':42,'R':35})
        self.assertEqual(sum(r['challenge_label']=='setting' for r in rows),110)
        self.assertEqual(sum(bool(r['memo_currency_example']) for r in rows),30)
        self.assertEqual(sum(bool(r['worked_aid']) for r in rows),5)
        cost_prompts = set()
        for r in rows:
            memo = (BASE/r['memo']).read_text().splitlines()
            board = (BASE/r['board']).read_text().splitlines()
            if r['memo_currency_example']:
                self.assertIn(r['memo_currency_example'], ' '.join(memo))
            self.assertIn(r['anchor'],memo[int(r['memo_line'])-1])
            self.assertIn('No individual achievement',board[int(r['portfolio_line'])-1])
            cost_prompts.add(board[int(r['cost_line'])-1])
            pair = board[int(r['practice_line'])-1]
            with (BASE/r['comparison']).open() as f:
                rows_ = list(csv.reader(f))
            col = rows_[0].index(r['field'])
            values = [rows_[int(r[k+'_line'])-1][col] for k in ('first','second')]
            self.assertIn('The values are '+' and '.join(values)+'. Change',pair)
        self.assertEqual(len(cost_prompts),120)

    def test_tamper_rejected(self):
        line = next(t for t in (BASE/'labs/AI-02/board.md').read_text().splitlines() if 'Read brier' in t)
        for altered in (line.replace('0.07061156','0.07061157'),line.replace('lines 2','lines 1'),
                        line.replace('brier','signed_gap')):
            with self.assertRaises(ValueError):
                b.verify_pair(altered,lab('AI-02'))

    def test_identical_exports(self):
        files=b.export()
        self.assertEqual(set(files),{'evidence.csv','orders.csv','AI-02.html','HE-01.html','HF-05.html','SC-02.html','SC-05.html'})
        for name,body in files.items():
            self.assertEqual(body.encode(),(HERE/name).read_bytes())
            if name.endswith('.html'):
                for token in ['Portfolio exercise.', 'Private simulation', '<caption>', '@media print',
                              'No actual spending, individual performance or authorization is recorded.']:
                    self.assertIn(token,body)
                for token in ['<script','http:', 'https:', '<form','<iframe']:
                    self.assertNotIn(token,body)


class TestChoices(unittest.TestCase):
    def test_cent_boundary_and_all_old_orders(self):
        # Independent baseline less mass avoided plus light-price increments.
        goods=read(BASE/'supplies/SC-05/inputs/packages.csv')
        def col(k):
            return [int(g[k]) for g in goods]
        standard=col('standard_usd')
        weights=col('standard_g')
        premium=[100*(l-s) for l,s in zip(col('light_usd'),standard)]
        saved=[s-l for s,l in zip(weights,col('light_g'))]
        dot=lambda x,y: sum(s*t for s,t in zip(x,y))
        self.assertEqual((dot(standard,col('required_lots')),dot(weights,col('required_lots'))),(1287,27400))
        for row in read(HERE/'orders.csv'):
            cap,h,e=map(int,row['case'].split('-'))
            fee=int(row['fee_cents'])
            n=[x+e for x in col('required_lots')]
            base=100*dot(standard,n)
            sizes=[range(1+(limit >> h)) for limit in col('light_limit')]
            cases=[]
            for vec in product(*sizes):
                price=base+dot(premium,vec)+fee*sum(vec)
                if price<=100*cap:
                    cases.append((dot(weights,n)-dot(saved,vec),price,vec))
            self.assertEqual(len(cases),int(row['feasible']))
            if cases:
                self.assertEqual(min(cases),(int(row['grams']),int(row['spend_cents']),tuple(map(int,row['light_mix'].split('/')))))
            else:
                self.assertEqual(int(row['funding_gap_cents']),base-100*cap)
                self.assertEqual(row['grams']+row['spend_cents']+row['light_mix'],'')
        self.assertEqual(148900+16*69,150004)
        self.assertEqual((150000-148900)//16,68)
        self.assertEqual(sheets.CASES['SC-05'][5][2:4],
             [('Full · 68¢','4 / 5 / 1 / 4 / 2','$1,499.88','17,570 g'),
              ('Full · 69¢','4 / 4 / 1 / 4 / 2','$1,494.35','17,820 g')])
        for bad in (-1,.69,True):
            with self.assertRaises(ValueError):
                b.quote(b.fee_options(),150000,bad)

    def test_two_budget_pairs_and_time_floor(self):
        districts=read(BASE/'planning/HF-05/inputs/districts.csv')
        self.assertEqual([d['district'] for d in districts],list('ABC'))
        grid=list(product(*(range(1+int(d['capacity'])) for d in districts)))
        usage={}
        for v in grid:
            cost=sum(int(d['visit_usd'])*k for k,d in zip(v,districts))
            hours=sum(int(d['staff_h'])*k+int(d['setup_h']) for k,d in zip(v,districts) if k)
            usage[v]=cost,hours
        self.assertEqual(usage[(2,2,2)],(900,11))
        rows=lab('HF-05')
        self.assertEqual(len(rows),48)
        for r in rows:
            money,reserved,floor=map(int,r['setting'].split()[1::2])
            choices=[v for v,(cash,hours) in usage.items() if min(v)>=floor and cash<=money and hours<=16-reserved]
            self.assertEqual(bool(choices),bool(int(r['feasible'])))
            if choices:
                best=max(choices,key=lambda v:(sum(v),min(v),-usage[v][0],v[:2]))
                self.assertEqual(best,tuple(int(r[k]) for k in 'ABC'))
                self.assertEqual((sum(best),*usage[best]),tuple(int(r[k]) for k in ('visits','cost_usd','service_hours')))
            else:
                self.assertEqual(r['visits'],'-1')
        for i,case in zip([2,3,14,15,28],sheets.CASES['HF-05'][5]):
            r=rows[i-2]
            self.assertEqual(case[1],' / '.join(r[c] for c in 'ABC'))
            self.assertEqual(case[2],f"${int(r['cost_usd']):,}")
        self.assertTrue(all(rows[i-2]['feasible']=='0' for i in (36,48)))

    def test_shortage_budget_and_common_shock(self):
        source=read(BASE/'supplies/SC-02/inputs/orders.csv')
        self.assertEqual(len(source),84)
        self.assertEqual(sum(int(d['due']) for d in source),840)
        rows=lab('SC-02')
        for i,case in zip([2,3,4,6,7],sheets.CASES['SC-02'][5]):
            row=rows[i-2]
            delay,joint,bqty=map(int,row['setting'].split('-'))
            self.assertEqual(delay,7)
            stock,shorts,units,spend=20,0,0,0
            arrivals=Counter()
            for d in source:
                day=int(d['day'])
                if int(d['due']):
                    lag=delay*int(d['shock'])
                    arrivals[day+lag]+=70-bqty
                    arrivals[day+lag*joint]+=bqty
                    spend+=10*(70-bqty)+12*bqty+50*(bqty>0)
                stock+=arrivals[day]-int(d['need'])
                shorts+=stock<0
                units+=max(0,-stock)
                stock=max(0,stock)
            self.assertEqual((spend,shorts,units),tuple(int(row[k]) for k in ('spend_usd','shortage_days','lost_units')))
            self.assertEqual(case[1:],(f'${spend-8400:,}',str(shorts),str(units)))
            self.assertEqual(spend<=9400,bool(int(row['within_budget'])))

    def test_shared_lesson_and_two_role_cost(self):
        tasks=read(BASE/'training/HE-01/inputs/tasks.csv')
        for r in lab('HE-01'):
            role,plan=r['setting'].split()
            gaps=[t['skill'] for t in tasks if (role=='union' or int(t[role]))
                  and ('0' in (t['lesson'],t['drill'])) and t['block'] not in plan]
            self.assertEqual(len(gaps),int(r['incomplete_tasks']))
        times={t['block']:int(t['add_minutes']) for t in tasks}
        desk=times['Correction']
        analyst=times['Assurance']
        shared=times['Export']
        self.assertEqual((desk,analyst,shared),(12,10,8))
        pairs=[(analyst+shared,analyst+2*shared),(desk+shared,desk+2*shared),
               (desk+analyst+shared,desk+analyst+2*shared),(desk+analyst+2*shared,)*2]
        for actual,case in zip(pairs,sheets.CASES['HE-01'][5]):
            self.assertEqual(case[1:3],tuple(str(n)+' min' for n in actual))
        table=read(BASE/'review/retention_training/results/training.csv')
        def coverage(n):
            r=table[n-2]
            self.assertEqual(r['priority'],'coverage')
            return tuple(int(r[k]) for k in ('shared','budget','incomplete','instructor','participants','tied'))
        self.assertEqual(coverage(62),(0,30,1,30,30,2))
        self.assertEqual(coverage(78),(0,38,0,38,38,1))
        self.assertEqual(coverage(120),(1,20,1,18,26,2))
        self.assertEqual(coverage(140),(1,30,0,30,38,1))


class TestAdministrativeTiming(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel=[tuple(map(int,r.values())) for r in read(BASE/'forecast/AI-02/inputs/events.csv')]

    def test_feature_eligibility(self):
        self.assertEqual(len(self.panel),3000)
        self.assertTrue(all(f==day+31 for day,i,b,f,flag,y in self.panel))
        early=[r for r in self.panel if 151<=r[0]<=230]
        self.assertEqual(len(early),800)
        for index,use_flag in ((0,False),(4,True)):
            get=lambda r:(r[2],r[4] if use_flag else 0)
            cells=defaultdict(list)
            for r in self.panel[:1200]:
                cells[get(r)].append(r[-1])
            p={k:F(1+sum(v),2+len(v)) for k,v in cells.items()}
            brier=sum((p[get(r)]-r[-1])**2 for r in early)/800
            row=lab('AI-02')[index]
            self.assertEqual(row['available'],str(int(not use_flag)))
            self.assertEqual(f'{float(brier):.8f}',row['brier'])
            self.assertIn(row['brier'],sheets.CASES['AI-02'][2])

    def test_late_decisions_by_count(self):
        # Independently group the two released training histories by refit.
        by_band=defaultdict(list)
        for day,i,band,_,_,y in self.panel:
            by_band[band].append((day,y))
        def model(t,band,age):
            labels=[y for d,y in by_band[band] if 45<=t-d<=age]
            return F(1+sum(labels),2+len(labels))
        losses={}
        for t in range(151,301,7):
            for band in (0,1):
                drop,mature=(model(t,band,a) for a in (90,134))
                losses[t,band]=tuple((drop-y)**2-(mature-y)**2 for y in (0,1))
        pending=defaultdict(list)
        final=known=F()
        for day,i,band,_,_,y in self.panel:
            if day<231:
                continue
            z=losses[day-(day-151)%7,band][y]
            final+=z
            if day+45<=331:
                known+=z
            else:
                pending[day,band].append(y)
        self.assertEqual(sum(map(len,pending.values())),140)
        self.assertEqual([sum(sum(v) for (_,k),v in pending.items() if k==b) for b in [0,1]],[15,28])
        tbl=read(BASE/'review/label_uncertainty/results/comparison.csv')
        checks=read(BASE/'review/label_uncertainty/results/checks.csv')
        self.assertAlmostEqual(float(final/700),float(tbl[182]['final']),10)
        self.assertEqual(tbl[182]['days_after_end'],'45')
        self.assertEqual(tbl[182]['pending_start'],'0')
        self.assertLess(final,0)
        for number,case in zip((140,148,150),sheets.CASES['AI-02'][5]):
            r=tbl[number-2]
            key=list(r.values())[:6]
            self.assertEqual(key[:3],['late','7','31'])
            links=[x for x in checks if list(x.values())[:6]==key]
            selected={(int(x['day']),int(x['band'])):(int(x['linked']),int(x['positives'])) for x in links}
            self.assertEqual(len(selected),len(links))
            self.assertEqual(sum(n for n,pos in selected.values()),30)
            self.assertEqual(case[1],' / '.join(str(sum(n for (_,j),(n,pos) in selected.items() if j==k)) for k in (0,1)))
            linked=known
            remaining=defaultdict(list)
            # Evaluate both possible loss differences at each pending position.
            for (day,k),labels in pending.items():
                num,pos=selected.get((day,k),(0,0))
                self.assertTrue(0<=pos<=sum(labels) and 0<=num-pos<=len(labels)-sum(labels))
                a,c=losses[day-(day-151)%7,k]
                linked+=pos*c+(num-pos)*a
                remaining[k if key[3]=='band' else 0].extend([(a,c)]*(len(labels)-num))
            # Dynamic programming over all feasible numbers of positives.
            lo=hi=linked
            for group,options in remaining.items():
                need=int(r['released_counts'].split('|')[group])-sum(pos for (_,k),(_,pos) in selected.items()
                             if key[3]=='total' or group==k)
                bounds={0:(F(),F())}
                for a,c in options:
                    nxt={}
                    for count,(low,high) in bounds.items():
                        for status,loss in enumerate((a,c)):
                            v=count+status
                            if v>need:
                                continue
                            x,y=nxt.get(v,(low+loss,high+loss))
                            nxt[v]=(min(x,low+loss),max(y,high+loss))
                    bounds=nxt
                lo+=bounds[need][0]
                hi+=bounds[need][1]
            for value,name in [(lo/700,'lower'),(hi/700,'upper'),(linked/590,'linked_only'),(final/700,'final')]:
                self.assertAlmostEqual(float(value),float(r[name]),10)
            self.assertLessEqual(lo,final)
            self.assertLessEqual(final,hi)
            self.assertEqual(case[2],f'{float(lo/700):.6f} to {float(hi/700):+.6f}'.replace('-','−'))
            self.assertEqual(case[3],'Drop' if hi<0 else 'Hold')
            if number==140:
                self.assertGreater(linked,0)
                self.assertGreater(hi,0)


if __name__ == '__main__':
    unittest.main()
