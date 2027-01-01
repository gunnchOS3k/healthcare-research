"""Independent finite count checks. No records, fitted models or web access."""
import csv
from fractions import Fraction
from itertools import combinations,product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import audit_counts as core

HERE=Path(__file__).resolve().parent


def table(name):
    with (HERE/'results'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class Independent(unittest.TestCase):
    def test_rounding_inversion(self):
        # Independently check nearest hundredth on every available count.
        for label,values,bounds in [('forest',(30,94,75),(193,202)),('GEE',(12,96,70),(93,102))]:
            choices=[]
            for target,n in zip(values,(455,1040,1495)):
                self.assertFalse(any(abs(200*i-2*n*target)==n for i in range(n+1)))
                choices.append({i for i in range(n+1) if round(Fraction(100*i,n))==target})
            pairs={(x,y) for x in choices[0] for y in choices[1] if x+y in choices[2]}
            outputs=[r for r in table('rounded') if r['model']==label]
            self.assertEqual(pairs,{(int(r['tp']),int(r['tn'])) for r in outputs})
            self.assertEqual(len(outputs),22)
            self.assertEqual({x+1040-y for x,y in pairs},set(range(bounds[0],bounds[1]+1)))

    def test_allocation_by_truth(self):
        # Split both forest-positive columns directly by truth, checking all 8 counts.
        by_tp={}
        for u,v in product(range(66),range(118)):
            gee_pos=(u,65-u,53-u,44-(65-u))
            gee_neg=(v,117-v,402-v,996-(117-v))
            if min(gee_pos+gee_neg)<0:
                continue
            self.assertEqual(gee_pos[2]+gee_pos[3],32)
            self.assertEqual(gee_neg[2]+gee_neg[3],1281)
            by_tp.setdefault(u+v,set()).add(u)
        self.assertEqual(set(by_tp),set(range(21,171)))
        for r in table('forest'):
            tp=int(r['table6_tp'])
            self.assertEqual(by_tp[tp],set(range(int(r['gee1_tp_low']),int(r['gee1_tp_high'])+1)))
            self.assertEqual(int(r['forest_correct']),858+2*tp)

    def test_small_sets(self):
        for n in range(7):
            for a,b in product(range(n+1),repeat=2):
                actual={len(set(range(a)) ^ set(s)) for s in combinations(range(n),b)}
                lo,hi=core.difference(n,a,b)
                self.assertEqual(actual,set(range(lo,hi+1,2)))

    def test_flips_from_counts_removed_and_added(self):
        # If b is removed and a added then b-a=16 and b+a is the count changed.
        # Consider all ways of removing TP (others come from FP) and adding TP
        # (others come from TN). There are 319 FN and 978 TN, exceeding all additions.
        by_count={}
        for added in range(183):
            removed=16+added
            valid=set()
            for tp_removed in range(max(0,removed-62),min(136,removed)+1):
                for tp_added in range(added+1):
                    tp=136-tp_removed+tp_added
                    if 21<=tp<=170:
                        valid.add(tp)
            if valid:
                by_count[removed+added]=valid
        out=table('changes')
        self.assertEqual({int(r['changed']) for r in out},set(by_count))
        for r in out:
            feasible=by_count[int(r['changed'])]
            self.assertEqual(feasible,set(range(int(r['tp_min']),int(r['tp_max'])+1)))
            scores=[tp+1040-(182-tp) for tp in feasible]
            self.assertEqual((min(scores),max(scores)),(int(r['correct_min']),int(r['correct_max'])))
            self.assertNotIn(1049,scores)
            self.assertEqual(int(r['lower_possible']),int(min(scores)<1049))
        self.assertEqual(min(int(r['changed']) for r in out if r['lower_possible']=='1'),66)

    def test_66_changes_witness(self):
        # In the four GEE × truth cells, split positive forest counts in two versions.
        # Cell order GEE+ missing, GEE+ present, GEE− missing, GEE− present.
        cell_sizes=(53,44,402,996)
        earlier=(40,25,96,37)
        later=(40,25,55,62)
        for before,after,n in zip(earlier,later,cell_sizes):
            self.assertTrue(0<=min(before,after)<=max(before,after)<=n)
        self.assertEqual((sum(earlier[::2]),sum(earlier[1::2])),(136,62))
        self.assertEqual((sum(later[:2]),sum(later[2:])),(65,117))
        self.assertEqual(sum(abs(i-j) for i,j in zip(earlier,later)),66)
        self.assertEqual(sum(later[::2])+1040-sum(later[1::2]),1048)

    def test_all_logit_rounding_corners(self):
        for row in table('logits'):
            job,night=int(row['job']),int(row['night'])
            extremes=[a+night*b+job*c for a,b,c in product(
                (-37093,-37091),(5107,5109),(13341,13343))]
            self.assertEqual(Fraction(min(extremes),20000),Fraction(row['lower']))
            self.assertEqual(Fraction(max(extremes),20000),Fraction(row['upper']))
            self.assertTrue(all((x>0)==(job==1 and night==5) for x in extremes))
        self.assertEqual(sum(r['half_rule']=='positive' for r in table('logits')),1)

    def test_site_crossfoot_and_endpoints(self):
        by_day=[22+32+32+35+49,25+26+25+21+44,20+21+24+32+47]
        by_children=[34+89+35+11,65+45+26+7,56+54+33]
        self.assertEqual(sum(by_day),sum(by_children))
        self.assertEqual([int(r['delta']) for r in table('site_totals')],[a-b for a,b in zip(by_children,by_day)])
        # Two changes of site labels are sufficient under the stated counting model.
        self.assertEqual([by_children[0]+1,by_children[1]-2,by_children[2]+1],by_day)
        self.assertEqual(sum(abs(x-y) for x,y in zip(by_day,by_children)),4)
        self.assertNotIn(66,[67,68])
        self.assertIn(141,[140,141])
        self.assertEqual([x['possible_by_addition'] for x in table('cohorts')],['0','1'])

    def test_fail_closed(self):
        for n,a,b in [(1,2,0),(0,-1,0),(1,1,2)]:
            with self.assertRaises(ValueError):
                core.interval(n,a,b)
        counts=core.counts()
        with self.assertRaises(ValueError):
            core.crossfoot(counts,core.rows(HERE/'sites.csv')[:-1])
        counts['Table6']['gee1_rf0']-=1
        with self.assertRaises(ValueError):
            core.margins(counts)

    def test_bytes(self):
        with TemporaryDirectory(dir=HERE) as d:
            sizes=core.export(Path(d))
            self.assertEqual(sizes,{'rounded':44,'changes':183,'forest':150,'logits':10,
                                    'cohorts':2,'site_totals':3})
            for name in sizes:
                file=name+'.csv'
                self.assertEqual((Path(d)/file).read_bytes(),(HERE/'results'/file).read_bytes())


if __name__=='__main__':
    unittest.main()
