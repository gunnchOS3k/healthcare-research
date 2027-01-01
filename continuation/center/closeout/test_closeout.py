"""Second dispatcher jumps by job length and books the cleaning calendar at departure."""
from pathlib import Path
import unittest,tempfile,itertools
from collections import defaultdict
import closeout as c
D=c.D
def oracle(item,policy):
    src,prev,_,requests=item
    # After hour 48 no stay from the initial horizon is still active. At most
    # one new placement remains. Thus its departure must follow all old ones.
    assert all(r['depart'] is None or r['depart']<=2880 for r in prev.values())
    events=[];posting={i:r['post'] for i,r in prev.items() if r['post'] is not None}
    checked={i:r['audit'] for i,r in prev.items() if r['audit'] is not None}
    clean={i:r['clean'] for i,r in prev.items() if r['clean'] is not None}
    last=2880;extra_wait=0
    def book(arrival,v,room):
        nonlocal last
        for day in range(2,10):
            for a,b in [(420,900),(900,1380)]:
                t=max(last,arrival,day*1440+a)
                if t+45<=day*1440+b:
                    last=t+45;clean[v]=last
                    events.append(('clean',v,t,last,room));return
        raise AssertionError('capacity')
    dirty=sorted((r['depart'],v,r['room']) for v,r in prev.items() if r['clean'] is None and r['placed'] is not None)
    for work in dirty:book(*work)
    missing=[i for i,r in prev.items() if r['placed'] is None];assert len(missing)<=1
    if missing:assert len(prev)-len(posting)==9
    periods={'short':[(480,720)],'regular':[(480,720),(750,960)],'extended':[(480,720),(750,1080)]}
    for d in range(2,10):
        if len(checked)==len(prev):break
        for a,b in periods[policy]:
            t=1440*d+a;stop=1440*d+b
            while t<stop:
                waiting=sorted((m,i) for i,m in clean.items() if m<=t and i not in posting)
                tasks=sorted((m,i) for i,m in posting.items() if i not in checked)
                if waiting:
                    _,i=waiting[0]
                    room=prev[i]['room'] if prev[i]['room'] is not None else assigned
                    posting[i]=t+15;events.append(('post',i,t,t+15,room));t+=15
                    if missing:
                        assigned=room
                        v=missing.pop();r=requests[v]
                        extra_wait=t-2880
                        depart=t+int(r['stay'])+max(map(int,(r['transport'],r['forms'])))
                        events.append(('stay',v,t,depart,room));book(depart,v,room)
                elif tasks and t+30<=stop:
                    _,v=tasks[0];checked[v]=t+30;events.append(('audit',v,t,t+30,''));t+=30
                else:t+=15
    assert len(checked)==len(prev)==len(posting)
    return sorted(events),max(checked.values()),extra_wait

