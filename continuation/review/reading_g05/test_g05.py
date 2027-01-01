"""Independent arithmetic, clock replay and threshold checks for the private G05 reading."""
import csv
import importlib.util
import itertools
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('g05_reading',HERE/'compare.py')
model=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(model)

def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def samples():
    paths={'original':HERE.parents[2]/'projects'/'OR-01'/'cases.csv',
           'new':HERE.parent/'room_frontier'/'results'/'new_cases.csv'}
    out={}
    for s,p in paths.items():
        out[s]=[]
        for _,cases in itertools.groupby(rows(p),lambda x:x['day']):
            out[s].append([(int(x['procedure_min']),int(x['recovery_min'])) for x in cases])
    return out

def audit_day(day,beds,b,method):
    # Occupied-minute grid instead of next release times. A free place never
    # becomes occupied again by an earlier procedure after its recovery ends.
    used=[0]*1500
    free=late=cut=wait=block=moved=required=inside=outside=skip=0
    for j,(p,r) in enumerate(day):
        appt=80*j+b*j
        t=max(free,appt)
        if t>410:
            cut+=1
        elif t-appt>45:
            late+=1
        else:
            wait+=t-appt
            moved+=b*j
            t+=p
            left=r
            required+=r
            while left and used[t]==beds:
                t+=1
                block+=1
                if method=='immediate':
                    left-=1
                    inside+=1
            free=t+10
            if not left:
                skip+=1
            for m in range(t,t+left):
                used[m]+=1
                outside+=1
    assert max(used)<=beds
    return (len(day),len(day)-late-cut,late,cut,late+cut,max(free-480,0),block,wait,moved,
            wait+moved,required,inside,outside,skip)

def check_score(days,lag,b):
    # One bed. Track the recovery load outstanding after each procedure.
    score=extra=0
    for day in days:
        free=bed=0
        for j,(p,r) in enumerate(day):
            appointment=(80+b)*j
            t=max(free,appointment)
            if t>min(410,appointment+45):
                score+=240
                continue
            score+=t-appointment
            extra+=b*j
            end=t+p
            room_hold=max(bed-end,0)
            residual=max(0,r-max(room_hold-lag,0))
            if residual:
                free=end+room_hold+10
                bed=free-10+residual
            else:
                free=end+lag+r+10
        score+=4*max(0,free-480)
    return score,score+extra

class G05Tests(unittest.TestCase):
    def test_wang_problem_one(self):
        # Round the scaled rational value to nearest hundredth with ties up.
        display=lambda n,d: (2*n*10000+d)//(2*d)
        expected=[(3330,4800,6938),(2612,4800,5442),(718,4800,1496),(718,3330,2156),(718,24000,299)]
        saved=rows(HERE/'results'/'arithmetic.csv')
        self.assertEqual(len(saved),len(expected))
        for (n,d,printed),r in zip(expected,saved):
            self.assertEqual(display(n,d),printed)
            self.assertEqual((int(r['numerator']),int(r['denominator'])),(n,d))
            self.assertEqual(Fraction(r['computed'])*100,printed)
        self.assertEqual([h for h in (5,10) if display(3330,h*2*480)==6938],[5])

    def test_wang_problem_ten_no_common_denominator(self):
        # Printed idle minutes increase while the printed rates decline.
        # No proposed edit is applied. Even allowing rounding, denominators are disjoint.
        lo=lambda m,rate:Fraction(20000*m,2*rate+1)
        hi=lambda m,rate:Fraction(20000*m,2*rate-1)
        self.assertLess(hi(155,804),lo(1351,92))
        checked=rows(HERE/'results'/'problem10.csv')
        self.assertEqual(len(checked),8)
        matched,=[r for r in checked if r['matches_display']=='1']
        self.assertEqual((matched['reading'],matched['capacity']),('test_idle_swap','16800'))
        for r in checked:
            cap=int(r['days'])*int(r['rooms'])*480
            a,b=(155,1351) if r['reading']=='as_displayed' else (1351,155)
            for col,val,div in [('baseline_pct',a,1),('overflow_pct',b,1),
                                ('change_pp',a-b,1),('per_bed_pp',a-b,8)]:
                self.assertLessEqual(abs(Fraction(val*100,cap*div)-Fraction(r[col])),Fraction(1,200))

    def test_independent_occupancy(self):
        all_days=samples()
        rows_out=rows(HERE/'results'/'endpoints.csv')
        self.assertEqual(len({tuple(list(r.values())[:5]) for r in rows_out}),144)
        for r in rows_out:
            values=[]
            for day in all_days[r['sample']]:
                if r['pairing']=='rotated':
                    day=list(zip([p for p,_ in day],[q for _,q in day[1:]+day[:1]]))
                values.append(audit_day(day,int(r['beds']),int(r['buffer']),r['method']))
            self.assertEqual(tuple(map(sum,zip(*values))),tuple(map(int,list(r.values())[5:])))
        for d in rows(HERE/'results'/'decisions.csv'):
            relevant=[r for r in rows_out if all(d[k]==r[k] for k in ('sample','pairing','beds','method'))]
            val=lambda r:4*int(r['overtime'])+240*int(r['cancelled'])+int(r[d['clock']])
            low=min(map(val,relevant))
            self.assertEqual(low,int(d['quarter_points']))
            self.assertEqual('+'.join(r['buffer'] for r in relevant if val(r)==low),d['winners'])

    def test_every_lag_and_margin(self):
        saved=rows(HERE/'results'/'sweep.csv')
        for sample,days in samples().items():
            for k in range(186):
                choice,=[r for r in saved if r['sample']==sample and int(r['first_min'])<=k<=int(r['last_min'])]
                scores={b:check_score(days,k,b) for b in range(0,26,5)}
                for i,clock in enumerate(('delay','displacement')):
                    best=min(v[i] for v in scores.values())
                    self.assertEqual(choice[clock],'+'.join(str(b) for b,v in scores.items() if v[i]==best))
                if sample=='original' and k in (12,30):
                    self.assertEqual(scores[15][0]-scores[20][0],{12:58,30:8}[k])

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as d:
            model.build(Path(d))
            pairs=lambda p:{f.name:f.read_bytes() for f in p.iterdir()}
            self.assertEqual(pairs(Path(d)),pairs(HERE/'results'))

if __name__=='__main__':
    unittest.main()
