"""Source alignment, conservative bounds and local control checks, all offline."""
from decimal import Decimal
from fractions import Fraction
import json
import unittest
import verify_errata as audit


class ErrataTests(unittest.TestCase):
    def setUp(self):
        self.rows=audit.read(audit.HERE/'notices.csv')
        self.x=json.loads((audit.HERE/'source_cells.json').read_text())
        self.results={(k,item):value for k,item,value,unit in audit.calculate(self.x)}

    def test_coverage_and_bytes(self):
        count,body=audit.render()
        self.assertEqual(count,143)
        self.assertEqual(body.encode(),(audit.HERE/'arithmetic.csv').read_bytes())
        self.assertEqual(len(self.results),17)
        self.assertEqual([r['original_pmid'] for r in self.rows if r['notice_body']=='inspected'],['42082412'])
        self.assertEqual([r['notice_doi'] for r in self.rows],
                         ['10.1016/j.annemergmed.2007.09.019','10.1055/a-2919-2878',
                          '10.1016/j.ajic.2012.07.005','10.1503/cmaj.260830'])

    def test_reject_comment_reversal_or_uninspected_release(self):
        for n,field,value in [(0,'notice_pmid','18206557'),(1,'notice_pmid','41713854'),
                              (2,'notice_body','inspected'),(3,'route','reference'),(3,'project','HA-01')]:
            altered=[dict(row) for row in self.rows]
            altered[n][field]=value
            with self.assertRaises(ValueError):
                audit.check_paths(altered)
        with self.assertRaises(ValueError):
            audit.check_paths(self.rows[:-1])

    def test_grid_in_minutes(self):
        # At most 2,465 sampled instants at which diversion could be active.
        # A single contiguous interval covering k instants spans at most (k+1) spacings.
        max_minutes=(56*24*6-5599+37)*10
        min_minutes=Decimal('11.65')*60*37
        self.assertEqual(max_minutes,25020)
        self.assertEqual(min_minutes-max_minutes,843)
        self.assertEqual(Decimal(self.results['A02','minimum_incompatibility'])*60,843)
        self.assertEqual(self.results['A02','observed_diversion'],'29.5546')
        self.assertEqual(self.results['A02','missing'],'116')

    def test_outcome_by_dimension(self):
        text=self.x['G11']
        self.assertEqual(text['english']['litres'][1:],text['german']['kilograms'][1:])
        self.assertEqual(text['english']['kilograms'][1:],text['german']['litres'][1:])
        for dim in ('kilograms','litres'):
            self.assertEqual(text['english'][dim][0],text['german'][dim][0])
            self.assertEqual(self.results['G11',dim+'_z_p_pair_equal'],'0')

    def test_sum_of_projected_costs(self):
        self.assertEqual(self.results['G14','events'],'6239')
        self.assertEqual(self.results['G14','low_usd'],'27756353')
        self.assertEqual(self.results['G14','high_usd'],'69075204')
        self.assertEqual(self.results['G14','high_minus_abstract'],'1075204')
        self.assertEqual(round(int(self.results['G14','high_usd'])/1_000_000),69)

    def test_repository_denominator(self):
        self.assertEqual(self.x['G18']['NB_HDR'],dict(all_medications='yes',specialist='no',primary_care='no'))
        self.assertEqual(self.results['G18','current_columns'],'7')
        self.assertEqual(Fraction(self.results['G18','yes_among_explicit']),Fraction(3,5))
        self.assertEqual(Fraction(self.results['G18','sensitivity_omit_NB']),Fraction(2,4))
        self.assertNotEqual(Fraction(self.results['G18','yes_among_explicit']),Fraction(3,7))

    def test_private_source_boundaries(self):
        def rows(k,table,*numbers):
            records=audit.read(audit.REVIEW/f'reading_{k}'/table)
            return [records[i-2] for i in numbers]
        baseline,opening=rows('a02','scores.csv',13,18)
        self.assertEqual((baseline['rule'],opening['rule'],opening['regime']),('fixed','both','usual_short'))
        self.assertEqual(round(float(opening['mean_min'])-float(baseline['mean_min']),3),-.263)
        self.assertEqual(round(float(opening['change_over_60_pp']),3),.214)
        low,high=rows('g11','results/comparison.csv',134,158)
        self.assertTrue(all(r['cap_usd']=='11500' and r['annual_lots']=='97' for r in (low,high)))
        self.assertEqual(int(high['peak_local_g'])-int(low['peak_local_g']),15850)
        flat,weekly=rows('g14','results/main.csv',43,83)
        for r,h,net in [(flat,'0',4600),(weekly,'40',-200)]:
            self.assertEqual((r['policy'],r['cap_h'],r['minimum_h']),('stay','80',h))
            self.assertEqual(int(r['base_usd'])-int(r['plan_usd'])-int(r['price_usd']),net)
        phys,mapped=rows('g18','schedules.csv',93,94)
        self.assertEqual((phys['rule'],mapped['rule']),('physical','mapped'))
        self.assertEqual((phys['failed'],mapped['failed']),('1','0'))
        self.assertEqual(int(mapped['wait'])-int(phys['wait']),3)


if __name__=='__main__':
    unittest.main()
