import hashlib,unittest,itertools,tempfile
from stress import D,F,read,load,local,assess,run,dec,contrast,MODES,Path
def joint(n):
    # Counts in six cells, device present/absent crossed with broadband, dial-only, other
    for cuts in itertools.combinations(range(n+5),5):
        v=(-1,)+cuts+(n+5,)
        c,w,z,r,s,t=[b-a-1 for a,b in zip(v,v[1:])]
        # Last aggregate group can have an arbitrary split between access and no access.
        for i in range(z+t+1):
            vals=(n,r+s+t,n,w+s,c+r,i,z+t-i,n,c+w+z,w,c,z,r+s+t)
            keys=('1_001','1_011','2_001','2_003','2_004','2_012','2_013','3_001','3_002','3_003','3_004','3_005','3_006')
            yield {'B2800'+k[0]+'_E'+k[-3:]:v for k,v in zip(keys,vals)},s+t
class Sensitivity(unittest.TestCase):
    def test_digest(self):
        for line in (D/'stress-inputs.sha256').read_text().splitlines():
            h,path=line.split()
            self.assertEqual(h,hashlib.sha256((D/path).read_bytes()).hexdigest())
    def test_cell_enumeration(self):
        for idx in (7,49,111):
            r=list(joint(5))[idx][0]
            for k in list(r):
                r[k.replace('_E','_M')]=8 if k.endswith('001') else (0 if idx==49 else 4)
            for c in (2,5,8):
                all_valid=[]
                for n in range(3,8):
                    for v,x in joint(n):
                        if all(abs(v[k]-r[k])<=r[k.replace('_E','_M')]//4 for k in v):
                            all_valid.append((F(min(n,c)*x,n),n,x))
                self.assertEqual(local(r,'vary',c),(min(all_valid),max(all_valid),len({z[1] for z in all_valid})))
    def test_rivals(self):
        sets={i:(F(i%3,3),F(2*i+5,4)) for i in range(6)}
        points={i:sum(t)/2 for i,t in sets.items()}
        for k in (1,3,5):
            choices=list(itertools.combinations(sets,k))
            def scores(a):return [sum(row[i] for i in a) for row in itertools.product(*sets.values())]
            reality={s:scores(s) for s in choices}
            best=[max(v) for v in zip(*reality.values())]
            worst={s:max(x-y for x,y in zip(best,reality[s])) for s in choices}
            selected=dec.minimax(sets,points,[k])[k]
            self.assertEqual(worst[selected],min(worst.values()))
            for s in choices:
                delta=[v-u for u,v in zip(reality[selected],reality[s])]
                self.assertEqual(contrast(sets,selected,s),(min(delta),max(delta)))
    def test_reloaded(self):
        ends=read(D/'stress/endpoints.csv');self.assertEqual(len(ends),453*3)
        for label,p in load()[0].items():
            for mode in MODES:
                band={}
                for r in ends:
                    if (r['frame'],r['mode'])!=(label,mode):continue
                    for which in ('low','high'):
                        n,x=int(r[which+'_n']),int(r[which+'_x'])
                        self.assertEqual(F(r[which]),F(x*min(n,100),n))
                    band[r['GEO_ID']]=F(r['low']),F(r['high'])
                self.assertEqual(set(p),set(band))
                rows,pair=assess(label,p,mode,band)
                for output,data in (('contrast',[pair]),('risk',rows)):
                    saved=[list(r.values()) for r in read(D/('stress/'+output+'.csv')) if (r['frame'],r['mode'])==(label,mode)]
                    self.assertEqual(saved,[list(map(str,x)) for x in data])
    def test_regenerate(self):
        with tempfile.TemporaryDirectory() as folder:
            run(Path(folder))
            self.assertEqual({p.name:p.read_bytes() for p in Path(folder).glob('*.csv')},
                             {p.name:p.read_bytes() for p in (D/'stress').glob('*.csv')})
