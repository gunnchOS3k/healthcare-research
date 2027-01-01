"""Read-only default. Supply the raw public file to independently verify the stored subset."""
import csv, hashlib, sys
from fractions import Fraction
from pathlib import Path

base=Path(__file__).resolve().parent
src=base.parents[2]/'projects'/'PH-02'
def index(rows):
    out={}
    for r in rows:
        key=r['GEO_ID']
        assert key not in out
        out[key]=r
    return out

def data(path):
    with path.open() as f:
        return index(csv.DictReader(f))

z=data(src/'tracts.csv')
other=base/'B28003.csv'
if len(sys.argv)>1:
    path=Path(sys.argv[1])
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='6f20d243c9ffc1a437de690d8c420e324c2254c68a14b81bc64307a1c30b58b5'
    with path.open(encoding='latin1') as f:
        d=index(row for row in csv.DictReader(f,delimiter='|') if row['GEO_ID'].startswith(('1400000US18089','1400000US18091','1400000US18127')))
    assert z.keys()==d.keys()
    if not other.exists():
        with other.open('x') as out:
            writer=csv.DictWriter(out,next(iter(d.values())).keys(),lineterminator='\n')
            writer.writeheader()
            writer.writerows(d[k] for k in sorted(d))
    assert data(other)==d
b=data(other)
assert z.keys()==b.keys() and len(z)==206
est={}
for k,r in z.items():
    n,c,dial,cb,no_sub,none=[int(b[k]['B28003_E00'+str(i)]) for i in range(1,7)]
    broad=int(r['B28002_E004'])
    assert n==int(r['B28001_E001'])==int(r['B28002_E001'])==c+none
    assert none==int(r['B28001_E011']) and c==dial+cb+no_sub
    gap=n-broad
    both=none-(broad-cb)
    assert min(cb,c-cb,broad-cb,both)>=0
    assert max(0,none+gap-n)<=both<=min(none,gap)
    if n:
        est[k]=(n,none,gap,both)
assert len(est)==201
N,D,B,X=map(sum,zip(*est.values()))
print('Tracts, households, device gap, broadband gap, derived overlap',len(est),N,D,B,X)
print('Which missing-device households have broadband? Aggregate count',D-X)
print('Above both',sum(n*D<d*N and n*B<v*N for n,d,v,x in est.values()))
atlas=data(src/'results/atlas.csv')
assert atlas.keys()==est.keys()
def order(metric):
    return sorted(est,key=lambda k:(-metric(*est[k]),k))
joint=order(lambda n,d,v,x:min(Fraction(d,n*D),Fraction(v,n*B)))
assert joint==sorted(atlas,key=lambda k:int(atlas[k]['point_joint_rank']))
assert sum(int(r['both_max']) for r in atlas.values())==16071
def select(field,t):
    return {k for k in atlas if int(atlas[k][field+'_rank'])<=t}
for t,comparisons in [(5,[5,5,3,4]),(10,[7,8,6,8]),(20,[15,17,10,16])]:
    fixed=set(joint[:t])
    assert [len(fixed&select(f,t)) for f in ['point_broadband','point_device','lower_joint','upper_joint']]==comparisons
    print('List size',t,'original selected overlap count',sum(est[k][3] for k in fixed))
    for label,func in [('share',lambda n,d,v,x:Fraction(x,n)),('count',lambda n,d,v,x:x)]:
        chosen=order(func)
        print(label,'shared IDs',len(fixed&set(chosen[:t])),'derived households',sum(est[k][3] for k in chosen[:t]),
              'cutoff tie',func(*est[chosen[t-1]])==func(*est[chosen[t]]))
        if t==10:
            print(label,'top ten',*chosen[:10])
print('Continuous across original three views',len(set(joint[:10])&select('lower_joint',10)&select('upper_joint',10)))
print('Additional over either list',sorted(set(joint[:10])-select('point_device',10)-select('point_broadband',10)))
paper=(src/'D01.md').read_text()
print('Title incl identifier',len(paper.splitlines()[0][2:]),'abstract tokens by spaces',len(paper.split('## Abstract')[1].split('## Introduction')[0].split()),'before references',len(paper.split('## References')[0].split()))
