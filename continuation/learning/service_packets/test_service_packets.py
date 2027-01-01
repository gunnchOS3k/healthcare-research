"""Private verification. No tests or parent result files travel in the learner ZIPs."""
import csv
from collections import Counter
from fractions import Fraction as F
import hashlib
import importlib.util
from io import StringIO
from itertools import groupby
from pathlib import Path
import re
import statistics
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
CONT = ROOT.parents[1]
spec = importlib.util.spec_from_file_location('build_service_packets', ROOT/'build.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


def rows(path):
    with path.open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def available(folder, project, filename):
    return rows(folder/'inputs'/project/(filename+'.csv'))


def pick(folder, file, **controls):
    for r in rows(CONT/'review'/folder/'results'/(file+'.csv')):
        if all(r[k]==str(v) for k,v in controls.items()):
            return r
    raise ValueError(controls)


class Packets(unittest.TestCase):
    def test_whitelist_and_no_spoilers(self):
        folders={f.stem for f in ROOT.glob('*.zip')}
        self.assertEqual(folders,set(build.PACKETS))
        self.assertEqual(len(folders),11)
        seen=[]
        files=0
        for d in folders:
            with ZipFile(ROOT/(d+'.zip')) as z:
                self.assertIsNone(z.testzip())
                self.assertFalse(z.comment)
                self.assertEqual(z.namelist(),sorted(set(z.namelist())))
                hashes = {}
                for line in z.read('files.sha256').decode().splitlines():
                    h,p=line.split('  ')
                    hashes[p]=h
                self.assertEqual(set(hashes)|{'files.sha256'},set(z.namelist()))
                for info in z.infolist():
                    self.assertFalse(info.comment or info.extra)
                    self.assertEqual(info.date_time,(2027,1,1,0,0,0))
                    p=info.filename
                    data=z.read(p)
                    if p!='files.sha256':
                        self.assertEqual(sha(data),hashes[p])
                    self.assertNotRegex(data.decode(),r'(?i)https?://|www\.|\]\(|/Users/|\.\./|results/|answer key|solution code|\.py\b|\.html|\.zip')
                    if p in ('START.md','lesson.md','design.md','files.sha256'):
                        continue
                    self.assertRegex(p,r'^(?:inputs/[A-Z]{2}-\d\d/[a-z_]+\.csv|evaluate_later/HS-05/context\.csv)$')
                    self.assertIn(p,z.read('START.md').decode())
                    files+=1
                prompts=z.read('lesson.md').decode().split('## ')[1:]
                self.assertEqual(len(prompts),len(build.PACKETS[d].split()))
                for block in prompts:
                    seen.append(block[:5])
                    self.assertEqual(re.findall(r'^(\d)\. \*\*',block,re.M),list('1234567'))
                    self.assertIn(block[:5],z.read('design.md').decode())
        self.assertEqual((files,len(seen),len(set(seen))),(36,25,25))

    def test_compare_with_original_data_without_builder(self):
        # Reconstruct the expected input list independently from reviewed paths.
        index = {
            'CP-01':'community/tracts community/vehicles','PH-03':'community/directory community/codes',
            'CP-04':'community/referrals community/routing','HQ-01':'benchmark/input',
            'HW-03':'growth openings','HS-02':'growth appointments','HQ-04':'transfers events register',
            'DH-02':'transfers evidence bids','HA-02':'accessflow days','HA-05':'accessflow units',
            'OR-02':'queues requests','OR-03':'queues requests','PE-02':'queues requests',
            'HI-04':'informatics forms','HQ-02':'escalation reports roster','HQ-03':'outcomes cohort',
            'PE-01':'outcomes survey','PE-04':'escalation complaints','HS-05':'escalation backlogs volumes context',
            'HF-03':'revenue denied','HF-04':'revenue bookings','VC-02':'revenue network',
            'VC-03':'contracts repairs requests','VC-04':'contracts losses terms','VC-05':'contracts assumptions profiles'}
        expected={}
        for project, paths in index.items():
            names = paths.split()
            if '/' not in paths:
                names=[f'{names[0]}/{project}/inputs/{n}' for n in names[1:]]
            for path in names:
                f=CONT/(path+'.csv')
                top='evaluate_later' if f.stem=='context' else 'inputs'
                expected[top+'/'+project+'/'+f.name]=f
        for archive in ROOT.glob('*.zip'):
            with ZipFile(archive) as z:
                for member in z.namelist():
                    if member.endswith('.csv'):
                        source = expected.pop(member)
                        if source.name=='directory.csv':
                            raw=rows(source)
                            for r in raw:
                                self.assertTrue(r.pop('url').startswith('https://'))
                            self.assertEqual(list(csv.DictReader(StringIO(z.read(member).decode()))),raw)
                        else:
                            self.assertEqual(source.read_bytes(),z.read(member))
        self.assertFalse(expected)
        with ZipFile(CONT/'review/contract_cases/Practice.zip') as old, ZipFile(ROOT/'contract_cases.zip') as new:
            for p in old.namelist():
                if p.endswith('.csv'):
                    project,_,name=p.split('/')
                    self.assertEqual(old.read(p),new.read('inputs/'+project+'/'+name))

    def test_regeneration(self):
        with TemporaryDirectory(dir=ROOT) as td:
            dest=Path(td)
            build.write(dest)
            for f in dest.iterdir():
                self.assertEqual(f.read_bytes(),(ROOT/f.name).read_bytes())
            with self.assertRaises(FileExistsError):
                build.write(dest)


class Rebuild(unittest.TestCase):
    """Use unpacked inputs only for calculations. Read the prior comparison only to check the result."""
    @classmethod
    def setUpClass(cls):
        tmp=TemporaryDirectory(dir=ROOT)
        cls.addClassCleanup(tmp.cleanup)
        cls.d=Path(tmp.name)
        for path in ROOT.glob('*.zip'):
            with ZipFile(path) as z:
                if any(p.startswith('/') or '..' in Path(p).parts for p in z.namelist()):
                    raise ValueError(path)
                z.extractall(cls.d/path.stem)

    def load(self,d,project,file):
        return available(self.d/d,project,file)

    def test_community_CP01(self):
        d='community_weights'
        cars={r['GEO_ID']:int(r['B08201_E002']) for r in self.load(d,'CP-01','vehicles')}
        tracts={}
        for r in self.load(d,'CP-01','tracts'):
            x=r['GEO_ID']
            n=int(r['B28001_E001'])
            if n:
                tracts[x]=F(int(r['B28001_E011'])+n-int(r['B28002_E004'])+cars[x],3*n)
        chosen=sorted(tracts,key=lambda k:(-tracts[k],k))[:10]
        self.assertEqual(chosen,pick(d,'comparison',view='Point',slots=10,rule='equal')['ids'].split())

    def test_continuity_HW03_HQ04(self):
        d='continuity_checks'
        posts=self.load(d,'HW-03','openings')
        cost=sum(int(r['recruit_usd'])+40*45 for r in posts)
        for week in range(1,58):
            n=sum(int(r['exit_week'])<=week<int(r['exit_week'])+6 for r in posts)
            cost+=min(n,1)*500+max(0,n-1)*1200
        self.assertEqual(cost,int(pick(d,'HW-03',posts='AB',action='avoid',vacancy_weeks=6,relief_h=40,
                                      price_usd=16000)['base_final_usd']))
        events=self.load(d,'HQ-04','events')
        register={r['case']:int(r['due']) for r in self.load(d,'HQ-04','register')}
        receipts={r['case']:int(r['minute']) for r in events if r['to']=='C'}
        log=rows(CONT/'review'/d/'results/HQ-legs.csv')
        for r in log:
            due=register[r['case']]
            self.assertEqual(int(r['deadline']),due if r['unit']=='C' else min(due,receipts[r['case']]))

    def test_commitment_HS02_DH02(self):
        d='service_commitment'
        demand=self.load(d,'HS-02','appointments')
        booked=[r for _,group in groupby(demand,lambda x:x['week']) for r in
                [row for row in group if row['switch']=='0'][:30]]
        margin=sum(int(r['attend'])*35 for r in booked)-12*4200
        self.assertEqual(margin,int(pick(d,'HS-02',receipt_usd=65,fixed_usd=4200,refill_cap=0,
                                        switch_cap=0)['margin_usd']))
        evidence=self.load(d,'DH-02','evidence')
        for bid in self.load(d,'DH-02','bids'):
            docs=[r for r in evidence if r['bid']==bid['bid']]
            passes=all(r['promise']=='yes' and r['artifact'] and r['review']=='verified' and
                       int(r['age_days'])<=60 for r in docs)
            fails=400-20*int(bid['scripted_successes'])
            expected=pick(d,'vendor_ledger',age_days=60,term_years=2,maintenance='1.0',annual_tasks=400,
                          fallback_cap=40,fallback_usd=25,bid=bid['bid'])
            self.assertEqual([fails,int(passes and fails<=40)],[int(expected[k]) for k in ('failures_year','eligible')])

    def test_directory_PH03_CP04(self):
        d='directory_referral'
        codes=self.load(d,'PH-03','codes')
        fields=sum(r[k]=='1' for k in ('intake','language','group') for r in codes)
        self.assertEqual(fields,int(pick(d,'directory',as_of='2027-01-01',masked=0,coding='strict',
                                         checks=0)['carried_fields']))
        units={r['unit']:r for r in self.load(d,'CP-04','routing')}
        cases=sorted(self.load(d,'CP-04','referrals'),key=lambda r:int(r['case'][1:]))
        sent=0
        for c in cases:
            u=units[c['first']]
            if int(u['age_days'])<=30 and all(c[k] and c[k]==u[k] for k in ['group','language']):
                sent+=10
                event=pick(d,'dispatch',review='none',E_owner=0,backup_limit=0,order='ascending',case=c['case'])
                self.assertEqual(sent+int(u['delay']),int(event['received']))

    def test_arrivals_HA02_HA05(self):
        d='arrival_service'
        total=0
        for day in self.load(d,'HA-02','days'):
            hours=[]
            for k in ('priority','routine'):
                hours.extend(t for t,n in enumerate(day[k].split()) for _ in range(int(n)))
            free=0
            for h in sorted(hours):
                total+=60*max(0,free-h)
                free=max(h,free)+1
        self.assertEqual(total,int(pick(d,'HA-02',burst_hour='none',promote_min='never',
                                        relief_task_min=0,start_hour='none')['wait_min']))
        units=self.load(d,'HA-05','units')
        def rate(unit,kind):
            subset=[r for r in units if r['unit']==unit]
            return F(sum(int(r[kind+'_timely']) for r in subset),sum(int(r[kind]) for r in subset))
        gap=sum(50*(rate('A',k)-rate('B',k)) for k in ('simple','complex'))
        self.assertAlmostEqual(float(gap),float(pick(d,'HA-05',scope='ABC',simple_pct=50,
                                                   recovered_timely=0)['min_gap_pp']),places=6)

    def test_resources_OR02_OR03(self):
        d='resource_planning'
        lab=self.load(d,'OR-02','requests')
        avg=statistics.mean(((int(r['id'])-1)%10)*4 for r in lab)
        self.assertEqual(avg,float(pick(d,'OR-02',spacing_min=4,extra_stage='none')['held_mean_min']))
        visits=self.load(d,'OR-03','requests')
        by_day=Counter(r['day'] for r in visits if int(r['absence_draw'])<=10 and
                       r['reachable']=='1' and int(r['window_h'])>=24)
        self.assertEqual(sum(min(3,n) for n in by_day.values()),
                         int(pick(d,'OR-03',risk_pct=10,notice_h=24,reply_h=0,calendar='instant',lead_h=24)['filled']))

    def test_order_PE02_HI04(self):
        d='event_order'
        tasks=self.load(d,'PE-02','requests')
        saved=sum(int(r['reentry'])*int(r['repeat']) for r in tasks)/len(tasks)
        r=pick(d,'pe_detail',reviewers=2,spaced=0,duplicate=0,tie_policy='ascending')
        self.assertAlmostEqual(-saved,float(r['base_active_delta']),places=6)
        forms=self.load(d,'HI-04','forms')
        min_count=max_count=0
        for item in forms:
            choices=[item[k+'_language']==item['confirmed_language'] for k in ('desk','intake','confirmed')]
            min_count+=all(choices)
            max_count+=any(choices)
        log=pick(d,'hi',order_evidence='all',masked_visit=0,rule='last')
        self.assertEqual((min_count,max_count),(int(log['min_matches']),int(log['max_matches'])))

    def test_quality_HQ01_HQ02_HQ03(self):
        d='quality_denominators'
        panel=self.load(d,'HQ-01','input')
        values=[F(r['Score']) for r in panel if r['Measure ID']=='READM_30_HF' and r['State']=='IN'
                and r['Start Date']=='07/01/2023' and r['End Date']=='06/30/2025' and
                not r['Footnote'] and int(r['Denominator'])>=100]
        self.assertEqual(statistics.median(values),F(pick(d,'HQ-01',floor=100,allow_partial=0,omit=0)['median_pct']))
        roster=self.load(d,'HQ-02','roster')
        staff=next(r for r in roster if r['role']=='leadB')
        t=0
        left=0
        for r in self.load(d,'HQ-02','reports'):
            finish=max(t,int(r['opened']))+int(staff['minutes'])
            if r['unit']=='A' or finish>int(staff['end']):
                left+=1
            else:
                t=finish
        self.assertEqual(left,int(pick(d,'HQ-02',A_return=240,cover=0)['primary_unassigned']))
        cohort=self.load(d,'HQ-03','cohort')
        for arm in 'AB':
            remain=sum(int(r['unknown'])-int(r['found_event'])-int(r['found_clear'])
                       for r in cohort if r['program']==arm)
            self.assertEqual(remain,int(pick(d,'packets',mask=15)['unknown_'+arm]))

    def test_voice_PE01_PE04_HS05(self):
        d='voice_response'
        survey=self.load(d,'PE-01','survey')
        gap=sum((1 if r['site']=='A' else -1)*50*F(int(r['favorable']),int(r['returned']))
                for r in survey if r['wave']=='1')
        self.assertEqual(gap,F(pick(d,'survey',wave=1,weighting='Equal',checks=0)['response_gap_pp']))
        clocks=Counter()
        misses=0
        for c in self.load(d,'PE-04','complaints'):
            open_at=int(c['opened'])
            clocks[c['unit']]=max(open_at,clocks[c['unit']])+int(c['minutes'])
            misses+=clocks[c['unit']]>open_at+int(c['budget'])
        self.assertEqual(misses,int(pick(d,'recovery',route='unit',A_start=0)['first_late']))
        backlog=self.load(d,'HS-05','backlogs')
        volume={r['series']:r for r in self.load(d,'HS-05','volumes')}
        flags=[(r['series'],i) for r in backlog for i in range(1,9)
               if int(volume[r['series']]['w'+str(i)])>0 and int(r['w'+str(i)] or 0)>=16]
        context=rows(self.d/d/'evaluate_later/HS-05/context.csv')
        count=sum(any(r['series']==s and int(r['first_week'])<=w<=int(r['last_week']) for s,w in flags)
                  for r in context)
        self.assertEqual(count,int(pick(d,'board',view='count',trigger='spike',slots=8,report_lag=0)['detected']))

    def test_payment_HF03_HF04_VC02(self):
        d='payment_windows'
        paid=0
        q=[]
        claims=self.load(d,'HF-03','denied')
        for day in range(1,106):
            q.extend(r for r in claims if int(r['day'])==day)
            q.sort(key=lambda r:(int(r['day']),r['claim']))
            paid+=sum(int(r['amount'])*int(r['success']) for r in q[:3])
            q=[r for r in q[3:] if int(r['day'])+14>day]
        self.assertEqual(paid,int(pick(d,'HF-03',priority='old',slots=3,filing_days=14,payment_lag=7)['final_cash']))
        bookings=self.load(d,'HF-04','bookings')
        control=pick(d,'HF-04-controls',setting='1-high-2000')
        self.assertEqual(120+sum(int(r['both']) for r in bookings)/2,float(control['text_usd']))
        self.assertEqual(sum(int(r['both_missed']) for r in bookings)/5,float(control['text_gain']))
        network=self.load(d,'VC-02','network')
        saving=sum(int(r['benchmark_usd'])-int(r['service_usd']) for r in network)-10001
        fee=sum(int(r['members']) for r in network)
        margin=fee-40000+(max(0,saving-90000)/2 if saving>=0 else saving/4)
        self.assertEqual(margin,float(pick(d,'VC-02',gate=90000,structure='excess',withhold_pct=25,
                                           fee=1,revision_usd=10001)['margin_usd']))

    def test_contract_VC03_VC04_VC05(self):
        d='contract_cases'
        fields=self.load(d,'VC-03','repairs')
        files=self.load(d,'VC-03','requests')
        days=sum(2+max([0]+[int(f['days']) for f in fields if r[f['field']]=='0']) for r in files)
        self.assertEqual(days,int(pick(d,'VC-03',mode='parallel',interval_days=1,daily_slots=100,
                                       open_days=7,prevent='none')['elapsed_case_days']))
        losses=[int(r['excess_usd']) for r in self.load(d,'VC-04','losses')]
        lo=int(self.load(d,'VC-04','terms')[0]['lower_usd'])
        capped=[min(lo,x)+max(0,x-lo-50000) for x in losses]
        target=pick(d,'VC-04',lower_usd=lo,middle_pct=0,tail_pct=0,insurer_limit_usd=50000,credit_usd=0)
        self.assertEqual(statistics.mean(capped),float(target['provider_mean_usd']))
        self.assertEqual(sum(x>=lo+50000 for x in losses),int(target['cap_hits']))
        settings=self.load(d,'VC-05','assumptions')[0]
        delayed=next(r for r in self.load(d,'VC-05','profiles') if r['profile']=='delayed')
        units=sum(int(delayed['y'+str(i)]) for i in range(1,5))
        val=int(settings['capacity_per_year'])*int(settings['visit_usd'])*units-int(settings['outlay_usd'])
        self.assertEqual(val,float(pick(d,'VC-05',profile='delayed',discount_pct=0,conversion_pct=100,
                                        annual_cost_usd=0,lag_years=1)['net_at_cap_usd']))


if __name__=='__main__':
    unittest.main()
