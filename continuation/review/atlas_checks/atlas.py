"""Regenerate static PH-02 atlas, denominator changes and separate control checks."""
import csv,json,math,sys
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256

HOME=Path(__file__).resolve().parent
BASE=HOME.parents[2]/'projects/PH-02'
FLOORS=HOME.parent/'access/contact_limits'
COUNTIES=['Lake','LaPorte','Porter']
RULES=['point_joint','lower_joint','upper_joint','point_broadband','point_device']

def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def inputs():
    for line in (HOME/'inputs.sha256').read_text().splitlines():
        digest,path=line.split(maxsplit=1)
        if sha256((HOME/path).read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
def margin(x,n,mx,mn):
    delta=mx**2-(x*mn/n)**2
    if x==n:raise ValueError('Proportion one requires separate review')
    return (100*math.sqrt(delta if delta>=0 else mx**2+(x*mn/n)**2)/n,int(delta<0))
def build(rows):
    observed={}
    for row in rows:
        g=row['GEO_ID']
        if g in observed:raise ValueError('Duplicate ID')
        raw={k:int(v) for k,v in row.items() if k.startswith('B')}
        n=raw['B28001_E001']
        b=raw['B28002_E004']
        d=raw['B28001_E011']
        if min(raw.values())<0 or n!=raw['B28002_E001'] or max(b,d)>n or n-b!=sum(raw['B28002_E0'+k] for k in ['03','12','13']):
            raise ValueError('Inconsistent source')
        r=observed[g]=dict(id=g,county=COUNTIES[['18089','18091','18127'].index(g[9:14])],name=row['NAME'].split(',')[0].split()[-1],
            lat=float(row['lat']),lon=float(row['lon']),n=n,b=n-b,d=d,m=raw['B28001_M001'])
        if not n:continue
        r['bm'],r['bf']=margin(b,n,raw['B28002_M004'],raw['B28002_M001'])
        r['dm'],r['df']=margin(d,n,raw['B28001_M011'],raw['B28001_M001'])
    frame=[r for r in observed.values() if r['n']]
    totals={k:sum(r[k] for r in frame) for k in 'nbd'}
    b0,d0=[100*totals[k]/totals['n'] for k in 'bd']
    for r in frame:
        r['values']={}
        r['rank']={}
        for view,shift in [('point',0),('lower',-1),('upper',1)]:
            b,d=[max(0,min(100,100*r[k]/r['n']+shift*r[k+'m'])) for k in 'bd']
            for name,value in zip(('broadband','device','joint'),(b,d,min(b/b0,d/d0))):
                r['values'][view+'_'+name]=value
    for rule in frame[0]['values']:
        for rank,r in enumerate(sorted(frame,key=lambda r:(-r['values'][rule],r['id'])),1):
            r['rank'][rule]=rank
    return dict(rows=list(observed.values()),totals=totals,thresholds=sorted({1}|{r['n']+1 for r in frame}))

def shortlist(rows,rule,t,m,k=10):
    eligible=sorted((r for r in rows if r['n']>=t),key=lambda r:r['rank'][rule])
    if len(eligible)<k:return None
    chosen=set()
    for c in COUNTIES:
        members=[r for r in eligible if r['county']==c]
        if len(members)<m:return None
        chosen.update(r['id'] for r in members[:m])
    for r in eligible:
        if len(chosen)==k:break
        chosen.add(r['id'])
    return [r for r in eligible if r['id'] in chosen]

def diagnostics(data):
    rows=data['rows']
    starts=data['thresholds']
    base={r['id'] for r in shortlist(rows,RULES[0],1,0)}
    allrows=[]
    for t,stop in zip(starts,starts[1:]+[None]):
        excluded=[r for r in rows if 0<r['n']<t]
        status=dict(eligible=sum(r['n']>=t for r in rows),excluded_n=sum(r['n'] for r in excluded),
                    excluded_b=sum(r['b'] for r in excluded),excluded_d=sum(r['d'] for r in excluded))
        for rule in RULES:
            for m in range(4):
                plan=shortlist(rows,rule,t,m)
                ids=[r['id'] for r in plan or []]
                sums={c:sum(r['county']==c for r in plan) if plan else '' for c in COUNTIES}
                counts={'selected_'+k:sum(r[k] for r in plan) if plan else '' for k in 'nbd'}
                allrows.append(dict(min_n=t,through=stop-1 if stop else 'unbounded',rule=rule,minimum=m,
                    **status,feasible=int(bool(plan)),shared_original=len(base.intersection(ids)) if plan else '',
                    **sums,**counts,selection=' '.join(ids)))
    return allrows

def controls(data):
    results=[]
    rows=data['rows']
    people=[r for r in rows if r['n']]
    by_id={r['id']:r for r in people}
    def check(scope,description,n,answer='pass'):
        results.append(dict(scope=scope,comparison=description,rows=n,observed=answer))
    def close(x,y):
        assert abs(float(x)-float(y))<=5.1e-9,(x,y)
    cov=read(BASE/'results/coverage.csv')
    assert {r['GEO_ID']:int(r['households']) for r in cov}=={r['id']:r['n'] for r in rows}
    check('Original','coverage IDs and denominators',len(cov))
    previous=read(BASE/'results/atlas.csv')
    assert len(people)==len(previous)
    for t in previous:
        r=by_id[t['GEO_ID']]
        assert r['n']==int(t['households']) and r['b']==int(t['no_broadband']) and r['d']==int(t['no_device'])
        for k,v in r['values'].items():
            close(t[k],v)
            assert r['rank'][k]==int(t[k+'_rank'])
        for k,name in [('b','broadband'),('d','device')]:
            close(r[k+'m'],t[name+'_moe_pp'])
            assert r[k+'f']==int(t[name+'_fallback'])
    check('Original','margins, fallback, counts, all nine scores and ranks',len(previous))
    for area in read(BASE/'results/regions.csv'):
        pool=[r for r in people if area['area'] in ['Region',r['county']]]
        for view in ['point','lower','upper']:
            above=[r for r in pool if r['values'][view+'_joint']>1]
            assert len(above)==int(area[view+'_above']) and sum(r['n'] for r in above)==int(area[view+'_households'])
    check('Original','fixed benchmark flags and totals',4)
    prior=read(BASE/'results/sensitivity.csv')
    for row in prior:
        k=int(row['size'])
        main=shortlist(rows,row['view']+'_'+row['rule'],1,0,k)
        assert main[0]['id']==row['first'] and sum(r['n'] for r in main)==int(row['households'])
        for other,field in [('point_'+row['rule'],'same_rule_point'),('point_joint','joint_point'),(row['view']+'_joint','same_view_joint')]:
            assert sum(r['rank'][other]<=k for r in main)==int(row[field])
    check('Original','list overlap, first and totals',len(prior))
    labs=read(HOME.parents[1]/'labs/PH-02/comparison.csv')
    for row in labs:
        k=int(row['setting'].split()[0])
        t=int(row['setting'].split()[-1])
        scored=sorted(((-min(r['values']['point_device']/float(row['device_pct']),r['values']['point_broadband']/float(row['broadband_pct'])),r['id'])
                       for r in people if r['n']>=t))
        assert [g for s,g in scored[:k]]==row['detail'].split()
        assert len(scored)==int(row['eligible']) and sum(s< -1 for s,g in scored)==int(row['above_both'])
    check('Lab','regional benchmark and floor scenarios',len(labs))
    # Extension-only checks. Never pass these records into the map builder.
    cross=read(HOME.parent/'access/B28003.csv')
    assert {r['id'] for r in rows}=={t['GEO_ID'] for t in cross}
    X={}
    for t in cross:
        g=t['GEO_ID']
        r=next(v for v in rows if v['id']==g)
        n,comp,dial,online,offline,no=[int(t['B28003_E00'+str(i)]) for i in range(1,7)]
        assert r['n']==n==comp+no and r['d']==no and comp==dial+online+offline
        X[g]=r['b']-dial-offline
        assert max(0,r['d']+r['b']-n)<=X[g]<=min(r['d'],r['b'])
    check('Extension','separate three-table overlap',len(X),sum(X.values()))
    n={g:r['n'] for g,r in by_id.items()}
    scores={g:F(min(n[g],100)*X[g],n[g]) for g in n}
    def best(weights,m=0):
        seq=sorted(n,key=lambda g:(-weights[g],g))
        must=set()
        for c in COUNTIES:must.update([g for g in seq if by_id[g]['county']==c][:m])
        return must|set([g for g in seq if g not in must][:10-len(must)])
    selections={'original':{g for g,r in by_id.items() if r['rank']['point_joint']<=10},
                'share':best({g:F(X[g],n[g]) for g in n}),'count':best(X)}
    for r in read(FLOORS/'results/replay.csv'):
        if r['frame']=='NW':assert sum(X[g] for g in selections[r['rule']])==int(r['full_count'])
    check('Extension','three earlier ten-tract counts',3)
    endpoints={(r['mode'],r['GEO_ID']):(F(r['low']),F(r['high'])) for r in read(FLOORS/'stress/endpoints.csv') if r['frame']=='NW'}
    def bounds(A,B,mode):
        return [sum(endpoints[mode,g][side] for g in A-B)-sum(endpoints[mode,g][1-side] for g in B-A) for side in [0,1]]
    for r in read(FLOORS/'stress/contrast.csv'):
        if r['frame']!='NW':continue
        assert bounds(selections['count'],selections['share'],r['mode'])==[F(r['exact_min']),F(r['exact_max'])]
        check('Extension','fixed lists count minus share '+r['mode'],1,r['min_count_minus_share']+' to '+r['max_count_minus_share'])
    for r in read(FLOORS/'county/floors.csv'):
        chosen=best(scores,int(r['minimum']))
        assert chosen==set(r['selection'].split()) and sum(scores[g] for g in chosen)==F(r['exact_expected'])
        assert bounds(chosen,best(scores),'vary')==[F(r['exact_low']),F(r['exact_high'])]
        check('Extension','county minimum '+r['minimum']+' versus none',1,r['low_change']+' to '+r['high_change'])
    return results

def write_csv(path,rows):
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def render(data):
    text=(HOME/'page.html.in').read_text()
    for k,value in [('DATA',json.dumps(data,sort_keys=True,separators=(',',':'))),
                    ('ENGINE',(HOME/'engine.js').read_text()),('VIEW',(HOME/'view.js').read_text())]:
        assert text.count('@@'+k+'@@')==1
        text=text.replace('@@'+k+'@@',value)
    return text.encode()
def run(dest):
    if not __debug__:raise ValueError('Assertions required')
    inputs()
    data=build(read(BASE/'tracts.csv'))
    records=controls(data)
    intervals=diagnostics(data)
    html=render(data)
    dest.mkdir()
    write_csv(dest/'intervals.csv',intervals)
    write_csv(dest/'checks.csv',records)
    with (dest/'index.html').open('xb') as f:f.write(html)
    print(len(intervals),'interval rows,',len(records),'checks,',len(html),'bytes HTML')
if __name__=='__main__':
    if len(sys.argv)!=2 or not sys.argv[1].isidentifier():raise SystemExit('Use a new local directory name')
    run(HOME/sys.argv[1])
