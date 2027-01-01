import unittest,csv,json,zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import groupby
import measure as m
def load(name):
    return m.read(m.D/'results'/(name+'.csv'))
class Inventory(unittest.TestCase):
    def test_rebuild(self):
        with TemporaryDirectory() as temp:
            out=Path(temp)/'clean'
            m.build(out)
            def byteset(path):return {f.name:f.read_bytes() for f in path.iterdir()}
            self.assertEqual(byteset(out),byteset(m.D/'results'))
        self.assertEqual([len(load(k)) for k in ('HG-01','HG-02','HG-04')],[96,99,75])
        self.assertEqual([r['settings'] for r in load('controls')],['24','15','36'])
    def test_display_by_intersections(self):
        jobs=m.inputs('HG-01','tasks')
        reduced={r['role']:set(r['reduced'].split()) for r in m.inputs('HG-01','matrix')}
        rr=iter(load('roles'));matrix=iter(load('matrix'))
        for r in load('HG-01'):
            sums=[0]*6
            g,h=int(r['gap']),int(r['keep'])
            for role in reduced:
                q=[x for x in jobs if x['role']==role]
                if r['order']=='reverse':q.reverse()
                a,b=[set(x['required'].split()) for x in q]
                u,v={'task':(a,b),'union':(a|b,a|b),'reduced':(reduced[role],reduced[role])}[r['mode']]
                overlap=max(h-g,0)
                newly=len(u)+len(v)-len(u&v)*(overlap>0)
                visible=(len(u)+len(v))*(4+h)-overlap*len(u&v)
                live=v|(u if overlap else set())
                possible=int(a<=u)+int(b<=live)
                missing=4*(len(a-u)+len(b-v))-min(4,overlap)*len((b-v)&u)
                active=4*(len(u-a)+len(v-b))+min(4,overlap)*len(u-v-b)
                idle=visible-active+missing-4*(len(a)+len(b))
                values=[possible,newly,active,idle,visible,missing]
                y=next(rr)
                self.assertEqual(y['role'],role)
                fields='possible opened active_extra idle_extra visible missing'.split()
                self.assertEqual([int(y[f]) for f in fields],values)
                sums=[i+j for i,j in zip(sums,values)]
                for job,shown in zip(q,[u,live]):
                    entry=next(matrix)
                    self.assertEqual(entry['task'],job['task'])
                    self.assertEqual(set(entry['at_open'].split()),shown)
                    self.assertEqual(set(entry['absent'].split()),set(job['required'].split())-shown)
            self.assertEqual([int(r[f]) for f in fields],sums)
            self.assertEqual(int(r['excess']),sums[2]+sums[3])
        self.assertFalse(list(rr)+list(matrix))
    def test_open_boundary(self):
        jobs,views=m.task_data()
        for x,y in ((0,19),(2,19),(3,12)):
            r=m.display(jobs,views,'source',2,'task',x)[0]
            self.assertEqual(r['opened'],y)
        self.assertEqual(m.display(jobs,views,'source',2,'reduced',0)[0]['possible'],3)
    def test_packet_bytes_and_retention(self):
        fixtures=[[0,5,10,20],[0,0,0,0],[10,21,None,None],[None]*4]
        trace=iter(load('transfers'))
        for r in load('HG-02'):
            remain=int(r['budget']);obs=[];ok=empty=0
            for i in ([4,3,2,1] if r['priority']=='late' else [1,2,3,4]):
                ticks=fixtures[i-1];v=[t for t in ticks if t is not None]
                if r['mode']=='raw':
                    packet=[dict(logger='L1',minute=i,tick=n,gyro=s) for n,s in enumerate(ticks)]
                else:
                    packet=[dict(minute=i,count=len(v),mean=sum(v)/len(v) if v else None)]
                    if r['mode']=='peak':packet[0]['peak']=max(v,default=None)
                length=len(json.dumps(packet,separators=(',',':')).encode())
                accept=length<=remain
                if accept:
                    remain-=length;ok+=1;obs+=v;empty+=int(not v)
                log=next(trace)
                self.assertEqual([int(log[k]) for k in ['minute','size','sent','remaining']],[i,length,int(accept),remain])
            self.assertEqual([int(r[k]) for k in ['used','packets','explicit_empty','unknown','retained','peak_fields','complete','complete_peak']],
                             [int(r['budget'])-remain,ok,empty,4-ok,len(obs),0 if r['mode']=='summary' else ok,int(ok==4),int(ok==4 and r['mode']!='summary')])
            self.assertEqual(r['available_mean'],str(sum(obs)/len(obs)) if obs else '')
        self.assertFalse(list(trace))
    def test_indivisible(self):
        for b,minutes in [(34,[]),(35,[2]),(36,[1]),(71,[1,2]),(142,[1,2,3]),(143,[1,2,3,4])]:
            log=m.transfer(m.ticks(),'summary',b,'early')[1]
            self.assertEqual([q['minute'] for q in log if q['sent']],minutes)
    def test_contract_intervals(self):
        records=load('log')
        self.assertEqual(len(records),3660)
        by_key={}
        for r in records:
            lim,d=int(r['limit']),int(r['day'])
            delay=100 if r['lag']=='never' else int(r['lag'])
            def supported(age):
                last=lim-age
                new=max(last,0)
                return d<=last or new+delay<=d<=new+lim
            valid=r['vendor']=='V1' and all(supported(age) for age in (10,20,45))
            self.assertEqual(r['complete'],str(int(valid)))
            if r['vendor']=='V2':self.assertEqual((r['deletion'],r['continuity']),('kind','unsigned'))
            if r['vendor']=='V3':self.assertEqual(r['access'],'commitment')
            if r['vendor']=='V4':self.assertEqual(r['continuity'],'absent')
            if r['vendor']=='V1':by_key.setdefault((r['limit'],r['lag']),[]).append(int(valid))
        for r in load('HG-04'):
            seq=by_key[r['limit'],r['lag']][:int(r['decision'])+1]
            runs=[v for v,it in groupby(seq)]
            self.assertEqual([int(r[x]) for x in ['complete','vendor_days','first_losses','recoveries']],
                             [seq[-1],sum(seq),int((1,0) in list(zip(seq,seq[1:]))),max(0,runs.count(1)-1)])
    def test_invalid(self):
        for fn,args in [(m.display,(*m.task_data(),'source',-1,'task',1)),(m.transfer,(m.ticks(),'raw',-1,'early')),(m.calendar,(*m.sources(),30,3))]:
            with self.assertRaises(ValueError):fn(*args)
    def test_inputs_only(self):
        from pack import pack
        with TemporaryDirectory() as temp:
            file=Path(temp)/'starter.zip'
            pack(file)
            self.assertEqual(file.read_bytes(),(m.D/'Practice.zip').read_bytes())
            with zipfile.ZipFile(file) as z:
                self.assertEqual(set(z.namelist()),set('learn.md design.md tasks.csv matrix.csv motion.csv commitments.csv files.csv'.split()))
                for name in z.namelist():
                    if name.endswith('.md'):self.assertNotIn(b'](',z.read(name))
                    else:
                        src,=list(m.P.glob('HG-*/inputs/'+name))
                        self.assertEqual(z.read(name),src.read_bytes())
    def test_figures(self):
        import chart,xml.etree.ElementTree as ET
        text=chart.render()
        self.assertEqual(text,(m.D/'contrast.svg').read_text())
        self.assertEqual([q.text for q in ET.fromstring(text).iter() if (q.text or '').isnumeric()],['0','74','10','6','31','25'])
