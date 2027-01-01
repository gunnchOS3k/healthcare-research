"""Recompute program choices from hand-encoded fixtures and independent equations."""
import re
import tempfile
import unittest
from collections import Counter
from itertools import product
from pathlib import Path
from xml.etree import ElementTree
from common import ROOT, PILOT, read
from strategy import boundary
from run import run


def table(name):
    return read(ROOT/'results'/(name+'.csv'))


def one(rows,**keys):
    result, = [r for r in rows if all(r[k]==str(v) for k,v in keys.items())]
    return result


def ints(r,names):
    return tuple(int(r[k]) for k in names.split())


def week(x):
    a,b,c=x
    return 100*a+200*b+150*c,a+2*b+2*c+(c>0)


class Districts(unittest.TestCase):
    def test_pair_feasibility_and_independent_frontiers(self):
        # Separate binning by exact visit count, then discard dominated caps.
        grid,frontier = table('HF-05'),table('frontier')
        self.assertEqual((len(grid),len(frontier)),(192,305))
        choices = {x:week(x) for x in product(range(9),range(7),range(6))}
        for teaching,lost in product((0,3,6),(0,3)):
            eligible = {t:[x for x,(p,h) in choices.items() if h<=16-teaching-t] for t in (0,lost)}
            for mode,floor in product(('weekly','fortnight'),range(4)):
                best,threshold = {},{}
                for a,b in product(eligible[0],eligible[lost]):
                    if mode=='weekly':
                        if min(a+b)<floor:
                            continue
                    elif any(x+y<2*floor for x,y in zip(a,b)):
                        continue
                    n = sum(a+b)
                    p,q = choices[a][0],choices[b][0]
                    cost = max(p,q)
                    rank = (-n,-min(a+b),p+q,abs(sum(a)-sum(b)),tuple(-x for x in a+b))
                    threshold[n] = min(threshold.get(n,9999),cost)
                    if cost not in best or rank<best[cost][0]:
                        best[cost] = rank,a,b
                target = sorted((c,n) for n,c in threshold.items()
                                if all(threshold[v]>c for v in threshold if v>n))
                actual = [(int(r['min_weekly_usd']),int(r['visits'])) for r in frontier
                          if ints(r,'teaching_h lost_h floor')==(teaching,lost,floor) and r['window']==mode]
                self.assertEqual(actual,target)
                for budget in (500,800,1400,2200):
                    r = one(grid,budget_usd=budget,teaching_h=teaching,lost_h=lost,window=mode,floor=floor)
                    solution = min((v for k,v in best.items() if k<=budget),default=None)
                    self.assertEqual(int(r['feasible']),int(solution is not None))
                    if solution is None:
                        self.assertFalse(any(list(r.values())[6:]))
                        continue
                    rank,a,b = solution
                    self.assertEqual(ints(r,'a1 b1 c1 usd1 hours1 a2 b2 c2 usd2 hours2'),
                                     (*a,*week(a),*b,*week(b)))
                    self.assertEqual(ints(r,'visits spend_usd short_weeks worst_gap'),
                                     (-rank[0],rank[2],sum(v<floor for v in a+b),max(0,floor-min(a+b))))
                    ref = one(grid,budget_usd=budget,teaching_h=teaching,lost_h=lost,window=mode,floor=0)
                    self.assertEqual(int(r['visits_lost']),int(ref['visits'])+rank[0])

    def test_equal_weeks_recover_original_decisions(self):
        grid = table('HF-05')
        pilot = read(PILOT/'results/HF-05.csv')
        for ref in pilot:
            cap,t,f = map(int,ref['setting'].split()[1::2])
            row = one(grid,budget_usd=cap,teaching_h=t,lost_h=0,window='weekly',floor=f)
            self.assertEqual(row['feasible'],ref['feasible'])
            if ref['feasible']=='1':
                self.assertEqual(ints(row,'a1 b1 c1 a2 b2 c2'),ints(ref,'A B C')*2)
                self.assertEqual(int(row['visits_lost']),2*int(ref['visits_lost']))

    def test_minimum_and_staff_boundary(self):
        self.assertEqual(week((2,2,2)),(900,11))
        self.assertGreater(week((2,2,2))[1],16-3-3)
        grid = table('HF-05')
        self.assertEqual(Counter((r['window'],r['feasible']) for r in grid),
                         {('weekly','1'):56,('weekly','0'):40,('fortnight','1'):58,('fortnight','0'):38})


