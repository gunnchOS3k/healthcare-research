"""Independent arithmetic checks using public summaries and synthetic controls only."""
import calendar
import csv
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'backup_operations' / 'results'
OUT = HERE / 'results'


def read(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def key(r):
    return tuple(r[k] for k in ('unit', 'b_return', 'c_edit_min', 'verifiers', 'order'))


class Reading(unittest.TestCase):
    def test_pubmed_abstract_counts(self):
        table = read(OUT/'counts.csv')
        self.assertEqual([int(r['count']) for r in table], [196,17,155,156])
        self.assertEqual([r['percent'] for r in table], ['96.1','8.3','76.0','76.5'])
        for r in table:
            self.assertEqual(int(r['denominator']),204)
            pct = (D(100) * D(r['count']) / D(204)).quantize(D('0.1'), rounding=ROUND_HALF_UP)
            self.assertEqual(pct, D(r['percent']))

    def test_calendar_alternative_enumeration(self):
        # Whole months. Compute day counts by complete weeks plus individual spills.
        work = total = 0
        for month in range(56):
            first,days = calendar.monthrange(2018 + month//12, 1 + month % 12)
            total += days
            work += days//7 * 5 + sum((first+i)%7 < 5 for i in range(days % 7))
        self.assertEqual((total, work), (1704,1218))
        # Invert each exposure's rate to possible integer counts before pairing.
        def counts(days, rate):
            lo = (D(rate)-D('.0005')) * days
            hi = (D(rate)+D('.0005')) * days
            return {x for x in range(int(lo), int(hi)+1) if lo <= x < hi}
        expected = set()
        for a in range(1,total):
            for x in counts(a,'.142'):
                if 204-x in counts(total-a,'.064'):
                    expected.add((a, x))
        table = read(OUT/'calendar.csv')
        self.assertEqual(expected,{(x,173) for x in range(1216,1223)})
        self.assertEqual(len(table),len(expected))
        for r in table:
            a,b,x,y = [int(r[k]) for k in ('first_days','second_days','first_reports','second_reports')]
            expected.remove((a,x))
            self.assertEqual((a+b,x+y),(1704,204))
            self.assertEqual(int(r['mon_fri']),int(a==work))
            self.assertEqual(Fraction(r['rate_ratio']),Fraction(x,a)/Fraction(y,b))
            self.assertEqual(r['rounded'],str((D(x)/a/(D(y)/b)).quantize(D('.01'),rounding=ROUND_HALF_UP)))
            self.assertEqual(r['ratio_of_printed_rates'],'2.22')
        self.assertEqual([r['rounded'] for r in table if r['mon_fri']=='1'],['2.23'])
        self.assertEqual(D('.142') / D('.064'), D('2.21875'))

    def test_every_schedule_from_original_slot_log(self):
        # Independent oracle uses original logged times + hand-checked eligibility.
        logs={}
        for r in read(OLD/'reconciliation.csv'):
            if r['target_min']=='24':
                logs.setdefault(key(r),[]).append(r)
        schedules = read(OUT/'notices.csv')
        self.assertEqual(len(logs),48)
        self.assertEqual(len(schedules),144)
        self.assertEqual({(key(r),int(r['notice_min'])) for r in schedules},
                         {(k,n) for k in logs for n in (0,4,8)})
        for row in schedules:
            u,b,c,v,o = k = key(row)
            delay = int(row['notice_min'])
            v = int(v)
            self.assertEqual(int(row['target_min']),24)
            self.assertEqual(row['first_review_slots'],''.join(r['slot'] for r in logs[k]))
            self.assertEqual(set(row['first_review_slots']),set('ABCDEF'))
            correct = set('ABE' if u=='West' else 'B')
            if c=='0':
                correct.add('C')
            groups = Counter()
            for rec in logs[k]:
                s=rec['slot']
                t=int(rec['finish'])+delay
                if t>24:
                    groups['unreviewed']+=1
                elif s=='B' and b=='late' and t<8:
                    groups['changed']+=1
                elif s=='C' and c=='6' and t<6:
                    groups['stale_eligible']+=1
                    groups['changed']+=1
                else:
                    groups['eligible' if s in correct else 'exceptions']+=1
            for label in ('eligible','exceptions','unreviewed','changed','stale_eligible'):
                self.assertEqual(int(row[label]), groups[label])
            first=24//v+delay
            pending=groups['unreviewed']+groups['changed']
            self.assertEqual(int(row['current_by_24']),int(pending==0))
            self.assertEqual(int(row['initial_end']),first)
            self.assertEqual(int(row['paid_to_24']),24*v)
            self.assertEqual(int(row['work_to_24']),24-4*groups['unreviewed'])
            self.assertEqual(int(row['additional_work_min']),4*pending)
            self.assertEqual(int(row['unresolved_after_review']),6-len(correct))
            # At most one changed slot in this fixture.
            self.assertLessEqual(groups['changed'], 1)
            self.assertEqual(int(row['checked_end']),28 if groups['changed'] else first)

    def test_pairing_and_early_recheck(self):
        results = read(OUT/'paired.csv')
        self.assertEqual(len(results),4)
        for v in (1,2):
            controls=[r for r in read(OLD/'HG-03.csv') if int(r['verifiers'])==v]
            for cutoff in ('12','24'):
                rows=[r for r in controls if r['target_min']==cutoff]
                self.assertEqual(len(rows),24)
                n=sum(int(r['checked_end'])<=24 for r in rows)
                self.assertEqual(n, 21 if v==1 else (24 if cutoff=='12' else 13))
            for d in (4,8):
                pair,=[r for r in results if int(r['verifiers'])==v and int(r['notice_min'])==d]
                numbers=tuple(int(x) for x in list(pair.values())[2:])
                self.assertEqual(numbers,(24,21,0,0,21,3,1,0,12,d*24) if v==1
                                 else (24,13,24,11,0,11,3,0,44,0))

    def test_other_clocks(self):
        logs=read(HERE.parent/'service_recovery/results/corrections.csv')
        for relief,late in [('front',55),('back',80)]:
            rows=[r for r in logs if (r['shift'],r['downtime_min'],r['priority'],r['relief'])==
                  ('change','30','oldest',relief)]
            self.assertEqual(len(rows),130)
            # Fix the age cohort at the first six arrivals after restart plus outage work.
            rows=[r for r in rows if int(r['minute']) < 60]
            self.assertEqual(len(rows),120)
            self.assertEqual(max(int(r['completed']) for r in rows),70)
            self.assertEqual(sum(int(r['completed'])-int(r['minute'])>30 for r in rows),late)
        days={int(r['day']):int(r['complete']) for r in read(HERE.parent/'retention/results/log.csv')
              if (r['limit'],r['lag'],r['vendor'])==('60','7','V1') and int(r['day'])<=30}
        self.assertEqual(len(days),31)
        self.assertEqual({d for d in days if not days[d]},set(range(16,22)))

    def test_standalone_regeneration(self):
        with TemporaryDirectory(dir=HERE) as temp:
            out=Path(temp)/'replay'
            run([sys.executable,'-B',str(HERE/'audit.py'),'--new',str(out)],check=True,capture_output=True)
            self.assertEqual({p.name:p.read_bytes() for p in out.iterdir()},
                             {p.name:p.read_bytes() for p in OUT.iterdir()})


if __name__=='__main__':
    unittest.main()
