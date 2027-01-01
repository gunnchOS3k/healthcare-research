from pathlib import Path
from itertools import product
import unittest,csv,tempfile,hashlib
from collections import Counter
import reserve as m,quarters as q

class MissingShift(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.weeks,cls.old,cls.assigned,cls.train=m.inputs()
        cls.summary=m.read(m.D/'summary.csv')
        cls.detail=m.read(m.D/'detail.csv')
        cls.decisions=m.read(m.D/'decisions.csv')
        cls.limits=m.read(m.D/'limits.csv')
        cls.scores=m.read(m.D/'weeks.csv')
    def test_hashes(self):
        q.verify()
        for name in ('inputs.sha256','proof.sha256'):
            for line in (m.D/name).read_text().splitlines():
                h,f=line.split('  ')
                self.assertEqual(hashlib.sha256((m.D/f).read_bytes()).hexdigest(),h)
    def test_untouched(self):
        for name,plan in self.assigned.items():
            self.assertEqual(len(plan),39)
            rows,work=m.engine.calendar(self.weeks,m.ward(plan))
            self.assertEqual(len(work),64)
            original=[r for r in m.read(m.S/'frontier/requests.csv') if r['name']==name]
            self.assertEqual([r['delay'] for r in original],[str(r['delay']) for r in work])
            self.assertEqual(sum(int(r['delay']) for r in original),m.academic(self.weeks,plan))
            self.assertEqual(self.independent(plan),int(name.split('-')[1]))
        with self.assertRaises(ValueError):m.academic(self.weeks,'A'*38)
        with self.assertRaises(ValueError):m.academic(self.weeks,'A'*38+'X')
    def independent(self,calendar):
        # Cumulative availability before dispatch instead of the FIFO list.
        arrived=[0]
        total=cost=0
        for i,p,c,n in self.weeks:
            arrived.append(arrived[-1]+n)
            free=p+4*calendar[3*i-3:3*i].count('A')-8-c
            if free<0:return None
            total=min(arrived[-1],total+free//4)
            if total<arrived[max(0,i-2)]:return None
            cost+=arrived[-1]-total
        return cost if total==64 else None
    def test_complete_search(self):
        # Only one ward day can disappear in a valid repair.
        saved={}
        for tag,base in self.assigned.items():
            for i,s in enumerate(base):
                if s=='W':
                    orig=base[3*(i//3):3*(i//3)+3]
                    new=orig[:i%3]+'A'+orig[i%3+1:]
                    saved[tag,i]=self.train[1+i//3,new]-self.train[1+i//3,orig]
        cache={}
        self.assertEqual(len(self.decisions),8190)
        for r in self.decisions:
            tag=r['name'];base=self.assigned[tag];i=int(r['date'])-1
            self.assertEqual((int(r['week']),int(r['day'])),(1+i//3,1+i%3))
            actions=[]
            for j in range(-1,39):
                if j>=0 and (base[i]!='A' or base[j]!='W' or j<=i or r['rule']=='fixed' or (r['rule']=='next_week' and j//3==i//3)):continue
                plan=list(base)
                plan[i]='-'
                if j!=-1:plan[j]='A'
                word=''.join(plan)
                if word not in cache:cache[word]=self.independent(word)
                cost=cache[word]
                if cost is None or cost>int(r['ceiling']):continue
                burden=saved.get((tag,i),0)+saved.get((tag,j),0)
                actions.append((burden,cost,j,word))
            best=min(actions) if actions else None
            use=not best or best[0]>64*468*float(r['margin'])
            self.assertEqual(int(r['standby']),int(use))
            if use:
                self.assertEqual(r['plan'],base)
                self.assertEqual(r['reason'],'ward' if best else 'office')
            else:
                self.assertEqual((int(r['delay']),int(r['move'] or 0)-1,r['plan']),best[1:])
                self.assertEqual(r['plan'].count('-'),1)
                self.assertEqual(r['plan'].count('A')+r['plan'].count('W'),38)
                self.assertEqual(float(r['trained_min']),round(best[0]/(468*64),6))
    def test_money(self):
        self.assertEqual(len(self.limits),240)
        counts=Counter()
        for r in self.decisions:
            if int(r['standby']):counts[tuple(r[k] for k in ('name','rule','ceiling','margin'))]+=1
        for x in self.limits:
            if x['status']=='baseline':
                self.assertEqual((x['name'],x['ceiling'],x['worst_cost']),('20-11','10',''))
                continue
            k=counts[tuple(x[j] for j in ('name','rule','ceiling','margin'))]
            self.assertEqual(k,int(x['standby']))
            self.assertEqual(39,k+int(x['retimed'])+int(x['unassisted']))
            for fee,col in [(0,'free_retainer'),(25,'worst_cost'),(50,'high_retainer')]:
                self.assertEqual(int(x[col]),39*4*48+fee*k+240*bool(k))
    def test_new_quarters(self):
        self.assertEqual(len(self.scores),13312)
        values={(int(x['q']),int(x['week']),x['ward']):int(x['wait']) for x in self.scores}
        self.assertEqual(set(values),set(product(range(320,448),range(1,14),m.engine.PATTERNS)))
        trials={}
        for r in self.detail:
            b=self.assigned[r['name']]
            a=r['plan'].replace('-','A')
            if (a,b) not in trials:
                changes=[]
                for quarter in range(320,448):
                    def wait(p):return sum(values[quarter,i+1,p[i*3:i*3+3]] for i in range(13))
                    changes.append((wait(a)-wait(b))/468)
                trials[a,b]=changes
            v=trials[a,b]
            self.assertEqual(round(sum(v)/128,6),float(r['mean_min']))
            self.assertEqual(int(r['over_quarters']),sum(delta>float(r['margin']) for delta in v))
            avg=sum(v)/128
            se=(sum((x-avg)**2 for x in v)/127/128)**.5
            for sign,col in [(-1,'low'),(1,'high')]:
                self.assertAlmostEqual(float(r[col]),avg+sign*1.96*se,places=5)
    def test_episode(self):
        for w in (1,3,13):
            for code in m.engine.PATTERNS:
                source=m.engine.demand(320,w,12)
                r,v=m.engine.ward(w,self.old if w==1 else {},source,code)
                f,=[row for row in self.scores if (row['ward'],row['q'],row['week'])==(code,'320',str(w))]
                self.assertEqual({k:int(f[k]) for k in r},r)
                self.assertEqual(sum(v[x][1]-source[x][0] for x in source),r['wait'])
                for room in range(1,9):
                    timeline=sorted((x[1],x[7]) for x in v.values() if x[2]==room)
                    self.assertTrue(all(a[1]<=b[0] for a,b in zip(timeline,timeline[1:])))
                for day,col in enumerate(('mon','tue','wed')):
                    self.assertLessEqual(int(f[col]),240*int(code[day]=='W'))
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as p:
            d=Path(p)
            m.write(d)
            q.histories(d)
            q.paired(d)
            for file in d.iterdir():self.assertEqual(file.read_bytes(),(m.D/file.name).read_bytes())
    def test_training_kit(self):
        from exercise_kit import pack
        from dashboard import render
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as tmp:
            for f,k in [('Practice.zip',pack),('index.html',render)]:
                dest=Path(tmp)/f
                k(dest)
                self.assertEqual(dest.read_bytes(),(m.D/f).read_bytes())
            with ZipFile(Path(tmp)/'Practice.zip') as z:
                self.assertEqual(z.namelist(),['lesson.md','hours.csv','calendars.csv','workload.csv','worksheet.csv'])
                self.assertEqual(len(z.read('workload.csv').splitlines()),105)
                records=list(csv.reader(z.read('worksheet.csv').decode().splitlines()))
                self.assertEqual(len(records),79)
                self.assertTrue(all(len(x)==7 and not any(x[2:]) for x in records[1:]))
    def test_decision_key(self):
        sel={(r['name'],r['rule'],r['margin']):r for r in self.summary}
        self.assertEqual(len(sel),30)
        for key,count in [('20-11',37),('39-10',39)]:
            for rule in m.RULES:self.assertEqual(int(sel[key,rule,'1.5']['standby']),count)
        row=sel['39-10','later','5']
        self.assertEqual((row['standby'],row['retimed'],row['worst_cost'],row['max_over_quarters']),('15','9','8103','48'))
        self.assertEqual(sel['39-10','later','4']['mean_over_dates'],'8')
        a=[r for r in self.detail if (r['name'],r['rule'],r['margin'],r['date'])==('39-10','later','5','6')]
        self.assertEqual((a[0]['move'],a[0]['mean_min'],a[0]['delay']),('7','4.199469','11'))