class Strategy(unittest.TestCase):
    def test_annual_cash_from_dates_and_thresholds(self):
        rows,ledger = table('HS-01'),table('ledger')
        self.assertEqual((len(rows),len(ledger)),(54,378))
        for row in rows:
            base,dip = ints(row,'base_kusd dip_kusd')
            policy,timing = row['policy'],row['timing']
            selected = [r for r in ledger if list(r.values())[:4]==list(row.values())[:4]]
            self.assertEqual([int(r['year']) for r in selected],list(range(1,8)))
            receipts = [base]*5+[0,0]
            for j in {'early':(1,2),'late':(3,4),'level':(1,2,3,4)}[timing]:
                receipts[j] -= dip//2 if timing=='level' else dip
            self.assertEqual(sum(receipts),5*base-2*dip)
            self.assertEqual(sum(receipts),int(row['receipts_kusd']))
            funded = []
            previous = 0
            for t,r in enumerate(selected,1):
                # Recompute balance from opening dates, never from the reported prior close.
                cash = sum(receipts[:t])-sum(c+(t-s)*q for s,c,q in funded)
                due = sum(q for s,c,q in funded)
                self.assertEqual(ints(r,'opening receipt recurring before_capital'),(previous,receipts[t-1],due,cash))
                gate = phase = gap = pending = paid = 0
                action = 'complete' if t<=5 else 'stress'
                if len(funded)<3 and t<=5:
                    pending = len(funded)+1
                    price,annual = ((50,5),(80,8),(90,10))[len(funded)]
                    gate = price+20+{'Run':0,'Buffer':1,'Bridge':2}[policy]*(due+annual)
                    gap = max(0,gate-cash)
                    action = 'defer'
                    if cash>=gate:
                        paid,phase = price,pending
                        funded.append((t,price,annual))
                        action = 'fund'
                self.assertEqual(ints(r,'pending trigger funded capital restart_gap'),(pending,gate,phase,paid,gap))
                self.assertEqual(r['action'],action)
                previous = cash-paid
                self.assertEqual(ints(r,'close next_annual reserve_gap'),
                                 (previous,sum(q for s,c,q in funded),max(0,20-previous)))
            self.assertEqual(ints(row,'desk_year training_year evening_year'),
                             tuple(s for s,c,q in funded)+(0,)*(3-len(funded)))
            self.assertEqual(ints(row,'close5_kusd close6_kusd close7_kusd'),
                             tuple(int(r['close']) for r in selected[4:]))
            self.assertEqual(ints(row,'funded annual_kusd'),(len(funded),sum(q for s,c,q in funded)))
            self.assertEqual(ints(row,'breaches5 stress_breaches bridge_gap_kusd'),(0,0,0))
            self.assertTrue(all(int(r['close'])>=20 for r in selected))

    def test_posthoc_crossing_via_subtraction(self):
        for r in table('HS-01'):
            end,annual = ints(r,'close5_kusd annual_kusd')
            self.assertGreater(annual,0)
            breached = 5
            while end>=20:
                end -= annual
                breached += 1
            self.assertEqual(ints(r,'full_years first_breach breach_close_kusd'),(breached-6,breached,end))
        self.assertEqual(boundary(46,13),(2,8,7))
        self.assertEqual(boundary(20,0),(None,None,None))
        self.assertEqual(boundary(19,5),(0,5,19))


