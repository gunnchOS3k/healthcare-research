"""Independent evaluation from archived ledgers, visible records and complete integer lag grid."""
import csv,importlib.util,unittest
from collections import Counter,defaultdict
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
def read(path):
    with (ROOT/path).open(newline='') as f:
        return list(csv.DictReader(f))
def table(name):
    return read('results/'+name+'.csv')
def batch(r):
    return tuple(r[k] for k in ('review','E_owner','backup_limit','order'))
def key(r):
    return batch(r)+(r['tie'],r['rule'])
spec=importlib.util.spec_from_file_location('private_g16',ROOT/'run_g16.py')
model=importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)

class G16Tests(unittest.TestCase):
    def test_independent_choices_all_lags_and_sizes(self):
        events=defaultdict(lambda:defaultdict(list))
        for r in read('../directory_referral/results/dispatch.csv'):
            events[batch(r)][r['case']].append(r)
        unresolved={batch(r):set(r['waiting_ids'].split())
              for r in read('../directory_referral/results/comparison.csv') if r['deadline']=='480'}
        self.assertEqual(len(unresolved),80)
        codes=['Q'+str(i) for i in range(1,11)]
        # Separately transcribed primary requests with unit age above 30:
        # B (Q2,Q10) and D (Q4). E has no primary age warning.
        stale={'none':{'Q2','Q4','Q10'},'B':{'Q4'},'D':{'Q2','Q10'},
               'B+D':set(),'D_failed':{'Q2','Q4','Q10'}}
        summaries={key(r):r for r in table('stress')}
        original={key(r):r for r in table('comparison')}
        self.assertEqual(len(original),480)
        seen=defaultdict(list)
        ticks=0
        for r in table('intervals'):
            k=key(r)
            open_cases=unresolved[batch(r)]
            selected=r['picked'].split()
            self.assertEqual(int(r['lag']),len(seen[k]))
            if r['lag']=='0':
                c=original.pop(k)
                self.assertEqual({f:r[f] for f in c},c)
            for lag in range(int(r['lag']),int(r['through'])+1):
                ids=codes if r['tie']=='ascending' else codes[::-1]
                priority=[]
                remaining=[]
                for case in ids:
                    visible=[x for x in events[batch(r)][case] if int(x['sent'])<=120]
                    latest=visible[-1] if visible else None
                    arrived=latest and int(latest['received'])<=120-lag
                    if arrived and latest['owner']:
                        continue
                    tagged=((k[-1]=='stale' and case in stale[k[0]]) or
                           (k[-1]=='handoff' and arrived and latest['reply']=='yes'))
                    (priority if tagged else remaining).append(case)
                rank=priority+remaining
                self.assertEqual(r['ranking'].split(),rank)
                self.assertEqual(rank[:2],selected)
                curve=[len(set(rank[:i])&open_cases) for i in range(11)]
                self.assertEqual(curve,list(map(int,r['captured_by_places'].split())))
                n=len(open_cases)
                self.assertEqual((n,curve[2],n-curve[2],len(selected)-curve[2],min(n,2),curve.index(n)),
                    tuple(int(r[x]) for x in ['open_at_deadline','captured','missed','reserved_on_named',
                                                 'hindsight_max','min_places_all']))
                seen[k].append((curve[2],curve.index(n)))
                ticks+=11
        self.assertEqual(ticks,638880)
        self.assertFalse(original)
        for k,items in seen.items():
            self.assertEqual(len(items),121)
            hits,need=zip(*items)
            first=next((str(i) for i,v in enumerate(hits) if v!=hits[0]),'none')
            s=summaries.pop(k)
            self.assertEqual(first,s['first_change'])
            self.assertEqual((hits[0],min(hits),max(hits),max(need)),tuple(int(s[x])
                  for x in ['initial_captured','worst_captured','best_captured','max_places_all']))
        self.assertFalse(summaries)

    def test_information_barrier(self):
        units,cases=model.get_inputs()
        for key in [model.PRIMARY,('D',0,5,'ascending'),('B+D',1,10,'descending')]:
            events,_=model.replay(units,cases,key)
            for lag in (0,5,6,55,56,65,66,120):
                baseline=model.visible(cases,units,key[0],events,lag)
                redacted=[]
                for e in events:
                    if e['sent']<=120:
                        v=e.copy()
                        if v['received']+lag>120:
                            v.pop('reply')
                            v.pop('owner')
                            v['received']=10**6
                        redacted.append(v)
                self.assertEqual(baseline,model.visible(cases,units,key[0],redacted,lag))
        # Deadline includes equality. A one-minute difference changes status but never service.
        self.assertEqual(model.status(['Q1','Q2'],[dict(case='Q1',owner='X',received=480),
                 dict(case='Q2',owner='Y',received=481)],480),{'Q1':'named','Q2':'late'})

    def test_primary_and_posting(self):
        rows=table('example')
        selected=defaultdict(set)
        for r in rows:
            self.assertEqual(r['actual_service'],'unknown')
            if r['reserved']=='1':
                selected[r['rule']].add(r['case'])
        self.assertEqual(selected,{'queue':{'Q2','Q3'},'handoff':{'Q3','Q4'},'stale':{'Q2','Q4'}})
        self.assertEqual(Counter(r['actual_480'] for r in rows if r['rule']=='queue'),
                         Counter(named=5,no_name=3,late=1,unsent=1))
        cases={(r['review'],lag):r['picked'] for r in table('intervals')
               if key(r)[1:]==('0','5','ascending','ascending','handoff')
               for lag in range(int(r['lag']),1+int(r['through']))}
        self.assertEqual([cases['D',k] for k in (5,6)],['Q3 Q7','Q3 Q2'])
        self.assertEqual([cases['none',k] for k in (55,56,65,66)],['Q3 Q4','Q3 Q1','Q3 Q1','Q1 Q2'])

    def test_matched_wins(self):
        groups=defaultdict(dict)
        for r in table('comparison'):
            groups[key(r)[:-1]][r['rule']]=int(r['captured'])
        self.assertEqual(len(groups),160)
        for role,counts in [('0',(30,48,2)),('1',(0,60,20))]:
            diffs=[r['handoff']-r['stale'] for k,r in groups.items() if k[1]==role]
            self.assertEqual((sum(d>0 for d in diffs),sum(d==0 for d in diffs),sum(d<0 for d in diffs)),counts)

    def test_cohort_rounding(self):
        a,b,c,d=table('cohort')
        self.assertEqual(int(b['compatible_count']),74-53-9-3-1)
        for row,den,pct in [(a,74,'71.6'),(c,35,'55.8'),(d,43,'55.8')]:
            values=[str(i) for i in range(den+1)
                 if (Decimal(i*100)/den).quantize(Decimal('.1'),rounding=ROUND_HALF_UP)==Decimal(pct)]
            self.assertEqual(row['compatible_count'],' '.join(values) or 'none')

    def test_practice_sums(self):
        printed,pooled=table('practice')
        for r,n,c in [(printed,1341,1030),(pooled,805+359+113+11+157+49,556+341+88+11+99+28)]:
            self.assertEqual((int(r['referrals']),int(r['closed'])),(n,c))
            self.assertEqual(Decimal(r['closure_percent']),
                             (Decimal(100*c)/n).quantize(Decimal('.1'),rounding=ROUND_HALF_UP))

    def test_exact_rebuild(self):
        self.assertEqual([int(r['checked']) for r in table('controls')],[6,60,80,640,160])
        with TemporaryDirectory(dir=ROOT) as d:
            model.save(Path(d))
            data=lambda p:{f.name:f.read_bytes() for f in p.glob('*.csv')}
            self.assertEqual(data(Path(d)),data(ROOT/'results'))

if __name__=='__main__':
    unittest.main()
