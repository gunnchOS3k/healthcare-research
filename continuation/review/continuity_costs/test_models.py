import unittest,math
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import run as m
def data(name):
    return m.read(m.D/'results'/(name+'.csv'))
def values(r,ks):
    return [float(r[k]) for k in ks.split()]
class Controls(unittest.TestCase):
    def test_service_forward(self):
        # Forward partial-schedule dominance, keyed by the last subset and energy.
        choices=[{i for i in range(4) if code//(2**i)%2} for code in range(16)]
        derive=lambda numbers:[sum(numbers[i] for i in c) for c in choices]
        power,points,counts=map(derive,[[1,2,4,2],[1,3,7,2],[1,1,1,1]])
        full=iter(data('continuity'))
        for r in data('EX-02'):
            budget,limit,charge=values(r,'budget limit charge')
            metric=points if r['objective']=='points' else counts
            states={(0,0):(0,())}
            for bound in {'heat':[4,3,2,4,5,6],'regular':[5,6,6,7,6,7]}[r['path']]:
                future={}
                for (last,energy),(score,plan) in states.items():
                    for new,active in enumerate(choices):
                        n=len(active-choices[last]);cost=power[new]+charge*n
                        if n>limit or cost>bound or energy+cost>budget:continue
                        key=new,energy+cost;candidate=(score-metric[new],plan+(new,))
                        if key not in future or candidate<future[key]:future[key]=candidate
                states=future
            _,energy,sequence=min((score,spent,plan) for (last,spent),(score,plan) in states.items())
            self.assertEqual([int(next(full)['mask']) for _ in range(6)],list(sequence))
            self.assertEqual(values(r,'service_hours total_points kWh starts reached idle'),[
                sum(counts[q] for q in sequence),sum(points[q] for q in sequence),energy,
                sum(len(choices[b]-choices[a]) for a,b in zip((0,)+sequence,sequence)),len(set().union(*(choices[q] for q in sequence))),sequence.count(0)])
        self.assertFalse(list(full))
    def test_cohort_conservation(self):
        bysite=[[14,10,18,6],[8,23,10,8]]
        logs=iter(data('issues'));cells=iter(data('cohorts'))
        for r in data('EX-05'):
            stock=int(r['opening']);miss=area=peak=age=0;received=[0,0]
            for t,row in enumerate(m.fixture('EX-05','shocks'),1):
                x=next(logs)
                demand=[sum(seq[:t])-k for seq,k in zip(bysite,received)]
                stock+=([12,0,45,15] if r['stress']=='delay' else [12,20,25,15])[t-1]
                capacity=min(row['a_limit'],demand[0]),min(row['b_limit']//(2 if r['stress']=='half-B' else 1),demand[1])
                sent=[int(x[k]) for k in ['to_A','to_B']]
                self.assertTrue(all(0<=q<=a for q,a in zip(sent,capacity)))
                self.assertEqual(sum(sent),min(sum(capacity),max(0,stock-(int(r['reserve']) if t<4 else 0))))
                stock-=sum(sent);self.assertEqual(int(x['stock']),stock)
                for i,qty in enumerate(sent):
                    received[i]+=qty;done=received[i]
                    total=0
                    for h,ordered in enumerate(bysite[i][:t],1):
                        pending=max(0,ordered-done);done=max(0,done-ordered)
                        self.assertEqual(int(next(cells)['waiting']),pending)
                        if pending:age=max(age,t-h)
                        total+=pending
                        if t==h+1:miss+=pending
                    self.assertEqual(total,int(x['gap_'+'AB'[i]]))
                    peak=max(peak,total);area+=total
            self.assertEqual(values(r,'kit_hours peak_gap second_miss eligible worst_age'),[area,peak,miss,83,age])
        self.assertFalse(list(logs)+list(cells))
    def test_priority_cases(self):
        cases={mode:m.supply(0,'usual',mode,0) for mode in ['equal','gap','oldest']}
        self.assertEqual([r[1][0]['to_A'] for r in cases.values()],[6,9,9])
        self.assertEqual([q['second_miss'] for q,_log,_cohort in cases.values()],[int(x['second_miss']) for x in data('EX-05') if x['opening']=='0' and x['reserve']=='0' and x['stress']=='usual'])
        self.assertEqual((cases['gap'][0]['second_miss'],cases['oldest'][0]['second_miss']),(19,23))
    def test_manifest_locks(self):
        for t,ok in [(29,False),(30,True),(60,False)]:
            self.assertEqual(m.active(dict(ordered=30,canceled=60),t),ok)
        rows=m.fixture('FS-03','order_groups')
        for case in data('FS-03'):
            rate,t,k,f=[int(x) for x in values(case,'rate cut setup repeat')]
            bins=[t]+([t+f] if f else [])
            counts=Counter()
            for day in range(1,4):
                when={}
                for r in rows:
                    if r['day']!=day:continue
                    for lock in bins:
                        if r['ordered']<=lock<(r['canceled'] or 10**6):
                            when.setdefault(lock,[]).extend([r['canceled'] or 10**6]*r['count']);break
                    if not r['canceled']:counts['final']+=r['count']
                now=0
                for lock,q in sorted(when.items()):
                    counts['queue_min']+=max(0,now-lock)
                    now=max(now,lock)+k+math.ceil(len(q)/rate)
                    counts['batch']+=len(q);counts['discarded']+=sum(x<=180 for x in q)
                    if now<=180:counts['served']+=sum(x>180 for x in q)
            self.assertEqual(values(case,'batch discarded late unassigned queue_min final'),
                [counts['batch'],counts['discarded'],counts['final']-counts['served'],counts['final']+counts['discarded']-counts['batch'],counts['queue_min'],counts['final']])
    def test_retrofit_all_plans(self):
        paths=iter(data('paths'))
        for r in data('FS-04'):
            costs=[3100,4600,2500,1800,3350]
            grid={}
            for code in range(32):
                chosen=[j for j in range(5) if code&(1<<j)]
                cost=sum(costs[j] for j in chosen)+int(r['fee'])*(len(chosen)>1)
                if cost<=int(r['cap']):
                    grid[(cost,code)]=[sum([8000/e,12600/g,6000,5100,9000][j] for j in chosen) for g in (1,2) for e in (1,2)]
            winners=list(map(max,zip(*grid.values())))
            def score(key):
                a=grid[key]
                regret=max(i-j for i,j in zip(winners,a))
                return {'nominal':-a[0],'floor':-min(a),'regret':regret}[r['rule']]
            picked=min(grid,key=lambda k:(score(k),k))
            self.assertEqual(tuple(values(r,'capital mask')),picked)
            self.assertEqual(sum(score(k)==score(picked) for k in grid),int(r['ties']))
            for n,value in enumerate(grid[picked]):
                self.assertEqual(values(next(paths),'kWh avoided_cents regret'),[value,15*value,winners[n]-value])
        self.assertFalse(list(paths))
    def test_rebuild(self):
        self.assertEqual(sum(int(r['matched']) for r in data('controls')),576)
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'results';m.build(out)
            as_bytes=lambda p:{v.name:v.read_bytes() for v in p.iterdir()}
            self.assertEqual(as_bytes(out),as_bytes(m.D/'results'))
    def test_invalid(self):
        for fn,args in [(m.service,('heat',0,'x',1,1)),(m.supply,(0,'delay','equal',-1)),(m.meals,(0,60,24,0)),(m.lighting,(-1,0))]:
            with self.assertRaises(ValueError):fn(*args)
    def test_packet_and_charts(self):
        import publish_local,json,zipfile
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            publish_local.generate(p/'kit.zip',p/'index.html')
            self.assertEqual((p/'kit.zip').read_bytes(),(m.D/'Practice.zip').read_bytes())
            with zipfile.ZipFile(p/'kit.zip') as kit:
                self.assertEqual(set(kit.namelist()),set('capacity.csv lighting.csv order_groups.csv services.csv shocks.csv design.md learn.md'.split()))
                for f in kit.namelist():
                    self.assertNotIn(b'](',kit.read(f))
            page=(p/'index.html').read_text()
            self.assertEqual(page,(m.D/'dashboard.html').read_text())
            cases=json.loads(page.split('const cases=')[1].split(',$=id')[0])
            self.assertEqual([len(v['data']) for v in cases.values()],[108,54,72,27])
            for key,v in cases.items():
                for row in v['data'].values():
                    self.assertEqual(len(row['items']),{'EX-02':6,'EX-05':4,'FS-03':3,'FS-04':4}[key])
                    for title,details,bars in row['items']:
                        for label,num,cap in bars:self.assertTrue(0<=float(num)<=cap)
