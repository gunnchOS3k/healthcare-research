"""Fictional missing-data exercises. Fixed grids, exact fractional comparisons."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse,csv,hashlib

HERE=Path(__file__).resolve().parent
GRID=(0,25,50,75,100)


def load(key,file,axes):
    path=HERE/key/'inputs'/file
    d={}
    with path.open() as f:
        for row in csv.DictReader(f):
            k=tuple(row[name] for name in axes)
            if k in d:
                raise ValueError('Duplicate '+str(k))
            d[k]={c:int(v) for c,v in row.items() if c not in axes}
            if min(d[k].values())<0:
                raise ValueError('Negative count')
    if set(d)!=set(product(*axes.values())):
        raise ValueError('Check expected groups')
    return d


def put(dest,name,cols,rows):
    with (dest/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(cols.split())
        for row in rows:
            writer.writerow([round(float(x),6) if isinstance(x,F) else x for x in row])


def ascertain(r,later):
    n=r['screened']-r['repeat_rows']-r['short_window']
    event,clear,u=[r[k] for k in ('documented_event','confirmed_clear','unknown')]
    x,y=r['found_event'],r['found_clear']
    if n<=u or n!=event+clear+u or x+y>u:
        raise ValueError('Unbalanced status ledger')
    return (n,event+x,u-x-y) if later else (n,event,u)


def rate(counts,p):
    n,x,u=counts
    return F(100*x,n-u) if p is None else F(100*x+p*u,n)


def changes(x,y):
    return int(x*y<0)


def panel(title,cells,x,y):
    svg=[f'<text x="{x}" y="{y}" font-size="18" font-weight="bold">{title}</text>',
         f'<text x="{x}" y="{y+26}">A down · B across</text>']
    for i,p in enumerate(GRID):
        svg.extend([f'<text x="{x+84+i*63}" y="{y+53}" text-anchor="middle">{p}%</text>',
                    f'<text x="{x}" y="{y+82+i*36}">{p}%</text>'])
        for j,q in enumerate(GRID):
            z=cells[p,q]
            fill='#cbe4df' if z>0 else '#f3d6c0' if z<0 else '#e0e6e9'
            a,b=x+54+j*63,y+61+i*36
            svg.extend([f'<rect x="{a}" y="{b}" width="61" height="34" fill="{fill}"/>',
                        f'<text x="{a+30}" y="{b+22}" text-anchor="middle">{float(z):+.2f}</text>'])
    return svg


def draw(dest,key,title,labels,values):
    shape=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 832 360" role="img" font-family="sans-serif" font-size="13" fill="#163847">',
           f'<title>{title}</title><rect width="100%" height="100%" fill="#ffffff"/>',
           f'<text x="20" y="30" font-size="21">{title}</text>']
    for i,k in enumerate(labels):
        shape+=panel(k,values[k],20+i*408,66)
    shape+=['<text x="20" y="338">A minus B in percentage points. Axis percentages apply only to unresolved records. Values rounded to two decimals.</text>','</svg>']
    (dest/(key+'.svg')).write_text('\n'.join(shape))


def followup(dest):
    raw=load('HQ-03','cohort.csv',dict(program='AB',channel=['phone','web']))
    rows=[]
    ledger=[]
    lattice=[]
    data={}
    for phase in ('Initial','Reconciled'):
        data[phase]={}
        for channel in ('Both','phone','web'):
            pair=[]
            for program in 'AB':
                group=[r for (arm,path),r in raw.items() if arm==program and channel in (path,'Both')]
                n,x,u=map(sum,zip(*(ascertain(r,phase=='Reconciled') for r in group)))
                pair.append((n,x,u))
                ledger.append([phase,channel,program,*[sum(r[k] for r in group) for k in ('screened','repeat_rows','short_window')],
                               n,n-u,x,n-x-u,u,F(100*u,n)])
            a,b=pair
            low,high=rate(a,0)-rate(b,100),rate(a,100)-rate(b,0)
            known=rate(a,None)-rate(b,None)
            for i,j in product(range(a[2]+1),range(b[2]+1)):
                gap=F(100*(a[1]+i),a[0])-F(100*(b[1]+j),b[0])
                lattice.append([phase,channel,i,j,gap,changes(known,gap)])
            for p,q in product(GRID,repeat=2):
                first,second=rate(a,p),rate(b,q)
                gap=first-second
                rows.append([f'{phase} {channel} A {p}% B {q}%',gap,first,second,known,low,high,a[2],b[2],changes(known,gap)])
                if channel=='Both':
                    data[phase][p,q]=gap
    put(dest,'HQ-03','setting gap_pp A_pct B_pct known_gap_pp min_gap_pp max_gap_pp missing_A missing_B sign_flip',rows)
    put(dest,'attrition','phase channel arm screened repeat short_window eligible known events clear unresolved missing_pct',ledger)
    put(dest,'assignments','phase channel extra_events_A extra_events_B gap_pp sign_flip',lattice)
    draw(dest,'HQ-03','Missing event share · both contact channels',list(data),data)


def collect(group):
    n,t,y=[sum(r[k] for r in group) for k in ('invited','returned','favorable')]
    if not 0<=y<=t<=n or t==0:
        raise ValueError('Impossible response counts')
    return n,t,y


def score(site,weight,p):
    pairs=[(t,100*y) if p is None else (n,100*y+p*(n-t)) for n,t,y in site]
    if weight=='Equal':
        return sum(F(k,d) for d,k in pairs)/len(pairs)
    return F(sum(k for d,k in pairs),sum(d for d,k in pairs))


def feedback(dest):
    raw=load('PE-01','survey.csv',dict(wave='12',site='AB',unit=['East','West']))
    for r in raw.values():
        collect([r])
    rows=[]
    ledger=[]
    data={'Equal':{},'Pooled':{}}
    for w in ('1','2','Both'):
        arms=[]
        for site in 'AB':
            units=[collect([r for (wave,s,k),r in raw.items() if k==unit and s==site and w in (wave,'Both')])
                   for unit in ('East','West')]
            arms.append(units)
            for label,(n,t,y) in zip(('East','West'),units):
                ledger.append([w,site,label,n,t,y,n-t,F(100*t,n),F(100*y,t),
                               F(100*t,sum(z[1] for z in units)),F(100*n,sum(z[0] for z in units))])
        a,b=arms
        for p,q in [(None,None),*product(GRID,repeat=2)]:
            for method in data:
                other='Pooled' if method=='Equal' else 'Equal'
                x,y=score(a,method,p),score(b,method,q)
                gap=x-y
                fixed=score(a,method,None)-score(b,method,None)
                label='Returns' if p is None else f'A {p}% B {q}%'
                rows.append([f'Wave {w} {method} {label}',gap,x,y,fixed,score(a,method,0)-score(b,method,100),
                             score(a,method,100)-score(b,method,0),changes(fixed,gap),
                             changes(score(a,other,p)-score(b,other,q),gap)])
                if w=='Both' and p is not None:
                    data[method][p,q]=gap
    put(dest,'PE-01','setting gap_pp A_pct B_pct returns_gap_pp min_gap_pp max_gap_pp missing_flip weight_flip',rows)
    put(dest,'representation','wave site unit invited returned favorable absent response_pct favorable_pct return_weight_pct invite_weight_pct',ledger)
    draw(dest,'PE-01','Missing favorable share · both waves',list(data),data)


def run(dest):
    for line in (HERE/'freeze.txt').read_text().splitlines()[1:]:
        digest,path=line.split()
        if hashlib.sha256((HERE/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Reconcile changed source '+path)
    dest.mkdir(exist_ok=True,parents=True)
    followup(dest)
    feedback(dest)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'results')
    run(p.parse_args().output)
