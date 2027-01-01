"""Checks using HI-03 generator algebra, printed counts and independent control totals."""
import csv
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parent


def read(path):
    with (ROOT/path).open(newline='') as f:
        return list(csv.DictReader(f))


def result(name):
    return read('results/'+name+'.csv')


def selected(name,**options):
    rows=[r for r in result(name) if all(r[k]==str(x) for k,x in options.items())]
    if len(rows)!=1:
        raise ValueError('expected one row')
    return rows[0]


class Missing(unittest.TestCase):
    def test_published_margins_and_possible_intersections(self):
        missing=sum((22,25,20,32,26,21,32,25,24,35,21,32,49,44,47))
        self.assertEqual(455,missing)
        whole,partial=result('denominators')
        self.assertEqual(int(whole['missing']),missing)
        self.assertEqual((int(partial['missing']),int(partial['nights'])),(missing-5*(1+8+28),262*5))
        forest,gee=result('classification')
        self.assertEqual(int(forest['predicted_missing']),1495-978-319)
        self.assertEqual(int(forest['comparison_missing']),1495-1281-32)
        self.assertEqual(int(gee['predicted_missing']),53+44)
        self.assertEqual(forest['missing_sensitivity_pct'],f'{100*136/455:.6f}')
        # If marginals and 1346 agreements hold, total shared positives = (198+97-149)/2.
        intersection=(198+97-(1495-1346))//2
        rows=result('overlaps')
        self.assertEqual(len(rows),25)
        self.assertEqual({int(x['shared_on_missing']) for x in rows},set(range(intersection-44,54)))
        for x in rows:
            self.assertEqual(int(x['both']),intersection)
            self.assertEqual(int(x['shared_on_present'])+int(x['shared_on_missing']),intersection)
            self.assertEqual(x['matrix_matches_printed'],'0')

    def test_generator_based_windows(self):
        # Reconstruct from the clean generator's decimal progression. Derive deletion error
        # directly from the removed sum rather than rotating, converting or averaging retained rows.
        rows=result('windows')
        self.assertEqual(len(rows),3792)
        seen=set()
        for r in rows:
            d='ABCD'.index(r['device'])
            m,n,start=map(int,(r['minute'],r['lost'],r['start']))
            key=(r['layout'],d,m,n,start,r['block'])
            self.assertNotIn(key,seen)
            seen.add(key)
            shift=5 if r['layout']=='offset' else 0
            first=start if r['layout']=='original' else 0 if r['block']=='low' else 10-n
            base=50+10*d+m
            full=Fraction(9*base+900,100)+shift
            erased=sum((base+20*j if j else 0)+10*shift for j in range(first,first+n))
            error=(n*full-Fraction(erased,10))/(10-n)
            self.assertAlmostEqual(float(r['full_mean_deg_s']),float(full),places=7)
            self.assertAlmostEqual(float(r['signed_error_deg_s']),float(error),places=7)
            self.assertAlmostEqual(float(r['visible_mean_deg_s']),float(full+error),places=7)
            self.assertEqual(int(r['strict8']),int(not (d==1 and m%2==0 or d==2 and m%3==0)))
            self.assertEqual(int(r['value_zero']),int(shift==0 and first!=0))
            self.assertEqual(int(r['slot_zero']),int(start!=0))

    def test_every_release_decision_and_strict_error_boundary(self):
        from collections import defaultdict
        views=defaultdict(list)
        for row in result('windows'):
            views[row['layout'],row['lost'],row['block']].append(row)
        for r in result('summary'):
            key=(r['layout'],r['lost'],r['block'])
            fp=fn=0
            for v in views[key]:
                # Rebuild exact candidate mean from the displayed source grid and dropped values.
                n=int(r['lost'])
                start=int(v['start']) if r['layout']=='original' else (10-n if r['block']=='high' else 0)
                base=50+10*'ABCD'.index(v['device'])+int(v['minute'])
                values=[0]+[base+20*i for i in range(1,10)]
                dropped=sum(values[start:start+n])
                error_num=abs(10*dropped-n*sum(values))
                bad=error_num>Decimal(r['tolerance_deg_s'])*100*(10-n)
                fp+=bad and v[r['rule']]=='1'
                fn+=not bad and v[r['rule']]=='0'
            self.assertEqual((fp,fn),(int(r['false_release']),int(r['false_hold'])))

    def test_source_anchors_and_definitions(self):
        for block,avg,delta in [('low','16.10000000','2.51000000'),('high','11.46250000','-2.12750000')]:
            r=selected('windows',layout='original',device='A',minute=1,block=block,lost=2)
            self.assertEqual((r['full_mean_deg_s'],r['visible_mean_deg_s'],r['signed_error_deg_s']),
                             ('13.59000000',avg,delta))
        a=selected('summary',layout='original',lost=2,tolerance_deg_s=2.5,rule='reconcile8',block='low')
        self.assertEqual((a['false_release'],a['false_hold_pct_of_usable']),('48',''))
        b=selected('summary',layout='matched',lost=2,tolerance_deg_s=2.5,rule='slot_zero',block='high')
        self.assertEqual((b['false_hold'],b['false_release_pct_of_unusable']),('48',''))
        c=selected('summary',layout='offset',lost=2,tolerance_deg_s=2.5,rule='value_zero',block='high')
        self.assertEqual((c['false_hold'],c['wrong_pct_of_releases']),('240',''))
        d=selected('paired',layout='matched',lost=2,tolerance_deg_s=2.5,rule='slot_zero')
        self.assertEqual((d['high_only_eligible'],d['unchanged_decision_despite_different_truth']),('240','240'))

    def test_all_denominators(self):
        rows=result('summary')
        self.assertEqual(len(rows),336)
        for r in rows:
            total,good,released,ok,fp,fn,tn=map(int,(r[k] for k in ('windows','usable','released',
                'correct_release','false_release','false_hold','correct_hold')))
            self.assertEqual((total,good,released),(ok+fp+fn+tn,ok+fn,ok+fp))
            for label,num,den in (('false_release_pct_of_unusable',fp,total-good),
                                  ('false_hold_pct_of_usable',fn,good),('wrong_pct_of_releases',fp,released),
                                  ('hold_pct',total-released,total),('release_pct',released,total)):
                self.assertEqual(r[label],f'{100*Decimal(num)/den:.6f}' if den else '')

    def test_historical_controls_and_byte_rebuild(self):
        quality=read('../../../projects/HI-03/results/quality.csv')
        clean=[x for x in quality if x['scenario']=='clean' and x['minimum']=='8']
        self.assertEqual([int(r['released']) for r in clean],[48,38,48])
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            target=Path(folder)/'new'
            subprocess.run([sys.executable,'-B',str(ROOT/'replay.py'),str(target)],check=True,capture_output=True)
            def image(p):
                return {x.name:x.read_bytes() for x in p.glob('*.csv')}
            self.assertEqual(image(target),image(ROOT/'results'))


if __name__=='__main__':
    unittest.main()
