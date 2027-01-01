"""PE-01. Exact conditional uncertainty remaining at fixed verification effort."""
from fractions import Fraction as F
from itertools import product
from common import SURVEY, check, read, fmt

BUDGETS = (0,20,50,100,150,200)
METHODS = ('Equal','Pooled')


def data():
    r = read(SURVEY/'PE-01'/'inputs'/'survey.csv')
    check(len({(x['wave'],x['site'],x['unit']) for x in r})==len(r)==8,'Missing strata')
    result = {}
    for wave in ('1','2','Both'):
        cells = {}
        for site,unit in product('AB',('East','West')):
            items = [x for x in r if (wave=='Both' or x['wave']==wave) and x['site']==site and x['unit']==unit]
            n,t,y = [sum(int(a[key]) for a in items) for key in ('invited','returned','favorable')]
            check(0<=y<=t<=n and t>0,'Survey denominator')
            cells[site+'_'+unit]=(n,t,y)
        result[wave] = cells
    return result


def rate(cells,site,method,assumed=None):
    pairs = [(t,100*y) if assumed is None else (n,100*y+assumed*(n-t))
             for k,(n,t,y) in cells.items() if k[0]==site]
    if method=='Equal':
        return sum(F(b,a) for a,b in pairs)/2
    return F(sum(b for a,b in pairs),sum(a for a,b in pairs))


def gap(cells,method,p=None,q=None):
    return rate(cells,'A',method,p)-rate(cells,'B',method,q)


def history(frames):
    rows = read(SURVEY/'results'/'PE-01.csv')
    check(len(rows)==156,'Historical size')
    for r in rows:
        _,w,method,*label = r['setting'].split()
        c = frames[w]
        p,q = ((None,None) if label[0]=='Returns' else (int(label[1][:-1]),int(label[3][:-1])))
        a,b = rate(c,'A',method,p),rate(c,'B',method,q)
        original = gap(c,method)
        change = a-b
        other = gap(c,'Equal' if method=='Pooled' else 'Pooled',p,q)
        scores = [change,a,b,original,gap(c,method,0,100),gap(c,method,100,0),int(original*change<0),int(other*change<0)]
        check(all(abs(float(x)-float(y))<=5.01e-7 for x,y in zip(scores,list(r.values())[1:])),'Survey mismatch')


def leverage(cells,method):
    return {key:F(100,2*n if method=='Equal' else sum(v[0] for k,v in cells.items() if k[0]==key[0]))
            for key,(n,t,y) in cells.items()}


def ordering(cells,method,policy):
    gain = leverage(cells,method)
    misses = {key:n-t for key,(n,t,y) in cells.items()}
    priority = gain if policy=='max_width' else misses
    return [k for k in sorted(cells,key=lambda k:(-priority[k],k)) for _ in range(misses[k])]


def study():
    frames = data()
    history(frames)
    out,missing = [],[]
    for w,c in frames.items():
        for k,(n,t,y) in c.items():
            missing.append(dict(wave=w,site=k[0],unit=k[2:],invited=n,returned=t,favorable=y,missing=n-t,
                response_pct=fmt(F(100*t,n)),favorable_return_pct=fmt(F(100*y,t)),
                equal_pp_per_answer=fmt(leverage(c,'Equal')[k]),pooled_pp_per_answer=fmt(leverage(c,'Pooled')[k])))
        for method,policy in product(METHODS,('most_missing','max_width')):
            lo,hi = gap(c,method,0,100),gap(c,method,100,0)
            gain = leverage(c,method)
            ids = ordering(c,method,policy)
            removed = [F(0)]
            for k in ids:
                removed.append(removed[-1]+gain[k])
            check(removed[-1]==hi-lo,'Width decomposition')
            half = next(j for j,x in enumerate(removed) if x*2>=hi-lo)
            a_first = next((j for j,x in enumerate(removed) if lo+x>0),'')
            b_first = next((j for j,x in enumerate(removed) if hi-x<0),'')
            for limit in BUDGETS:
                n = min(len(ids),limit)
                out.append(dict(wave=w,weighting=method,policy=policy,checks=limit,used=n,
                           response_gap_pp=fmt(gap(c,method)),initial_low_pp=fmt(lo),initial_high_pp=fmt(hi),
                           remaining_width_pp=fmt(hi-lo-removed[n]),removed_width_pp=fmt(removed[n]),
                           checks_to_half=half,earliest_A_lead=a_first,earliest_B_lead=b_first,
                           **{key:ids[:n].count(key) for key in c}))
    return out, missing