class Partners(unittest.TestCase):
    # After removing Current, bits 0..3 = Hill Tue, 4..7 = Park Tue, 8 = River Mon at 20.
    def test_bit_masks_rebuild_all_worst_states(self):
        states,grid = table('states'),table('HS-04')
        self.assertEqual((len(states),len(grid)),(168,96))
        names,prices = ('Bridge','East','West'),(210,300,240)
        bids = (0x7c,0x10f,0xe0)
        bits = lambda mask:bin(mask).count('1')
        for r in grid:
            end,cap,floor = ints(r,'end_hour budget_usd zone_floor')
            closed = [0,1] if r['stress'] in ('closure','both') else [0]
            allowed = []
            for mask in range(8):
                chosen = [i for i in range(3) if (1<<i)&mask]
                cost = sum(prices[i] for i in chosen)
                label = '+'.join(names[i] for i in chosen) or 'None'
                outcomes = []
                missing = [-1] + (chosen if r['stress'] in ('provider','both') else [])
                for failure,stop in product(missing,closed):
                    coverage = 0
                    for i in chosen:
                        if i!=failure:
                            coverage |= bids[i]
                    if end==20:
                        coverage &= 0x77
                    if stop:
                        coverage &= 0x133
                    outcome = (bits(coverage),bits(coverage&255),bits(coverage&256),
                               bits(coverage&15),bits(coverage&240))
                    outcomes.append(outcome)
                    state = one(states,end_hour=end,stress=r['stress'],plan=label,closure=stop,
                                missing='none' if failure<0 else names[failure])
                    self.assertEqual(ints(state,'new_hours priority_hours River Hill Park'),outcome)
                worst = list(map(min,zip(*outcomes)))
                if cost<=cap and min(worst[3:])>=floor:
                    allowed.append((-worst[1],-outcomes[0][1],-outcomes[0][0],cost,label,*worst[3:]))
            self.assertEqual(bool(allowed),bool(int(r['feasible'])))
            if allowed:
                w,p,n,c,name,h,k = min(allowed)
                self.assertEqual(r['plan'],name)
                self.assertEqual(ints(r,'guaranteed_priority listed_priority listed_hours cost_usd min_hill min_park'),
                                 (-w,-p,-n,c,h,k))
                self.assertEqual(r['usd_per_guaranteed'],str(round(c/-w,2)) if w else '')
            else:
                self.assertFalse(any(list(r.values())[5:]))

    def test_distinct_worst_states(self):
        rows = table('HS-04')
        r = one(rows,end_hour=20,budget_usd=750,stress='provider',zone_floor=1)
        self.assertEqual(ints(r,'min_hill min_park guaranteed_priority'),(1,2,4))
        self.assertEqual(one(rows,end_hour=20,budget_usd=750,stress='both',zone_floor=1)['feasible'],'0')


class Evidence(unittest.TestCase):
    def test_matching_original_controls(self):
        data = table('controls')
        self.assertEqual(len(data),8)
        self.assertEqual(sum(int(r['original_rows']) for r in data),734)
        self.assertTrue(all(r['original_rows']==r['exact_matches'] for r in data))

    def test_local_links_and_graphics(self):
        for path in ROOT.glob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
                self.assertTrue((ROOT/target).is_file(),target)
        for name in ('frontier','partner_map'):
            root = ElementTree.parse(ROOT/'results'/(name+'.svg')).getroot()
            self.assertTrue(root.find('{*}desc').text)
            self.assertTrue(root.find('{*}title').text)
            if name=='frontier':
                self.assertEqual(len(root.findall('.//{*}circle')),3)
            else:
                self.assertEqual(len(root.findall('.//{*}rect')),25)
                self.assertIn('C + E + W',[n.text for n in root.findall('.//{*}text')])

    def test_clean_byte_replay(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            work = Path(temp)/'out'
            run(work)
            expected = ROOT/'results'
            self.assertEqual(sorted(p.name for p in work.iterdir()),sorted(p.name for p in expected.iterdir()))
            for p in expected.iterdir():
                self.assertEqual(p.read_bytes(),(work/p.name).read_bytes(),p.name)
            with self.assertRaises(FileExistsError):
                run(work)


if __name__=='__main__':
    unittest.main()
