from pathlib import Path
import tempfile,collections,zipfile,subprocess,sys,math,csv,io,unittest
import model as m
import practice
D=Path(__file__).resolve().parent
def table(name):return m.read(D/'results'/(name+'.csv'))
def by(rows,fields):
    grouped=collections.defaultdict(list)
    for r in rows:grouped[tuple(r[f] for f in fields.split())].append(r)
    return grouped

def reference(records,gate,policy,cart_duration=30):
    """Independent five-minute clock, brute-force per-person selection, no future queues."""
    shift=1080 if policy=='relief' else 960
    width=cart_duration if policy=='cart' else 45
    def first(ready,field):
        return min(ready,key=lambda v:(v[field],v['visit']),default=None)
    clean_free=desk_free=2880
    paid=[]
    for day in range(3,27):
        if all(v.get('audit') is not None for v in records):break
        cleaning=any(not v.get('clean') for v in records)
        kits=posts=audits=0
        for i in range(0,1440,5):
            t=(day-1)*1440+i
            if i%15==0:
                capacity=set(range(1,9))
                for v in records:
                    if v.get('room'):
                        end=v.get('post' if gate=='linked' else 'clean')
                        if end is None or end>t:capacity.remove(v['room'])
                waiting=sorted([v for v in records if v.get('placed')==None and v['arrival']<=t],
                              key=lambda v:(v['arrival'],v['visit']))
                for room,v in zip(sorted(capacity),waiting):
                    v.update(placed=t,room=room,clear=t+v['stay'],depart=t+v['stay']+max(v['forms'],v['transport']))
            if clean_free<=t and (420<=i<=900-width or 900<=i<=1380-width):
                u=first([v for v in records if v.get('depart') and v['depart']<=t and not v.get('start')],'depart')
                if u:
                    clean_free=t+width;u.update(start=t,clean=clean_free);kits+=1
            if t<desk_free or i%15 or not (480<=i<720 or 750<=i<shift):continue
            u=first([v for v in records if v.get('clean') and v['clean']<=t and not v.get('post')],'clean')
            if u:
                desk_free=t+15;u.update(post=desk_free);posts+=1
            elif i+30<=(720 if i<720 else shift):
                u=first([v for v in records if v.get('post') and v['post']<=t and not v.get('audit')],'post')
                if u:
                    desk_free=t+30;u.update(audit=desk_free);audits+=1
        wages=(shift-480)*256//480 if shift==960 else 352
        cost=25+wages+(616 if policy=='cart' else 520)*cleaning+5*kits+8*audits
        paid.append((day,posts,audits,kits,960*cleaning,shift-480,shift-510-posts*15-audits*30,cost))
    assert all(r.get('audit') for r in records)
    return paid

