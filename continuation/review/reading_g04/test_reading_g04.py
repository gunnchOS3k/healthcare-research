"""Independent read-only tests. Currency computations in integer cents."""
import csv
import importlib.util
from pathlib import Path
import unittest
from decimal import Decimal as D
from collections import defaultdict

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('g04_reader',HERE/'audit_g04.py')
g=importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

def cents(x):
    value=D(x)*100
    if int(value)!=value:
        raise ValueError(x)
    return int(value)

def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


class G04(unittest.TestCase):
    def test_separate_outstanding(self):
        g.fingerprints()
        hidden=g.ordinary()
        cash=read(g.PAY/'results/cash.csv')
        count=0
        for i,r in enumerate(cash):
            tail=cash[i+1:i+17-int(r['month'])]
            due=sum(cents(v['ordinary_paid'])-cents(v['ordinary']) for v in tail)
            net=sum(cents(v['adj_paid'])-cents(v['adj_earned']) for v in tail)
            self.assertEqual(due+net,cents(r['pending']))
            count+=int(due+net>0 and net<0)
        self.assertEqual((len(cash),count,len(hidden)),(448,6,6))
        self.assertEqual([(t[1],cents(t[2]),cents(t[3])) for t in hidden if t[0]==('linked','3','50','120')],
                         [(12,4102560,-840000),(13,2758560,-840000),(14,1317120,-840000)])

    def test_comparison_by_final_sign(self):
        result=g.stress()
        self.assertEqual(result,dict(later_higher=36,later_lower=27,equal=18,opposite_close_sign=13))
        identified=0
        for row in read(g.EXTRA):
            if 'lag 12' not in row['setting']:
                continue
            terminal=3000000+cents(row['linked_net_usd'])
            provisional=cents(row['linked_m16_usd'])
            if (terminal<0)!=(provisional<0):
                self.assertLess(terminal,0)
                self.assertGreater(provisional,0)
                identified+=1
        self.assertEqual(identified,13)

    def test_witness(self):
        self.assertEqual(tuple(cents(v) for v in g.witness()),(-916440,471060))
        paths=read(g.PAIR/'paths.csv')
        lo,hi=paths[96:112],paths[112:128]
        self.assertEqual([n for n,(a,b) in enumerate(zip(lo,hi),1) if a['close_usd']!=b['close_usd']],[2,5])
        for r in (lo,hi):
            self.assertEqual(sum(cents(v['ordinary_paid_usd']) for v in r),16913120)
            self.assertEqual(sum(cents(v['expense_usd']) for v in r),16200000)
            self.assertEqual(sum(cents(v['settlement_paid_usd']) for v in r),300000)

    def test_before_receipt_by_backwards_reconciliation(self):
        summary=g.contract()
        blocks=read(g.WINDOW/'settlement.csv')
        totals=read(g.WINDOW/'VC-02.csv')
        also=set()
        self.assertEqual((len(blocks),len(totals)),(4320,288))
        for j,total in enumerate(totals):
            low=current=cents(total['final_cash'])
            for item in reversed(blocks[15*j:15*j+15]):
                self.assertEqual(current,cents(item['closing_usd']))
                current-=cents(item['settlement_usd'])+cents(item['fee_usd'])
                low=min(current,low)
                if item['month']=='12':
                    also.add((item['fee'],current))
                current+=cents(item['expense_usd'])
            self.assertEqual((current,low),(2000000,cents(total['lowest_cash'])))
        self.assertEqual({v for _,v in also},{-2000000,-997100})
        self.assertEqual((summary['trios'],summary['return_changed'],summary['dec_sign_changed'],summary['lowest_changed']),
                         (96,36,48,0))
        self.assertEqual((summary['negative_trough'],summary['positive_margin'],summary['zero_margin'],summary['negative_margin']),
                         (288,42,3,243))
        self.assertEqual(summary['worse_at_final'],36)

    def test_repayment_is_not_all_downside(self):
        terms=read(g.WINDOW/'VC-02.csv')
        separate=defaultdict(int)
        standards=defaultdict(list)
        for row in terms:
            charge=cents(row['return_usd'])
            paid=cents(row['provisional_paid_usd'])
            if charge>0:
                if charge<=paid:
                    separate['advance_only']+=1
                elif paid:
                    separate['both']+=1
                else:
                    separate['downside_only']+=1
            self.assertEqual(max(charge-paid,0),max(0,-cents(row['entitlement_usd'])))
            key=tuple(row[f] for f in ('gate','structure','fee','revision_usd'))
            standards[key].append(cents(row['december_cash']))
        self.assertEqual(dict(separate),dict(advance_only=50,both=12,downside_only=24))
        strict=sum(min(l)<0<max(l) for l in standards.values())
        ties=sum(min(l)<0==max(l) for l in standards.values())
        self.assertEqual((strict,ties),(40,8))
        self.assertEqual([cents(terms[i-2]['return_usd']) for i in (9,41)],[5250000,750000])

    def test_cms_rounding(self):
        reductions,transfers,reported,residuals=g.cms()
        self.assertEqual((reductions,transfers,reported),(D('2037.3'),D('-1215.2'),D('822.2')))
        self.assertEqual(residuals,[1,0,0,0])
        self.assertEqual(100*reported,100*(reductions+transfers)+10)
        # Independent intervals for adding two inputs, each printed to the nearest 0.1M.
        self.assertLess(max(D('550.65')-D('616.55'),D('-65.75')),
                        min(D('550.75')-D('616.45'),D('-65.65')))

    def test_appendix_additivity_posthoc(self):
        # Follow-up after finding the more precise appendix. Each item is $10,000.
        # I.1 and I.3, applied rows for all, medical, surgical respectively.
        for triples,expected in [
             (((88689,2893,91582),(48387,11177,59564),(39480,-8284,31197)),(822,0,821)),
             (((8558,18,8576),(2662,1415,4077),(5937,-1397,4540)),(-41,0,-41))]:
            gaps=tuple(a-b-c for a,b,c in zip(*triples))
            self.assertEqual(gaps,expected)
            for expenditure,settlement,total in triples:
                self.assertLessEqual(abs(2*(expenditure+settlement-total)),3)
            self.assertGreater(2*abs(gaps[0]),3)
            self.assertGreater(2*abs(gaps[2]),3)
