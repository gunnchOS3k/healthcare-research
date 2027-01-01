"""Independent checks against existing A05 values. No scenario simulation."""
from collections import Counter
import csv
from fractions import Fraction
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE/'../../../projects/HF-01'
EXT = HERE/'../../finance/results/HF-01.csv'
spec = importlib.util.spec_from_file_location('a05_verify', HERE/'verify.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def load(path):
    with path.open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))


def c(text):
    result = Fraction(text)*100
    if result.denominator != 1:
        raise ValueError(text)
    return int(result)


class FinanceAudit(unittest.TestCase):
    def setUp(self):
        self.entries = load(HERE/'results/paired.csv')
        self.printed = {r['calculation']:r for r in load(HERE/'results/printed.csv')}

    def test_against_original_gross_schedule_and_all_cited_lines(self):
        # Annual schedule maxima independent of the pricing JSON or permission flags.
        budget = load(ORIGINAL/'results/budget.csv')
        limits = {}
        for option in ('subscribe','purchase'):
            lines = [r for r in budget if r['option']==option and r['scenario']=='base']
            limits[option] = tuple(max(c(r[a]) for r in lines) for a in ('capital_usd','operating_usd'))
        self.assertEqual(limits, {'subscribe':(500000,3400000),'purchase':(8800000,1200000)})
        sources = {'original':load(ORIGINAL/'results/grid.csv'),'extension':load(EXT)}
        used = set()
        for group in self.entries:
            orig = group['source']=='original'
            for letter,cap,op in [('LL',70000,30000),('LH',70000,35000),
                                   ('HL',90000,30000),('HH',90000,35000)]:
                line = int(group['line_'+letter])
                used.add((group['source'],line))
                r = sources[group['source']][line-2]
                self.assertEqual((int(r['capital_limit' if orig else 'capital']),
                                  int(r['annual_operating_limit' if orig else 'annual'])),(cap,op))
                rate = Fraction(r['conversion_pct'])/100 if orig else Fraction(r['conversion'])
                self.assertEqual(rate,Fraction(group['conversion']))
                p = [Fraction(r[k]) for k in (
                    ('adoption_y1','adoption_y2_to_y5') if orig else ('initial','steady'))]
                self.assertEqual(p,[Fraction(group['purchase_'+f]) for f in ('first','later')])
                self.assertEqual([Fraction(group['subscription_'+f]) for f in ('first','later')],
                                 p if orig else [Fraction(1,2),Fraction(4,5)])
                for k in ('months','downtime'):
                    self.assertEqual(Fraction(group[k]),0 if orig else Fraction(r[k]))
                values = {'manual':0}
                for name,(invoice,operating) in limits.items():
                    if cap*100>=invoice and op*100>=operating:
                        values[name]=c(r[name+('_npv_usd' if orig else '_usd')])
                self.assertEqual(c(group[letter]),max(values.values()))
        self.assertEqual(len(used),552)
        self.assertEqual(len(self.entries),138)

    def test_positive_parts_and_order_independence(self):
        for r in self.entries:
            base,cap,op,both = (c(r[k]) for k in ('LL','HL','LH','HH'))
            self.assertEqual(base,0)
            self.assertEqual(both,max(cap,op))
            self.assertEqual(c(r['overlap']),min(cap,op))
            self.assertEqual(c(r['capital_first'])+c(r['annual_second']),both)
            self.assertEqual(c(r['annual_first'])+c(r['capital_second']),both)
            self.assertEqual(c(r['annual_second']),max(op-cap,0))
            self.assertEqual(c(r['capital_second']),max(cap-op,0))

    def test_counts_and_boundaries(self):
        for tag,n,overlap,high,capital,annual,none in [
            ('original',42,19,7301810,21,0,21),('extension',96,36,6230382,5,43,48)]:
            rows = [r for r in self.entries if r['source']==tag]
            self.assertEqual(len(rows),n)
            values = [c(r['overlap']) for r in rows]
            self.assertEqual((sum(x>0 for x in values),max(values)),(overlap,high))
            self.assertEqual(Counter(r['greater_first_gain'] for r in rows),
                             Counter(capital=capital,annual=annual,neither=none))
        before, after = self.entries[124], self.entries[128]
        self.assertEqual(before['line_LL'],'330')
        self.assertEqual(after['line_LL'],'346')
        controls = tuple(before)[:8]
        self.assertEqual([k for k in controls if before[k]!=after[k]], ['downtime'])
        self.assertEqual(c(before['capital_second']),1224848)
        self.assertEqual(c(after['annual_second']),348196)

    def test_cross_file_common_keys_only(self):
        def path(r):
            return tuple(Fraction(r[k]) for k in list(r)[1:8])
        a,b = [{path(r):r for r in self.entries if r['source']==tag} for tag in ('original','extension')]
        self.assertEqual({k[4] for k in set(a)&set(b)},
                         {Fraction(0),Fraction(35,100),Fraction(55,100),Fraction(75,100)})
        self.assertEqual(len(set(a)&set(b)),4)
        for k in set(a)&set(b):
            for field in ('LL','HL','LH','HH','overlap'):
                self.assertEqual(a[k][field],b[k][field])

    def test_published_financial_arithmetic(self):
        def val(name):
            return Fraction(self.printed[name]['computed'])
        self.assertEqual(val('years_to_table')-5768,-90)
        self.assertEqual(self.printed['years_to_methods']['computed_minus_printed'],'-219')
        self.assertEqual(int(self.printed['years_to_methods']['printed'])-
                         int(self.printed['years_to_abstract']['printed']),129)
        self.assertEqual(val('capital_total'),val('capital_year0')+1632175+1029437)
        self.assertEqual(val('income_expenditure_0_to_3'),-470970-904884-1696241-78857)
        # Recheck from the two later net periods and the annual benefit stream.
        self.assertEqual(val('nominal_balance'),val('income_expenditure_0_to_3')+829168+3315731)
        annual = 1813990
        total = annual*7 + annual//2
        self.assertEqual(val('half_realization'),val('nominal_balance')-Fraction(total,2))
        pct = (1-val('nominal_balance')/total)*100
        self.assertLess(abs(pct-val('nominal_break_even')),Fraction(1,2000000))
        self.assertEqual(val('revised_epr_only')-624,951)

    def test_published_economic_residuals(self):
        def residual(key):
            return int(self.printed[key]['computed_minus_printed'])
        self.assertLessEqual(abs(residual('discounted_gross_sum')),3/2)
        self.assertEqual(34390609-25735336,8655273)
        self.assertEqual(abs(residual('three_deduction_check')),1138843+939715+3209790-(25735336-21386702))
        self.assertGreater(abs(residual('three_deduction_check')),5/2)

    def test_input_completeness(self):
        terms = json.loads((ORIGINAL/'inputs.json').read_text())
        source = load(ORIGINAL/'results/grid.csv')
        with self.assertRaisesRegex(ValueError,'partial group'):
            audit.verify_rows(source[1:],terms)
        with self.assertRaisesRegex(ValueError,'duplicate'):
            audit.verify_rows(source+source[:1],terms)

    def test_hashes_rebuild_and_compare(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            out=Path(tmp)
            audit.build(out)
            self.assertEqual(sorted(p.name for p in out.iterdir()),['paired.csv','printed.csv'])
            for p in out.iterdir():
                self.assertEqual(p.read_bytes(),(HERE/'results'/p.name).read_bytes())


if __name__=='__main__':
    unittest.main()
