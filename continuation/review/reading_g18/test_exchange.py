"""Cross-check using explicit hour sets and append-only appointment lists."""
import unittest, tempfile, csv, hashlib
from pathlib import Path
import offers as o

def read(file):
    return list(csv.DictReader(file.read_text().splitlines()))

def calendar(s,policy):
    b,r,delay,h,w=s
    blocked=set(range(h,h+w))
    calendar={'A':[],'B':[(b,0)]}
    roads=set()
    out=[]
    for row in read(o.INPUT):
        t=int(row['hour'])
        d=int(row['duration'])
        origin=row['site']
        def available(site,arrive):
            for x in range(arrive,100):
                if all(x>=end for end,_ in calendar[site]) and (site=='A' or blocked.isdisjoint(range(x,x+d))):
                    return x
            raise ValueError('calendar exceeded')
        site=origin
        at=available(site,t)
        exit_at=''
        call=0
        if site=='A' and policy!='local':
            go=next(i for i in range(t,100) if roads.isdisjoint(range(i,i+2*r)))
            promise=go+r
            if promise<at and all(delivery>t or end<=promise for end,delivery in calendar['B']):
                if policy=='physical' or blocked.isdisjoint(range(promise,promise+d)):
                    call=int(policy in ('confirm','slower'))
                    go+=int(policy=='slower')
                    actual=available('B',go+r)
                    if not call or actual==go+r<at:
                        site,at,exit_at='B',actual,go
                        roads.update(range(go,go+2*r))
        calendar[site].append((at+d,t+delay if origin=='B' else t))
        out.append((site,at,exit_at,call))
    return out

class Transfer(unittest.TestCase):
    def test_frozen(self):
        for file in ('inputs.sha256','proof.sha256'):
            for line in (o.D/file).read_text().splitlines():
                expected,name=line.split('  ')
                self.assertEqual(hashlib.sha256((o.D/name).read_bytes()).hexdigest(),expected)
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as name:
            o.build(Path(name))
            for file in ('example.csv','schedules.csv'):
                self.assertEqual((Path(name)/file).read_bytes(),(o.D/file).read_bytes())
    def test_reference(self):
        prior=read(o.BASE)
        self.assertEqual(len(prior),720)
        n=0
        for s in o.settings():
            if s[-1]:continue
            for k,m in [('report','prior'),('local','local')]:
                raw=[x for x in prior if x['rule']==k and tuple(int(x[j]) for j in ['opening_h','trip_h','lag_h'])==s[:3]]
                rows=o.replay(s,m,o.jobs())
                for key in ('id','destination','start','finish','wait','departed'):
                    self.assertEqual([str(r[key]) for r in rows],[r[key] for r in raw])
                n+=len(raw)
        self.assertEqual(n,480)
    def test_reconstruction(self):
        cases=list(o.settings())
        self.assertEqual(len(set(cases)),312)
        for s in cases:
            for policy in o.RULES:
                rows=o.replay(s,policy,o.jobs())
                self.assertEqual([(r['destination'],r['start'],r['departed'],r['check']) for r in rows],calendar(s,policy),(s,policy))
                self.assertEqual([x['id'] for x in rows],list(range(1,11)))
                res=o.summary(rows)
                self.assertEqual(res['wait'],res['A']+res['B'])
                for x in rows:
                    self.assertEqual(x['finish']-x['start'],x['duration'])
                    self.assertGreaterEqual(x['wait'],0)
                    self.assertEqual(x['failed'],int(x['move'] and x['start']>x['departed']+s[1]))
                    if x['destination']=='B':
                        self.assertTrue(set(range(s[3],s[3]+s[4])).isdisjoint(range(x['start'],x['finish'])))
                for col in ('A','B'):
                    group=[x for x in rows if x['destination']==col]
                    self.assertTrue(all(x['finish']<=y['start'] for x,y in zip(group,group[1:])))
    def test_decoder(self):
        for a in (0,1):
            for b in (0,1):
                self.assertIs(o.decode(1,'slot',a,b),bool(a*b))
                self.assertIs(o.decode(2,'slot',a*b,b),bool(a*b))
        for fields in [(1,'slot',9999,1),(1,'slot',None,1),(1,'slot',0,None),
                       (1,'hours',1,1),(2,'slot',1,0),(3,'slot',1,1),(1,'slot',True,1)]:
            self.assertIsNone(o.decode(*fields))
        self.assertIs(o.decode(1,'slot',0,1),False)
    def test_messages(self):
        a=read(o.D/'schedules.csv')
        self.assertEqual(len(a),1560)
        for k,expect in zip(o.RULES,[(0,0,0,0,0,0),(338,185,96,122,33,0),(277,117,0,117,0,0),(162,0,0,0,0,395),(110,0,0,0,0,445)]):
            group=[r for r in a if r['rule']==k]
            self.assertEqual(tuple(sum(int(r[c]) for r in group) for c in ('move','failed','gap','hidden','both','check')),expect)
        rows=[r for s in o.settings() for r in o.replay(s,'physical',o.jobs()) if r['move']]
        self.assertEqual(sum(1 for r in rows if not r['staff'] and not r['failed']),0)
        self.assertEqual(sum(1 for r in rows if r['staff'] and r['failed']),89)
    def test_primary(self):
        s=(0,1,2,3,3)
        v=[o.summary(o.replay(s,k,o.jobs())) for k in o.RULES]
        self.assertEqual([(x['A'],x['B']) for x in v],[(35,13),(23,22),(35,13),(35,13),(35,13)])
        a=read(o.D/'schedules.csv')
        pairs=zip(*( [int(x['wait']) for x in a if x['rule']==k] for k in ('physical','mapped')))
        diff=[x-y for x,y in pairs]
        self.assertEqual((sum(x>0 for x in diff),diff.count(0),sum(x<0 for x in diff)),(45,230,37))
    def test_denominator(self):
        self.assertEqual((528+680,round(100*680/1209,1),round(100*680/1208,1)),(1208,56.2,56.3))
    def test_blind_package(self):
        from practice import practice
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)/'trial.zip'
            practice(path)
            self.assertEqual(path.read_bytes(),(o.D/'Practice.zip').read_bytes())
            with ZipFile(path) as z:
                self.assertEqual(z.namelist(),['first.md','requests.csv','worksheet.csv'])
                rows=list(csv.reader(z.read('worksheet.csv').decode().splitlines()))
                self.assertEqual(len(rows),51)
                self.assertTrue(all(len(r)==13 and not any(r[3:]) for r in rows[1:]))