class Replay(unittest.TestCase):
    def test_packet(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'blank.zip'
            practice.create(p)
            self.assertEqual(p.read_bytes(),(D/'Rebuild.zip').read_bytes())
            with zipfile.ZipFile(p) as z:
                self.assertEqual(set(z.namelist()),set('opening.csv cash.csv arrivals.csv design.md learn.md start.py checksums.sha256'.split()))
                z.extractall(tmp)
            subprocess.check_call([sys.executable,'-B','start.py'],cwd=tmp)
    def test_events_from_packet(self):
        with zipfile.ZipFile(D/'Rebuild.zip') as z:
            def unpack(name):return list(csv.DictReader(io.StringIO(z.read(name+'.csv').decode())))
            h=by(unpack('opening'),'early');a=by(unpack('arrivals'),'seed');c=by(unpack('cash'),'early')
        keys='early n gate plan seed'
        exp=by(table('visits'),keys);days=by(table('days'),keys);runs=by(table('runs'),keys)
        self.assertEqual(len(exp),72)
        for key,rows in exp.items():
            e,n,g,p,s=key
            raw=h[e,]+[v for v in a[s,] if int(v['visit'][2:])<=int(n)]
            data=[{k:None if x=='' else x if k=='visit' else int(x) for k,x in v.items()} for v in raw]
            paid=reference(data,g,p)
            self.assertEqual(len(data),len(rows))
            for actual,r in zip(data,rows):
                for k,x in actual.items():
                    if k in ('early','seed'):continue
                    self.assertIsNotNone(x)
                    self.assertEqual(str(x),r[k],(key,actual['visit'],k))
            self.assertEqual(paid,[tuple(int(r[k]) for k in 'day post audit kits paid_clean_min paid_office_min idle_min total_usd'.split()) for r in days[key]])
            receipts=[int(v['posts'])*100 for v in c[e,]]+[x[1]*100 for x in paid]
            bills=[int(v['spent']) for v in c[e,]]+[x[-1] for x in paid]
            r,=runs[key]
            self.assertEqual(sum(bills),int(r['total_cost']))
            self.assertEqual(max([0]+[sum(bills[:j+1])-1800-sum(receipts[:j]) for j in range(len(bills))]),int(r['advance0']))
            self.assertEqual(sum(100 for _ in data),sum(receipts))
            wait=[v['placed']-v['arrival'] for v in data if v['visit'][0]=='N']
            self.assertEqual((sum(wait),sum(x>60 for x in wait),max(wait)),tuple(int(r[k]) for k in ('new_total','new_over60','new_max')))
    def test_double_use_and_shift(self):
        a=m.Record('a',0,placed=0,room=3,clear=10,depart=15)
        b=m.Record('b',10,placed=20,room=3,clear=30,depart=45)
        with self.assertRaisesRegex(ValueError,'double occupied'):m.run(([a,b],[]),[],'linked','base')
        with self.assertRaisesRegex(ValueError,'duplicate'):m.run(([a,a],[]),[],'linked','base')
        with self.assertRaisesRegex(ValueError,'arrival'):m.run(([],[]),[b],'linked','base')
        self.assertEqual([m.clean_time(i,45) for i in (855,856,875,1335,1340)],[855,900,900,1335,1860])
    def test_same_tick(self):
        h=m.load()[m.case(16)]
        cov=[m.Record('N102',2880,180,15,20),m.Record('N101',2880,180,15,20)]
        for g,expected in [('separate',[(1,2880),(2,2880),(3,2880)]),('linked',[(4,3375),(3,3390),(1,3405)])]:
            _,_,v=m.run(h,cov,g,'base')
            d={x.visit:(x.room,x.placed) for x in v}
            self.assertEqual([d[z] for z in ('L20','N101','N102')],expected)
        self.assertIsNone(cov[0].placed)
    def test_reproduce(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'replay'
            m.build(p)
            self.assertEqual({x.name for x in p.iterdir()},{x.name for x in (D/'results').glob('*.csv')})
            for f in p.iterdir():self.assertEqual(f.read_bytes(),(D/'results'/f.name).read_bytes(),f.name)
        self.assertEqual(len({(r['case'],r['policy']) for r in table('controls') if r['matched']=='13'}),1776)
    def test_all_balances(self):
        rows=table('runs')
        self.assertEqual(len(rows),9216)
        for r in rows:
            t={k:int(x) for k,x in r.items() if k not in ('plan','gate')}
            plan=r['plan']
            d=t['extra_days'];c=t['clean_days']
            self.assertTrue(3<=c<=d<=24)
            self.assertEqual(t['office_min'],d*(600 if plan=='relief' else 480))
            self.assertEqual(t['clean_min'],960*c)
            self.assertEqual(t['direct'],5*(t['new_n']+(t['early']==16))+8*(t['audited']-15))
            self.assertEqual(t['extra_cost'],281*d+520*c+t['direct']+96*(d if plan=='relief' else c if plan=='cart' else 0))
            self.assertEqual(t['total_cost']-t['extra_cost'],2219 if t['early']==16 else 2189)
            self.assertEqual(t['advance30'],t['total_cost']-1800)
            self.assertEqual(t['settled'],100*t['audited']-t['advance30'])
            self.assertEqual(t['by168'],int(t['last_min']<=10080))
            self.assertEqual(t['early_wait']+t['late_wait'],t['old_wait'])
            self.assertEqual(t['last_min']//1440,d+1)
    def test_estimates(self):
        d=by(table('runs'),'early n gate seed plan')
        paired=by(table('paired'),'early n seed')
        contrasts=by(table('contrasts'),'early n gate')
        self.assertEqual((len(d),len(paired),len(contrasts)),(9216,1536,12))
        def check(z,observations):
            avg=sum(observations)/256
            se=math.sqrt(max(0,sum(x*x for x in observations)-256*avg**2)/(256*255))
            for k,val in zip(('mean_min','mc_se','low','high','half1','half2'),
                          (avg,se,avg-1.96*se,avg+1.96*se,sum(observations[:128])/128,sum(observations[128:])/128)):
                self.assertAlmostEqual(float(z[k]),val,delta=6e-9)
            if 'screen' in z:
                self.assertEqual(z['screen'],'cart' if avg+1.96*se< -15 else 'relief' if avg-1.96*se>15 else 'unresolved')
        for r in table('interaction'):
            e,n=r['early'],r['n']
            streams=[str(i) for i in range(256)]
            series=[]
            for g in ('separate','linked'):
                p=[d[e,n,g,s,'cart'][0] for s in streams];q=[d[e,n,g,s,'relief'][0] for s in streams]
                def diff(field):return [int(x[field])-int(y[field]) for x,y in zip(p,q)]
                z,=contrasts[e,n,g]
                changes=[x/(3*int(n)) for x in diff('new_total')]
                check(z,changes);series.append(changes)
                for s,x in zip(streams,changes):
                    self.assertAlmostEqual(float(paired[e,n,s][0][g+'_min']),x,places=7)
                self.assertEqual(int(z['deadline_count']),sum(diff('by168')))
                self.assertAlmostEqual(float(z['late_pp']),sum(diff('new_over60'))*100/(3*int(n)*256))
                tie=float(z['tie_cart_day'])
                self.assertAlmostEqual(sum(diff('total_cost'))+(tie-96)*sum(int(x['clean_days']) for x in p),0,delta=0.00001)
            a,b=series
            check(r,[y-x for x,y in zip(a,b)])
            self.assertEqual(int(r['reversals']),sum(x*y<0 for x,y in zip(a,b)))
            self.assertEqual(int(r['strong']),sum(x*y<0 and min(abs(x),abs(y))>15 for x,y in zip(a,b)))
if __name__=='__main__':unittest.main()
