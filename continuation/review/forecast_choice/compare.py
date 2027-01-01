"""Discrete block choices with exact arithmetic from the historical AI-01 inputs."""
import csv,hashlib,io,json,sys
from pathlib import Path
from itertools import product
from fractions import Fraction as F
from datetime import date,timedelta
D=Path(__file__).resolve().parent
P=D.parents[2]/'projects/AI-01'
AREAS=('Meadow','Harbor','Central','Market')
GROUPS={'all':AREAS,'low':AREAS[:2],'high':AREAS[2:],**{a:(a,) for a in AREAS}}
METHODS=('lag7','mean7','weekday4','neighbors3')
WEIGHTS=(1,2,3,4,8)
def read(p):return list(csv.DictReader((P/p).read_text().splitlines()))
def predictions():
    rows=read('demand.csv')
    assert len(rows)==175
    assert [r['date'] for r in rows]==[(date(2025,1,6)+timedelta(days=i)).isoformat() for i in range(175)]
    actual={}
    for area in AREAS:
        series=[int(r[area]) for r in rows]
        for t in range(63,len(rows)):
            history=series[:t];week=sum(history[-7:])
            lags=sorted(range(7,57,7),key=lambda j:(abs(week-sum(history[-j-7:-j])),j))
            fs=(history[-7]*84,week*12,sum(history[-7*j] for j in range(1,5))*21,sum(history[-k] for k in lags[:3])*28)
            for method,f in zip(METHODS,fs):
                actual[area,rows[t]['date'],method]=(series[t],f,(t-63)//28+1,rows[t-1]['date'],' '.join(map(str,lags[:3])) if method=='neighbors3' else '')
    saved=read('results/predictions.csv')
    assert len(saved)==len(actual)==1792
    remaining=set(actual)
    for r in saved:
        k=(r['area'],r['target'],r['model']);remaining.remove(k)
        y,f,b,o,l=actual[k]
        assert (int(r['actual']),int(r['window']),r['origin'],r['selected_lags'])==(y,b,o,l)
        assert k[0] in GROUPS[r['group']] and r['group'] in ['low','high']
        assert abs(F(r['forecast'])-F(f,84))<=F(1,2000000)
    assert not remaining
    return actual
def totals():
    raw=predictions();stats={}
    for group,block,method in product(GROUPS,range(5),METHODS):
        z=[(y,y*84-f) for (a,t,m),(y,f,b,o,l) in raw.items() if a in GROUPS[group] and m==method and b in (range(1,5) if block==0 else [block])]
        assert len(z)==len(GROUPS[group])*(28 if block else 112)
        stats[group,block,method]=dict(group=group,block=block,model=method,n=len(z),arrivals=sum(y for y,d in z),below=sum(d>0 for y,d in z),
            deficit84=sum(max(d,0) for y,d in z),excess84=sum(max(-d,0) for y,d in z))
    for fn in ['windows','summary']:
        for r in read('results/'+fn+'.csv'):
            v=stats[r['group'],int(r.get('window',0)),r['model']]
            assert (v['arrivals'],v['n'],v['below'])==(int(r['actual']),int(r['days']),int(r['under_days']))
            assert abs(F(r['mae'])-F(loss(v,1),v['n']*84))<=F(1,2000000)
            assert abs(F(r['shortfall'])-F(v['deficit84'],84))<=F(1,2000000)
    return stats
def loss(v,w):return v['deficit84']*w+v['excess84']
def crossing(a,b):
    ds=a['deficit84']-b['deficit84'];de=b['excess84']-a['excess84']
    return str(F(de,ds)) if ds else 'parallel' if de else 'coincident'
def select(q,g,w,b,rule):
    assert b in [2,3,4]
    if rule=='fixed':return 'weekday4'
    seen={'recent':[b-1],'expanding':range(1,b)}[rule]
    return min(METHODS,key=lambda m:sum(loss(q[g,j,m],w) for j in seen))
def test_future(q):
    for g,w,b in product(GROUPS,WEIGHTS,range(2,5)):
        now={m:loss(q[g,b,m],w) for m in METHODS}
        for rule in ('recent','expanding','fixed'):
            m=select(q,g,w,b,rule)
            yield dict(group=g,weight=w,block=b,rule=rule,pick=m,n=q[g,b,m]['n'],score84=now[m],
                gap84=now[m]-min(now.values()),fixed84=now['weekday4'],best_in_retrospect=' '.join(k for k in METHODS if now[k]==min(now.values())))
def encode(rows):
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    return f.getvalue().encode()
def build():
    for line in (D/'inputs.sha256').read_text().splitlines():
        h,name=line.split('  ')
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==h
    q=totals()
    grid=list(q.values());choices=list(test_future(q))
    crossings=[dict(group=g,block=b,a=a,b=m,ratio=crossing(q[g,b,a],q[g,b,m])) for g,b,a,m in product(GROUPS,range(5),METHODS,METHODS) if METHODS.index(a)<METHODS.index(m)]
    payload=json.dumps(dict(grid=grid,choices=choices,pairs=crossings),separators=(',',':'))
    return {'errors.csv':encode(grid),'choices.csv':encode(choices),'crossings.csv':encode(crossings),
        'index.html':(D/'shell.html').read_text().replace('/*DATA*/',payload).encode()}
if __name__=='__main__':
    for name,content in build().items():
        if '--write' in sys.argv:(D/name).write_bytes(content)
        else:assert (D/name).read_bytes()==content
        print(name,len(content))
