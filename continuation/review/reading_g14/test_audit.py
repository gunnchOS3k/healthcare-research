"""Alternative calculations on frozen source rows and the regenerated artifacts."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import product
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


def identifier(row):
    return tuple(row[k] for k in ('source','destination','second','weeks','relief_h','transfer_train_h'))


class Evidence(unittest.TestCase):
    def test_printed_ratios(self):
        entries=result('lead_rates')
        for r,c,t,s in zip(entries,(49373,40689),(295,351),(154,110)):
            self.assertAlmostEqual(float(r['per_year']),100*c/t,places=5)
            self.assertEqual(r['compatible'],'1')
            self.assertGreater(100*(s-0.5)/(t+0.5),int(r['reported_pct'])+0.5)
            self.assertEqual(r['compatible_pct'],'0')
        average=result('decomposition')[2]
        numerator=(49373-40689)*(50/295+50/351)
        denominator=(49373+40689)*(50/295-50/351)
        self.assertAlmostEqual(float(average['total_cost_component']),numerator,places=5)
        self.assertAlmostEqual(float(average['time_component']),denominator,places=5)
        self.assertAlmostEqual(float(average['gap_per_year']),numerator+denominator,places=5)
        self.assertEqual(16736-11592,round(numerator+denominator))

    def test_mathisen_cohort_and_occupational_denominators(self):
        # Table 1. Sum the seven occupational rows as a second check of the total.
        self.assertEqual(sum([2154,8768,5507,587,2647,292,4430]),24385)
        self.assertEqual(sum([315,943,507,73,215,26,473]),2552)
        self.assertEqual(format(255200/24385,'.2f'),'10.47')
        self.assertEqual(format(94300/8768,'.2f'),'10.76')

    def test_exposure_all_timing_corners(self):
        # Independently assign the first or last exit day to each of the four cells.
        margins=[(100,10),(400,36),(400,16),(100,3)]
        bounds=defaultdict(list)
        for days in product((1,90),repeat=4):
            time=[90*n-(90-d)*e for (n,e),d in zip(margins,days)]
            rates=[F(m[1]*1000,t) for m,t in zip(margins,time)]
            north,south=rates[1]-rates[0],rates[3]-rates[2]
            bounds['North'].append(north)
            bounds['South'].append(south)
            bounds['50:50'].append((north+south)/2)
            bounds['Pooled'].append(F(39000,time[1]+time[3])-F(26000,time[0]+time[2]))
        obs=result('exposure')
        self.assertEqual(len(obs),4)
        for r in obs:
            lo,hi=min(bounds[r['population']]),max(bounds[r['population']])
            self.assertAlmostEqual(float(lo),float(r['minimum_per_1000_days']),places=5)
            self.assertAlmostEqual(float(hi),float(r['maximum_per_1000_days']),places=5)

    def test_thresholds_using_vacancy_counts(self):
        # Ignore both stored dollar totals and reported weekly agency hours.
        # Infer contract work from simultaneous post IDs. Reprice every candidate minimum.
        calendars=defaultdict(list)
        for r in read('../retention_overlap/results/calendar.csv'):
            if int(r['week'])>52:
                continue
            assigned=40*len(r['agency_posts'])
            fixed=500*len(r['internal_posts'])+int(r['training_usd'])+int(r['recruitment_usd'])
            calendars[identifier(r),r['policy']].append((assigned,fixed))
        thresholds=result('thresholds')
        self.assertEqual(len(thresholds),1008)
        total=0
        for row in thresholds:
            cap=int(row['cap_h'])
            a=calendars[identifier(row),'baseline']
            b=calendars[identifier(row),row['policy']]
            self.assertEqual((len(a),len(b)),(52,52))
            eligible=True
            for arm,col in ((a,'base_short_h'),(b,'plan_short_h')):
                deficit=sum(max(0,h-cap) for h,_ in arm)
                self.assertEqual(int(row[col]),deficit)
                if deficit:
                    eligible=False
            self.assertEqual(int(row['comparable']),int(eligible))
            if not eligible:
                self.assertEqual((row['first_shortfall_h'],row['last_sufficient_h'],row['floors_tested']),('','','0'))
                continue
            yes,no=[],[]
            for m in range(cap+1):
                value=sum(x-y+30*(max(h,m)-max(k,m)) for (h,x),(k,y) in zip(a,b))
                (yes if value>=int(row['price_usd']) else no).append(m)
                total+=1
            self.assertEqual(row['last_sufficient_h'],str(max(yes,default='')))
            self.assertEqual(row['first_shortfall_h'],str(min(no,default='')))
            self.assertEqual(row['regained'],'0')
        self.assertEqual(total,51156)

    def test_six_week_cash_and_joint_feasibility(self):
        cases=result('main')
        self.assertEqual(len(cases),366)
        # Baseline weeks 4,5,6,7,8,9 use agency hours. Two weeks require 80.
        # Stay/reuse have two agency weeks. Restart has four.
        for r in cases:
            if r['cap_h']=='40':
                self.assertEqual((r['base_short_h'],r['plan_short_h'],r['net_usd']),('80','0',''))
                continue
            a=int(r['minimum_h'])
            before=4600 if r['policy']=='stay' else 2800 if r['policy']=='reuse' else -2800
            extra_weeks=2 if r['policy']=='restart' else 4
            net=before-30*(extra_weeks*min(a,40)+2*max(a-40,0))
            self.assertEqual(net,int(r['net_usd']))
            self.assertEqual(320,int(r['base_served_h']))
            self.assertEqual(int(r['base_paid_h']),int(r['base_idle_h'])+320)
        rows=result('terms')
        self.assertEqual(len(rows),3528)
        for m,n in [('0',217),('20',174),('40',106),('80',53)]:
            self.assertEqual(sum(r['covers_price']=='1' and r['cap_h']=='80'
                                 and r['minimum_h']==m for r in rows),n)

    def test_regeneration(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            path=Path(temp)/'fresh'
            subprocess.run([sys.executable,'-B',str(ROOT/'replay.py'),str(path)],check=True,capture_output=True)
            def snapshot(p):
                return {f.name:f.read_bytes() for f in p.glob('*.csv')}
            self.assertEqual(snapshot(ROOT/'results'),snapshot(path))


if __name__=='__main__':
    unittest.main()
