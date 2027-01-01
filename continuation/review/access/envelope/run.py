"""D01 deterministic adversarial widths. No probability assigned to combinations."""
import csv, hashlib, argparse
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parents[3]/'projects'/'PH-02'


def extrema(box):
    (nl,nh),(dl,dh),(gl,gh),(cl,ch)=box
    if nl<1 or any(a<0 or a>b for a,b in box):
        raise ValueError('Invalid interval')
    low=max(dl+cl,gl)
    high=min(dh+min(ch,gh),nh)
    if cl>gh or low>high:
        raise ValueError('No feasible table')
    xmin=max(0,low-gh)
    start=max(gl,cl)
    optimum=min(high,dh+start)
    xmax=optimum-start
    return (xmin,xmax),(F(xmin,nh),F(xmax,max(nl,optimum)))


def ranks(intervals):
    def place(k,own):
        return 1+sum((-pair[1-own],j)<(-intervals[k][own],k)
                     for j,pair in intervals.items() if j!=k)
    return {k:(place(k,1),place(k,0)) for k in intervals}


def retain(intervals,reference):
    def chosen(favor):
        return sorted(intervals,key=lambda k:(-intervals[k][int((k in reference)==favor)],k))[:len(reference)]
    return tuple(len(reference.intersection(chosen(f))) for f in (False,True))


def read(path):
    with path.open() as f:
        rows=list(csv.DictReader(f))
    out={r['GEO_ID']:r for r in rows}
    if len(rows)!=len(out):
        raise ValueError('Duplicate area')
    return out


def main(dest):
    for line in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        digest,path=line.split()
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Review source change '+path)
    z=read(SOURCE/'tracts.csv')
    b=read(ROOT.parent/'B28003.csv')
    atlas=read(SOURCE/'results/atlas.csv')
    original={k for k,r in atlas.items() if int(r['point_joint_rank'])<=10}
    def bounds(k,width):
        band=[]
        for row,t,l in ((z[k],1,1),(z[k],1,11),(z[k],2,4),(b[k],3,4)):
            x,m=[int(row[f'B2800{t}_{v}{l:03d}']) for v in ('E','M')]
            if min(x,m)<0:
                raise ValueError('Negative estimate or margin')
            radius=int(width*m)
            band.append((max(1 if not band else 0,x-radius),x+radius))
        return extrema(band)
    dest.mkdir(parents=True,exist_ok=True)
    with (dest/'summary.csv').open('w') as a,(dest/'support.csv').open('w') as f:
        summary=csv.writer(a,lineterminator='\n')
        detail=csv.writer(f,lineterminator='\n')
        summary.writerow('width metric total_min total_max guaranteed possible fixed_joint_min fixed_joint_max own_min own_max'.split())
        detail.writerow('width metric GEO_ID lower upper best_rank worst_rank'.split())
        refs={}
        for width in (F(0),F(1,4),F(1,2),F(1)):
            sets={k:bounds(k,width) for k in atlas}
            totals=[sum(s[0][i] for s in sets.values()) for i in range(2)]
            for m,label in enumerate(('count','fraction')):
                iv={k:v[m] for k,v in sets.items()}
                rr=ranks(iv)
                if not width:
                    refs[m]={k for k,r in rr.items() if r[0]<=10}
                summary.writerow([width,label,*totals,sum(x[1]<=10 for x in rr.values()),sum(x[0]<=10 for x in rr.values()),
                                  *retain(iv,original),*retain(iv,refs[m])])
                for k in sorted(iv):
                    detail.writerow([width,label,k,*iv[k],*rr[k]])


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--output',type=Path,default=ROOT)
    main(cli.parse_args().output)
