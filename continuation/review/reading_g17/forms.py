from pathlib import Path
from itertools import product
from functools import lru_cache
from collections import Counter
import csv
D=Path(__file__).resolve().parent
FIELDS=('baseline','day','remaining','second')
CTX=('gain','funded','deposit')

@lru_cache(None)
def bank(g,f,c):
    # The generator alters only the indicated checks. A second-day error
    # changes the evening total even if the arithmetic itself is correct.
    rows=[]
    for a,b,d,e in product((0,1),repeat=4):
        move=f^e
        vals=(12+a,5*(1+move)+c+b,12-g-4*move+d,move)
        rows.append((vals,(a,b,d,e)))
    return rows

def observe(v,mask):
    return tuple(x if mask>>i&1 else None for i,x in enumerate(v))

def checks(key,v):
    g,f,c=key
    base,day,n,move=v
    # Both arithmetic fields need the actual move to verify.
    return (None if base is None else base==12,
            None if day is None or move is None else day==5+5*move+c,
            None if n is None or move is None else n==12-g-4*move,
            None if move is None else move==f)

def software(z):
    return ('fail' if False in z else 'hold' if None in z else 'pass',
            'fail' if False in z else 'pass',
            'pass' if z.count(True)>=3 else 'fail')

@lru_cache(None)
def plausible(key,v):
    return tuple((u,not any(e)) for u,e in bank(*key) if all(b is None or b==a for a,b in zip(u,v)))

@lru_cache(None)
def need(key,v,fixed):
    possible=plausible(key,v)
    verdict={x for _,x in possible}
    if not verdict:raise ValueError('out of grammar')
    if len(verdict)==1:return 0,''
    best=(10,'')
    for j,x in enumerate(v):
        if x is not None:continue
        nxt=1+max(need(key,v[:j]+(a,)+v[j+1:],fixed)[0] for a in {u[j] for u,_ in possible})
        if nxt<best[0]:best=nxt,FIELDS[j]
        if fixed:break
    return best

def flat(key,v):
    return dict(zip(CTX+FIELDS,key+v))

def challenge():
    for key in product((1,2,4),range(2),range(2)):
        records=bank(*key)
        for mask in range(16):
            appearances=Counter(observe(v,mask) for v,e in records)
            for v,n in sorted(appearances.items()):
                z=checks(key,v)
                a,b,c=software(z)
                possible=plausible(key,v)
                passing=sum(tag for u,tag in possible)
                exact='fail' if passing==0 else 'pass' if passing==n else 'hold'
                best,ask=need(key,v,False)
                fixed=need(key,v,True)[0]
                yield dict(**flat(key,v),mask=mask,shown=bin(mask).count('1'),appearances=n,
                           passes=passing,fails=n-passing,strict=a,observed=b,three=c,
                           exact=exact,ask=ask,worst=best,fixed=fixed)

def aggregate(rows):
    for x in range(5):
        selected=[r for r in rows if r['shown']==x]
        for rule in ('strict','observed','three','exact'):
            def count(tag,col):return sum(r[col] for r in selected if r[rule]==tag)
            yield dict(shown=x,rule=rule,forms=len(selected),views=sum(r['appearances'] for r in selected),
                       pass_ok=count('pass','passes'),wrong_pass=count('pass','fails'),
                       fail_ok=count('fail','fails'),wrong_fail=count('fail','passes'),
                       open_pass=count('hold','passes'),open_fail=count('hold','fails'),
                       held_forms=sum(r[rule]=='hold' for r in selected),
                       fewer_requests=sum(r['fixed']>r['worst'] for r in selected),max_requests=max(r['worst'] for r in selected))

def requirements():
    for x in range(5):
        tally=[Counter() for _ in range(4)]
        for key in product((1,2,4),range(2),range(2)):
            for vals,e in bank(*key):
                for mask in range(16):
                    if bin(mask).count('1')!=x:continue
                    test=checks(key,observe(vals,mask))
                    for j,k in enumerate(test):
                        tally[j]['unknown_error' if k is None and e[j] else 'unknown_correct' if k is None else 'pass' if k else 'fail']+=1
        for name,t in zip(FIELDS,tally):
            yield dict(shown=x,field=name,**{k:t[k] for k in ('pass','fail','unknown_correct','unknown_error')})

def save(path,rows):
    rows=list(rows)
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)

def build(path):
    rows=list(challenge())
    save(path/'forms.csv',rows)
    save(path/'summary.csv',aggregate(rows))
    save(path/'requirements.csv',requirements())
    save(path/'practice_key.csv',[dict(**flat((3,0,0),v),label='fail' if any(e) else 'pass',fault=next((k for k,x in zip(FIELDS,e) if x),'')) for v,e in bank(3,0,0) if sum(e)<=1])
if __name__=='__main__':build(D)
