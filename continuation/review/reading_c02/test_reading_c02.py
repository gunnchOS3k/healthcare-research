"""Independent spectral-window, normal-equation, decision and file checks."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product,combinations
from math import cos,sin,pi,sqrt
from operator import mul
from pathlib import Path
from tempfile import TemporaryDirectory
import csv,importlib.util,unittest

HERE=Path(__file__).resolve().parent
def read(path):
    with (HERE/path).open(newline='') as f:
        return list(csv.DictReader(f))
def table(key):
    return read('results/'+key+'.csv')
def dot(x,y):
    return sum(map(mul,x,y))
def vector(spec,loss,scale):
    a,b,direction=spec
    if a==-1:
        offsets=[0]*8
    elif a==-2:
        offsets=[0,1]*4
    else:
        offsets=[0]*8
        offsets[a]=1
        offsets[b]=direction
    offsets=offsets*4
    retained=[k for k in range(32) if loss!='drop'+str(k%4)]
    sample=[10*j+offsets[j] for j in retained]
    times=tuple((scale*offsets[j]+10*j)/80 for j in retained)
    return sample,times

def window(indices):
    distances=Counter(j-i for i,j in combinations(indices,2))
    n=len(indices)
    return [(n+2*sum(weight*cos(pi*d*distance/160) for distance,weight in distances.items()))/n**2
            for d in range(1,159)]

@lru_cache(None)
def columns(times):
    rows=[]
    for k in range(1,80):
        a=[cos(k*t*pi/2) for t in times]
        b=[sin(k*t*pi/2) for t in times]
        ca=[v-sum(a)/len(times) for v in a]
        cb=[v-sum(b)/len(times) for v in b]
        aa,bb,ab=dot(ca,ca),dot(cb,cb),dot(ca,cb)
        rows.append((a,b,aa,bb,ab,aa*bb-ab*ab))
    return rows

def fit(times,values):
    n=len(values)
    v=[z-sum(values)/n for z in values]
    power=dot(v,v)
    distance=[]
    projected=[]
    rank=[]
    for c,s,cc,ss,cs,det in columns(times):
        x=dot(c,v)
        y=dot(s,v)
        projected.append(round(x*x+y*y,8))
        if max(cc,ss)<1e-18:
            score=0
            rank.append(0)
        elif det<1e-10:
            score=x*x/cc if cc>=ss else y*y/ss
            rank.append(1)
        else:
            score=(x*x*ss+y*y*cc-2*x*y*cs)/det
            rank.append(2)
        distance.append(sqrt(max(0,power-score)/n))
    p,q=sorted(distance)[:2]
    group=[k for k in range(79) if distance[k]<=p+1e-9]
    top=max(projected)
    hits=[k for k,x in enumerate(projected) if x==top]
    return [tuple((k+1)/4 for k in c) for c in (hits,group)]+[rank[group[0]],p,q]

def decode(s):
    return tuple(map(float,s.split('|')))

class C02(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=defaultdict(list)
        for row in read('../../movement/WR-02/inputs/signals.csv'):
            cls.data[row['trace']].append(float(row['value']))
        cls.labels={r['trace']:int(r['truth']) for r in read('../../movement/WR-02/inputs/labels.csv')}
        cls.specs={'regular':(-1,-1,0),'odd':(-2,-2,1),'sparse':(2,6,1),'selected':(0,1,-1)}

    def test_alias_window(self):
        sets=table('window')
        ranks=[]
        for row in sets:
            spec=tuple(int(row[k]) for k in ('r','s','direction'))
            maximum=[]
            fourth=[]
            for loss in ('none','drop0','drop1','drop2','drop3'):
                samples,t=vector(spec,loss,1)
                self.assertTrue(min(samples)>=0 and max(samples)<320)
                self.assertEqual(len(samples),len(set(samples)))
                self.assertEqual(len(samples),32 if loss=='none' else 24)
                w=window(samples)
                self.assertAlmostEqual(max(w),float(row[loss]),places=9)
                maximum.append(max(w))
                fourth.extend(x*x for x in w)
            rank=tuple(round(x,10) for x in (max(maximum),sum(maximum),sum(fourth)))
            self.assertEqual(rank,tuple(map(float,list(row.values())[3:6])))
            if spec[0]>=0:
                ranks.append(rank+spec)
        self.assertEqual(ranks,sorted(ranks))
        self.assertEqual({r[3:] for r in ranks},{(i,j,s) for i,j in combinations(range(8),2) for s in (-1,1)})
        self.assertEqual(sum(x[:3]==ranks[0][:3] for x in ranks),16)
        self.assertEqual(ranks[0][3:],self.specs['selected'])

    def test_estimates_and_release(self):
        scores=defaultdict(Counter)
        details=defaultdict(dict)
        for r in table('traces'):
            name,loss,scale,trace=list(r.values())[:4]
            timescale=float(scale)
            samples,t=vector(self.specs[name],loss,timescale)
            observed=[self.data[trace][i] for i in samples]
            proj,peaks,rank,a,b=fit(t,observed)
            truth=self.labels[trace]
            self.assertEqual(int(r['truth_hz']),truth)
            self.assertEqual((proj,peaks,rank),(decode(r['projected_hz']),decode(r['fit_hz']),int(r['first_rank'])))
            self.assertAlmostEqual(a,float(r['best_rms']),places=8)
            self.assertAlmostEqual(b,float(r['second_rms']),places=8)
            key=name,loss,scale
            for field,z in [('projection',proj),('fit',peaks)]:
                tag='ties' if len(z)>1 else 'hits' if abs(z[0]-truth)<=.25 else 'wrong'
                scores[key][field+'_'+tag]+=1
            scores[key]['deficient_unique']+=int(rank<2 and len(peaks)==1)
            details[name,loss,trace][timescale]=(peaks,rank,(b-a-1e-9)/2)
        self.assertEqual((len(details),len(scores)),(800,80))
        for r in table('comparison'):
            count=scores.pop(tuple(r.values())[:3])
            for column in list(r)[6:]:
                self.assertEqual(count[column],int(r[column]))
        self.assertFalse(scores)
        released=table('releases')
        self.assertEqual(len(released),160)
        for r in released:
            good=bad=0
            for name,truth in self.labels.items():
                vals=details[r['schedule'],r['loss'],name]
                candidates=[vals[1]] if r['clocks']=='exact' else [vals[s] for s in (1,.5,1.5)]
                winner=candidates[0][0]
                if len(winner)!=1 or any(p!=winner or rank<2 or d<=float(r['extra_rms']) for p,rank,d in candidates):
                    continue
                error=abs(winner[0]-truth)>.25
                bad+=error
                good+=not error
            self.assertEqual([40,bad+good,good,bad,40-bad-good],list(map(int,list(r.values())[4:])))

    def test_other_first_place_options(self):
        full=[]
        gapped=[]
        used=set()
        for r in table('tied_schedules'):
            spec=tuple(int(r[k]) for k in ('r','s','direction'))
            loss=r['loss']
            used.add((spec,loss))
            sample,t=vector(spec,loss,1)
            a=b=c=issued=wrong=0
            for trace,signal in self.data.items():
                _,winner,rank,x,y=fit(t,[signal[i] for i in sample])
                if len(winner)>1:
                    c+=1
                    continue
                miss=abs(winner[0]-self.labels[trace])>.25
                a+=not miss
                b+=miss
                if rank==2 and y-x>.100000001:
                    issued+=1
                    wrong+=miss
            self.assertEqual([a,b,c,issued,wrong],list(map(int,list(r.values())[4:])))
            (full if loss=='none' else gapped).append((a,issued))
        self.assertEqual(len(used),80)
        self.assertEqual((min(full),max(full)),((40,14),(40,19)))
        self.assertEqual((min(gapped)[0],max(gapped)[0]),(32,40))

    def test_practice_and_controls(self):
        rows=table('practice')
        ticks=[v for i in range(4) for v in [80*i+j for j in (1,9,20,30,40,50,60,70)]]
        self.assertEqual([int(r['actual_tick']) for r in rows],ticks)
        for k in ('signal_A','signal_B'):
            p,w,r,b,c=fit(tuple(i/80 for i in ticks),[float(y[k]) for y in rows])
            self.assertEqual((p,w,r,c-b>.100000001),((11.,),(3.,),2,k=='signal_B'))
        self.assertEqual([int(r['checked']) for r in table('controls')],[12,480,54,2160])

    def test_rebuild(self):
        spec=importlib.util.spec_from_file_location('c02_run',HERE/'run_c02.py')
        program=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(program)
        with TemporaryDirectory(dir=HERE) as td:
            program.save(Path(td))
            snapshot=lambda path:{p.name:p.read_bytes() for p in path.glob('*.csv')}
            self.assertEqual(snapshot(Path(td)),snapshot(HERE/'results'))

if __name__=='__main__':
    unittest.main()
