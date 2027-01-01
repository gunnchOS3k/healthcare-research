"""Independent replay of the readiness study from the three source fixtures."""
import csv
from fractions import Fraction as F
import hashlib
from itertools import product
from math import ceil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = ROOT / 'readiness'
TEAMS = 'ABC'
SHIFTS = ('day','evening','night')
FIXES = ('None','Support','Restore','Both')


def read(f):
    with f.open(newline='') as stream:
        return list(csv.DictReader(stream))


def load(key,filename):
    rows = read(PREV/key/'inputs'/(filename+'.csv'))
    values = {r['team']:{k:int(v) for k,v in r.items() if k!='team'} for r in rows}
    if sorted(values)!=list(TEAMS) or len(rows)!=3 or any(min(r.values())<0 for r in values.values()):
        raise ValueError('Invalid input teams or counts')
    return values


def inputs():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, path = line.split(maxsplit=1)
        if hashlib.sha256((HERE/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Changed input '+path)
    return load('HS-03','teams'),load('HW-04','roster'),load('DH-04','network')


def replay(h,w,d):
    def score(t,q,weight,upper,weeks=0):
        data=[]
        for r in (h[k] for k in TEAMS):
            n,m=r['eligible'],r['quality_checked']
            if n<=0 or m<=0 or r['training_recorded']+r['training_missing']>n or r['quality_pass']>m:
                raise ValueError('Inconsistent training or quality count')
            x=min(F(1),F(r['training_recorded']+upper*r['training_missing'],n)+F(weeks,20))
            y=min(F(1),F(r['quality_pass'],m)+F(weeks,20))
            lag=max(0,ceil((t-100*x)/5),ceil((q-100*y)/5))
            data.append((x*100,y*100,weight*x+(100-weight)*y,lag))
        return data

    def chosen(data,flags):
        ordered=sorted(range(3),key=lambda i:-data[i][2])
        top=ordered[0]+1
        first=next((i+1 for i in ordered if flags[i]),0)
        return top,first,int(first!=0 and first!=top)

    def roster(need,count,loss,night):
        # List all marginal fills first. A gap of two has first and second priority layers.
        gaps={(k,s):max(0,need-w[k][s]+int(loss==k+' '+s)) for s in SHIFTS for k in TEAMS}
        fill=[cell for level in range(need,0,-1) for cell,gap in gaps.items()
              if gap>=level and (night or cell[1]!='night')][:count]
        left={cell:gap-fill.count(cell) for cell,gap in gaps.items()}
        ok=[int(sum(left[k,s] for s in SHIFTS)==0) for k in TEAMS]
        return ok,fill,left

    def web(s,c,l,fix):
        low_support,low_link=set(),set()
        for k in TEAMS:
            r=d[k]
            if not (0<=l<=r['success']<=r['total'] and r['total']>0):
                raise ValueError('Invalid network counts')
            if r['support']+int(k=='B' and fix in ('Support','Both'))<s:
                low_support.add(k)
            hits=r['success']-l+5*int(k=='A' and fix in ('Restore','Both'))
            if hits<ceil(F(c*r['total'],100)):
                low_link.add(k)
        held=low_support|low_link
        return [int(k not in held) for k in TEAMS],len(low_support),len(low_link),sum(d[k]['offline_tasks'] for k in held)

    tables={key:[] for key in ('HS-03','scores','HW-04','coverage','DH-04','combined')}
    for t,q,b,u in product((85,80,95),(80,95,70),(50,25,75),(0,1)):
        label=f'Train {t} quality {q} weight {b} missing '+('pass' if u else 'fail')
        data=score(t,q,b,u)
        flags=[int(not r[3]) for r in data]
        tables['HS-03'].append([label,sum(flags),max(r[3] for r in data),*chosen(data,flags),*flags])
        tables['scores'].extend([[label,k,*map(float,r)] for k,r in zip(TEAMS,data)])
    for n,r,a,z in product((1,2),range(4),('None','A night','B evening'),(1,0)):
        label=f'Need {n} relief {r} absent {a} night relief {z}'
        flags,fill,left=roster(n,r,a,z)
        tables['HW-04'].append([label,sum(v>0 for v in left.values()),sum(left.values()),len(fill),sum(flags),*flags])
        tables['coverage'].extend([[label,*k,fill.count(k),v] for k,v in left.items()])
    for s,c,l,f in product((2,1,3),(95,90,99),(0,3),FIXES):
        flags,x,y,v=web(s,c,l,f)
        tables['DH-04'].append([f'Support {s} link {c} loss {l} fix {f}',sum(flags),x,y,v,*flags])
    for r,f,u,t in product((0,1),FIXES,(0,1),(0,2)):
        data=score(85,80,50,u,t)
        flags=[int(not state[3] and staff and link) for state,staff,link in
               zip(data,roster(1,r,'None',1)[0],web(2,95,0,f)[0])]
        tables['combined'].append([f'Relief {r} fix {f} upper {u} weeks {t}',sum(flags),*chosen(data,flags),*flags])
    log=[]
    for key,rows in tables.items():
        path=PREV/'results'/(key+'.csv')
        saved=read(path)
        if [list(x.values()) for x in saved]!=[list(map(str,x)) for x in rows]:
            raise ValueError('Failed full-row match '+key)
        lab=ROOT/'labs'/key/'comparison.csv'
        if '-' in key and lab.read_bytes()!=path.read_bytes():
            raise ValueError('Lab copy disagrees '+key)
        log.append(dict(table=key,rows=len(rows),fields=len(saved[0]),lab_rows=len(rows) if '-' in key else 0))
    return log
