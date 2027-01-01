import csv,hashlib,io,math,statistics,sys,tempfile,unittest,zipfile
from collections import Counter,defaultdict
from pathlib import Path
import shifts as s,budget,retime,score,validate,independent
D=s.D
sys.path.insert(0,str(D.parent/'intake'))
import model as prior

class TestQuarter(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root)
            train=root/'training'
            s.train(train);retime.retime(train);score.evaluate(root/'evaluation')
            budget.select(root/'budgets.csv');validate.check(root/'frontier')
            for d in ('training','evaluation','frontier'):
                self.assertEqual(sorted(p.name for p in (root/d).iterdir()),sorted(p.name for p in (D/d).iterdir()))
            for p in root.rglob('*.csv'):
                self.assertEqual(p.read_bytes(),(D/p.relative_to(root)).read_bytes(),p.name)
    def test_prior_ward(self):
        base=prior.load()[prior.case(16)]
        _,hist=s.inputs()
        for q in (0,63,64,191,192,319):
            for w in (1,2,13):
                for n in (12,14):
                    new=prior.select(prior.intake(70000+13*q+w-1),n)
                    result,_,visits=prior.run(base if w==1 else ([],[]),new,'linked','base')
                    actual,records=s.ward(w,hist if w==1 else {},s.demand(q,w,n),'AAA')
                    self.assertEqual((result['new_total'],result['new_over60']),(actual['wait'],actual['long']))
                    for v in visits:
                        k=v.visit if v.visit[0]!='N' else f'N{w:02}'+v.visit[1:]
                        self.assertEqual(records[k],[getattr(v,a)+(0 if a=='room' else (w-1)*10080)
                              for a in 'arrival placed room clear depart start clean post audit'.split()])
    def test_calendar(self):
        original=[r for r in s.read('../../researchoffice/results/calendar.csv') if r['setting']=='8-12-0']
        compare=[r for r in s.read('training/calendars.csv') if r['rule']=='academic']
        self.assertEqual(len(original),len(compare))
        for a,b in zip(original,compare):
            for old,new in [('backlog_blocks','open'),('oldest_weeks','oldest'),('fragment_h','fragment_h'),('idle_blocks','idle_blocks')]:
                self.assertEqual(a[old],b[new])
            self.assertEqual(int(a['research_h']),4*int(b['done']))
            self.assertEqual(int(a['paid_h']),int(b['base_h'])+12)
        self.assertEqual(sum(int(r['done']) for r in compare),64)
        self.assertEqual(sum(int(r['open']) for r in compare),8)
        self.assertEqual(sum(int(r['base_h']) for r in compare),1520)
    def test_bad_rosters(self):
        weeks,h=s.inputs()
        with self.assertRaisesRegex(ValueError,'unfunded'):s.calendar(weeks,['WWW']*13)
        with self.assertRaisesRegex(ValueError,'roles'):s.calendar(weeks,['AAX']*13)
        with self.assertRaisesRegex(ValueError,'duplicate'):s.ward(1,h,{'I01':h['I01']},'AAA')
        with self.assertRaisesRegex(ValueError,'intake'):s.ward(2,{},s.demand(1,1,12),'AWW')
        self.assertEqual([s.clean_at(t) for t in [855,856,1335,1336]],[855,900,1335,1860])
    def test_residual_vs_counts(self):
        weeks,h=s.inputs()
        scores=Counter()
        for r in s.read('training/weeks.csv'):scores[int(r['week']),r['plan']]+=int(r['wait'])
        for cap in (0,1,2,12):
            choices=budget.frontier(weeks,scores,cap)
            self.assertEqual(s.optimize(weeks,scores,cap),choices[0] if choices else None)
        self.assertFalse(budget.frontier(weeks,scores,0))
        self.assertEqual((112+12-108-8)//4,2)
        self.assertEqual(weeks[3][-1],6)
        actual=s.read('budgets.csv')
        self.assertEqual([(a['max_ward'],a['budget']) for a in actual if a['first']=='1'],[('20','11'),('39','10')])
        self.assertEqual([r['budget'] for r in actual if not int(r['feasible'])],['7','7'])
    def test_terminal_rooms_pay_and_failures(self):
        rows=s.read('evaluation/visits.csv');staff=s.read('evaluation/shifts.csv')
        independent.intervals(rows,staff)
        self.assertEqual(Counter(r['rule'] for r in staff),dict(clear=39,retimed=39,limit2=39,double=78))
        self.assertEqual(Counter(r['rule'] for r in rows),dict.fromkeys(('clear','retimed','limit2','double'),496))
        with self.assertRaisesRegex(ValueError,'overlap'):
            independent.intervals(rows,[dict(r,staff='F') for r in staff])
        with self.assertRaisesRegex(ValueError,'uncovered'):
            independent.intervals(rows,staff[1:])
        with self.assertRaisesRegex(ValueError,'duplicate'):
            independent.intervals(rows+rows[:1],staff)
        with self.assertRaisesRegex(ValueError,'sequence'):
            independent.intervals([dict(rows[0],post=10)],staff)
    def test_all_ledgers(self):
        rows=s.read('evaluation/quarters.csv')
        self.assertEqual(len(rows),3*128*8)
        for row in rows:
            n=int(row['arrivals'])
            self.assertEqual(n,546 if row['setting']=='surge' else 468)
            self.assertEqual(list(map(int,[row['clean'],row['post'],row['audit']])),[n+1,n+9,n+13])
            self.assertEqual(int(row['old_wait']),495)
            self.assertLessEqual(int(row['last']),10080)
            self.assertEqual(int(row['credits']),100*(n+9))
            self.assertEqual(int(row['spend']),91*801+(n+1)*5+(n+13)*8+7488*(1+(row['rule']=='double')))
            self.assertEqual(int(row['done'])+int(row['backlog']),64)
    def test_paired(self):
        raw=defaultdict(dict)
        for r in s.read('evaluation/quarters.csv'):
            raw[r['setting'],r['rule']][int(r['q'])]=r
        for r in s.read('evaluation/pairs.csv'):
            endpoint='wait' if r['metric']=='mean_min' else 'long'
            values=[]
            for q in range(64,192):
                a,b=[raw[r['setting'],r[key]][q] for key in ('left','right')]
                values.append((int(a[endpoint])-int(b[endpoint]))*(100 if endpoint=='long' else 1)/int(a['arrivals']))
            delta=sum(values)/128;err=1.96*math.sqrt(sum((x-delta)**2 for x in values)/127/128)
            for k,v in [('mean',delta),('low',delta-err),('high',delta+err)]:
                self.assertAlmostEqual(float(r[k]),v,delta=.00000051)
    def test_frontier_values(self):
        samples=defaultdict(dict)
        for r in s.read('frontier/quarters.csv'):samples[r['name']][int(r['q'])]=int(r['wait'])
        for r in s.read('frontier/scores.csv'):
            ds=[(2*samples[r['name']][q]-samples['clear'][q]-samples['limit2'][q])/936 for q in range(192,320)]
            x=statistics.mean(ds);e=1.96*statistics.stdev(ds)/math.sqrt(128)
            for field,value in [('half_mean',x),('half_low',x-e),('half_high',x+e)]:
                self.assertAlmostEqual(float(r[field]),value,delta=.00000051)
        for p in ('20-11','39-10'):
            r=next(a for a in s.read('frontier/scores.csv') if a['name']==p)
            self.assertLess(float(r['half_low']),0)
            self.assertGreater(float(r['half_high']),0)
    def test_blind_packet_and_page(self):
        import packet,view
        self.assertEqual(view.build(),(D/'index.html').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'blank.zip'
            packet.make(p)
            self.assertEqual((D/'Practice.zip').read_bytes(),p.read_bytes())
            with zipfile.ZipFile(p) as z:
                self.assertEqual(set(z.namelist()),set('START.md opening.csv quarter.csv protocol.md budgets.md training.csv evaluation.csv further.csv checksums.sha256'.split()))
                for line in z.read('checksums.sha256').decode().splitlines():
                    key,k=line.split('  ',1)
                    self.assertEqual(hashlib.sha256(z.read(k)).hexdigest(),key)
                    if k.endswith('.md'):
                        for bad in ('README.md','results/','answers.md','index.html','23.52','48.93','39-10','20-11'):
                            self.assertNotIn(bad,z.read(k).decode())
                for name,num in [('training',64),('evaluation',128),('further',128)]:
                    self.assertEqual(len(z.read(name+'.csv').splitlines()),num*13*42+1)
                opening=list(csv.DictReader(io.StringIO(z.read('opening.csv').decode())))
                self.assertEqual(len(opening),28)
                self.assertEqual([x['visit'] for x in opening if not x['placed']],['L20'])
    def test_linkage_failures(self):
        trace=s.read('evaluation/visits.csv');staff=s.read('evaluation/shifts.csv')
        with self.assertRaisesRegex(ValueError,'duration input'):
            independent.intervals([dict(r,arrival='3750') if (r['rule'],r['visit'])==('clear','N01105') else r for r in trace],staff)
        with self.assertRaisesRegex(ValueError,'unmatched duty'):
            independent.intervals(trace,[dict(r,duty='R02.6') if r['rule']=='clear' and r['duty']=='R03.3' else r for r in staff])
    def test_weekly_followup(self):
        import timing_review
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'weeks.csv';timing_review.contrast(path)
            self.assertEqual(path.read_bytes(),(D/'weeks_review.csv').read_bytes())
        r=[a for a in s.read('weeks_review.csv') if a['left']=='20-11' and a['right']=='clear']
        self.assertEqual([int(a['week']) for a in r[1:] if float(a['mean'])>0],[1,6,9])
        self.assertAlmostEqual(sum(float(a['mean']) for a in r[1:])/13,float(r[0]['mean']),places=6)