class Closeout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs={x[0]['case']:x for x in c.load()}
        cls.actions=defaultdict(list);cls.ledgers=defaultdict(list);cls.groups=defaultdict(list)
        for file,target in [('events',cls.actions),('daily',cls.ledgers)]:
            for r in c.read(D/'results'/(file+'.csv')):target[r['case'],r['policy']].append(r)
        for r in c.read(D/'results/options.csv'):cls.groups[r['case']].append(r)
    def test_all_jobs_and_wait(self):
        self.assertEqual(len(self.groups),592)
        for case,policies in self.groups.items():
            self.assertEqual(sorted(r['policy'] for r in policies),['extended','regular','short'])
            for r in policies:
                p=r['policy'];src=self.inputs[case][0]
                events,last,wait=oracle(self.inputs[case],p)
                actual=sorted((x['job'],x['visit'],int(x['start']),int(x['end']),int(x['room']) if x['room'] else '') for x in self.actions[case,p])
                self.assertEqual(actual,events,(case,p))
                self.assertEqual(int(r['last_min']),last)
                self.assertEqual(int(r['wait_final']),int(src['wait_min'])+wait)
                self.assertEqual(int(r['early_wait']),int(src['early_min']))
                self.assertEqual(int(r['late_wait']),int(src['late_min'])+wait)
                self.assertEqual(int(r['by96']),int(last<=5760))
                self.assertEqual(int(r['by72']),int(last<=4320))
    def test_ledger(self):
        for (case,p),days in self.ledgers.items():
            s=next(r for r in self.groups[case] if r['policy']==p)
            starts=self.inputs[case][1]
            n=len(starts);base=1884+80+5*sum(x['clean'] is not None for x in starts.values())+8*int(s['audits48'])
            self.assertEqual(base,int(s['cost48']))
            remaining=int(s['unposted48'])
            check30=base;bal=1800;worst=1800
            for src in self.inputs[case][2]:
                bal-=int(src['spend_usd']);worst=min(worst,bal)
                bal+=100*(int(src['post_min'])//15)
            for seq,day in enumerate(days,2):
                r={k:int(v) for k,v in day.items() if k not in ('case','policy')}
                self.assertEqual(seq,r['day'])
                self.assertEqual(r['office_paid'],r['idle_office']+r['break_min']+15*r['posts']+30*r['audits'])
                work=[x for x in self.actions[case,p] if int(x['start'])//1440==seq]
                for task,col in [('post','posts'),('audit','audits'),('clean','kits')]:
                    self.assertEqual(r[col],sum(x['job']==task for x in work))
                for subset in [('post','audit'),('clean',)]:
                    jobs=sorted((int(x['start']),int(x['end'])) for x in work if x['job'] in subset)
                    self.assertTrue(all(end<=a for (_,end),(a,b) in zip(jobs,jobs[1:])))
                self.assertEqual(r['clean_paid'],960*int(r['kits']>0))
                self.assertLessEqual(r['clean_busy'],r['clean_paid'])
                charge=(min(480,r['office_paid'])*32+max(0,r['office_paid']-480)*48)//60+25+520*int(r['kits']>0)+r['kits']*5+r['audits']*8
                self.assertEqual(r['charges_usd'],charge)
                check30+=charge;remaining-=r['posts']
                bal-=charge;worst=min(worst,bal);bal+=100*r['posts']
            self.assertEqual(remaining,0)
            self.assertEqual(int(s['total_cost']),check30)
            self.assertEqual(int(s['advance30']),check30-1800)
            self.assertEqual(int(s['advance0']),max(0,-worst))
            self.assertEqual(bal,int(s['settled']))
            self.assertEqual(bal,1800+n*100-check30)
    def test_thresholds(self):
        selected=c.read(D/'results/choices.csv');self.assertEqual(len(selected),1776)
        for r in selected:
            t=99999 if r['hours']=='all' else int(r['hours'])*60
            opts=self.groups[r['case']]
            pairs=sorted((int(q['total_cost']),int(q['last_min']),q['policy']) for q in opts if int(q['last_min'])<=t)
            self.assertEqual(r['policy'],pairs[0][2] if pairs else 'none')
            self.assertEqual(r['total_cost'],str(pairs[0][0]) if pairs else '')
        edge=[{'total_cost':300,'last_min':4320,'policy':v} for v in ['regular','extended']]
        self.assertEqual(c.pick(edge,72)['policy'],'extended')
        self.assertIsNone(c.pick(edge,71))
    def test_cash_boundaries(self):
        self.assertEqual(c.cash([1700,400],[2,0],0),(100,-100))
        self.assertEqual(c.cash([1700,400],[2,0],30),(300,-100))
        self.assertEqual(c.cash([1900],[3],0),(100,200))
    def test_regenerate(self):
        with tempfile.TemporaryDirectory() as folder:
            c.build(Path(folder))
            self.assertEqual({p.name:p.read_bytes() for p in Path(folder).glob('*.csv')},
                             {p.name:p.read_bytes() for p in (D/'results').glob('*.csv') if p.name!='plans.csv'})
    def test_before_outage(self):
        import plan,hashlib
        for item in (D/'planning.sha256').read_text().splitlines():
            digest,path=item.split('  ',1)
            self.assertEqual(digest,hashlib.sha256((D/path).read_bytes()).hexdigest())
        table=c.read(D/'results/plans.csv');self.assertEqual(len(table),32)
        for z in table:
            n,h,l,t=map(int,(z['early'],z['relief_hour'],z['duty_min'],z['deadline']))
            window=range(0,121-l,15);keep=[];passed=strong=total=0
            for i,j in itertools.product(window,repeat=2):
                if z['scope']=='fixed' and i!=j:continue
                total+=1
                keys=[f'{n}-{h}-{l}-{v}-{i}-{j}' for v in [0,120]]
                q=[self.groups[k][0] for k in keys]
                if any(int(x['audits48'])<13 or int(x['wait48'])>600*(n+4) or int(x['unplaced48']) for x in q):continue
                passed+=1
                candidates=[sorted((int(x['total_cost']),int(x['last_min']),x['policy']) for x in self.groups[k] if int(x['last_min'])<=60*t) for k in keys]
                if any(not e for e in candidates):continue
                strong+=int(all(int(x['late_wait'])<=4000 and x['unposted48']=='0' for x in q))
                keep.append((max(e[0][0] for e in candidates),max(int(x['late_wait']) for x in q),max(int(x['wait48']) for x in q),i,j,candidates[0][0][2],candidates[1][0][2]))
            self.assertEqual([int(z[k]) for k in ['plans','pass48','eligible','eligible_strict']],[total,passed,len(keep),strong])
            if keep:self.assertEqual(tuple(z[k] for k in ['worst_usd','worst_late','worst_wait','first','second','no_outage','outage']),tuple(map(str,min(keep))))
            else:self.assertEqual(z['worst_usd'],'')
        with tempfile.TemporaryDirectory() as tmp:
            plan.run(Path(tmp))
            self.assertEqual((Path(tmp)/'plans.csv').read_bytes(),(D/'results/plans.csv').read_bytes())
    def test_view(self):
        import report
        self.assertEqual(report.render(),(D/'finish.html').read_text())
    def test_blind_packet(self):
        import packet,zipfile
        p=D/'Closeout-practice.zip'
        self.assertEqual(p.read_bytes(),packet.packet())
        import csv
        with zipfile.ZipFile(p) as z:
            self.assertFalse(z.comment)
            self.assertEqual(z.namelist(),['Instructions.md','visits.csv','opening.csv'])
            for f in z.infolist():self.assertFalse(f.extra or f.comment)
            self.assertNotIn('](',z.read('Instructions.md').decode())
            rows=list(csv.DictReader(z.read('visits.csv').decode().splitlines()))
            self.assertEqual(len(rows),28)
            self.assertEqual(set(rows[0]),set('visit room arrival placed clear depart clean post audit stay forms transport'.split()))
            for r in rows:
                self.assertTrue(all(not r[k] or int(r[k])<=2880 for k in r if k!='visit'))
            self.assertEqual(sum(not r['post'] for r in rows),9)
            self.assertEqual(sum(not r['audit'] for r in rows),13)
