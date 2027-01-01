"""Temporal extensions of three unrelated inventory exercises. No access to real services."""
import csv,hashlib,json,sys
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
from itertools import product
from collections import defaultdict
D=Path(__file__).resolve().parent
C=D.parents[1]
P=C/'permissions'
def read(file):
    with file.open() as f:return list(csv.DictReader(f))
def inputs(key,name):
    return read(P/key/'inputs'/(name+'.csv'))
def save(path,rows):
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def frozen():
    for item in (D/'frozen.sha256').read_text().splitlines():
        sha,name=item.split('  ',1)
        if hashlib.sha256((D/name).read_bytes()).hexdigest()!=sha:raise ValueError(name)
def task_data():
    jobs=defaultdict(list)
    for r in inputs('HG-01','tasks'):
        jobs[r['role']].append((r['task'],set(r['required'].split())))
    views={}
    for r in inputs('HG-01','matrix'):
        role=r.pop('role')
        views[role]={k:set(v.split()) for k,v in r.items()}
        views[role]['union']=set.union(*(fields for _,fields in jobs[role]))
    assert len(jobs)==4 and jobs.keys()==views.keys() and all(len(v)==2 for v in jobs.values())
    return jobs,views
def display(jobs,views,order,gap,mode,keep):
    if min(gap,keep)<0 or order not in ['source','reverse'] or mode not in ['task','union','reduced']:raise ValueError('display')
    label=dict(order=order,gap=gap,mode=mode,keep=keep)
    records=[];matrix=[]
    for role,pair in jobs.items():
        counts=dict(possible=0,opened=0,active_extra=0,idle_extra=0,visible=0,missing=0)
        end={}
        for j,(task,need) in enumerate(pair if order=='source' else pair[::-1]):
            t=j*(4+gap)
            show=need if mode=='task' else views[role][mode]
            counts['opened']+=sum(end.get(f,0)<=t for f in show)
            end.update({f:t+4+keep for f in show})
            live={f for f in end if end[f]>t}
            counts['possible']+=int(need<=live)
            def fmt(fields):return ' '.join(sorted(fields))
            matrix.append(dict(**label,role=role,task=task,start=t,required=fmt(need),at_open=fmt(live),
                               inherited_only=fmt(live-show),absent=fmt(need-live)))
            for m in range(t,t+4+(gap if j==0 else keep)):
                required=need if m<t+4 else set()
                visible={f for f,v in end.items() if v>m}
                counts['active_extra' if required else 'idle_extra']+=len(visible-required)
                counts['visible']+=len(visible)
                counts['missing']+=len(required-visible)
        records.append(dict(**label,role=role,**counts))
    summary={k:sum(x[k] for x in records) for k in counts}
    return dict(**label,**summary,excess=summary['active_extra']+summary['idle_extra']),records,matrix
def ticks():
    raw=[dict(logger=r['logger'],minute=int(r['minute']),tick=int(r['tick']),gyro=int(r['gyro']) if r['gyro'] else None)
         for r in inputs('HG-02','motion')]
    assert len(raw)==16 and set((r['minute'],r['tick']) for r in raw)==set(product(range(1,5),range(4)))
    return raw
def stats(raw):
    out=[]
    for t in sorted({v['minute'] for v in raw}):
        data=[v['gyro'] for v in raw if v['minute']==t and v['gyro'] is not None]
        out.append(dict(minute=t,count=len(data),mean=sum(data)/len(data) if data else None,peak=max(data,default=None)))
    return out
def wire(data):
    return json.dumps(data,separators=(',',':'),allow_nan=False).encode()
def prepare(raw,mode):
    if mode not in ('raw','mean','summary','rounded','with peak'):raise ValueError(mode)
    if mode=='raw':return raw
    rows=stats(raw)
    for r in rows:
        if mode!='with peak':r.pop('peak')
        if mode=='mean':r.pop('count')
        if mode=='rounded' and r['count']:
            r['mean']=int(Decimal(str(r['mean'])).quantize(Decimal(1),rounding=ROUND_HALF_UP))
    return rows
def transfer(raw,mode,budget,priority):
    if budget<0 or mode not in ('raw','summary','peak') or priority not in ('early','late','dense'):raise ValueError('transfer')
    data=prepare(raw,'with peak' if mode=='peak' else mode)
    order=sorted(stats(raw),key=lambda r:{'early':r['minute'],'late':-r['minute'],'dense':-r['count']}[priority])
    used=0;sent=[];log=[]
    settings=dict(mode=mode,budget=budget,priority=priority)
    for row in order:
        m=row['minute']
        b=wire([v for v in data if v['minute']==m])
        ok=used+len(b)<=budget
        if ok:
            used+=len(b);msg=json.loads(b)
            sent.extend(stats(msg) if mode=='raw' else msg)
        log.append(dict(**settings,minute=m,size=len(b),sent=int(ok),remaining=budget-used))
    n=sum(v['count'] for v in sent)
    avg=sum(v['mean']*v['count'] for v in sent if v['count'])/n if n else ''
    peaks=sum('peak' in v for v in sent)
    return dict(**settings,used=used,packets=len(sent),explicit_empty=sum(v['count']==0 for v in sent),
                unknown=4-len(sent),retained=n,peak_fields=peaks,available_mean=avg,
                complete=int(len(sent)==4),complete_peak=int(peaks==4)),log
REQUIRED={'deletion':'log','access':'review','continuity':'drill'}
def sources():
    claims={r['vendor']:r for r in inputs('HG-04','commitments')}
    docs={(r['vendor'],r['topic']):r for r in inputs('HG-04','files')}
    assert len(claims)==4 and len(docs)==11
    return claims,docs
def reason(claim,doc,topic,limit,d,delay):
    if claim!='yes':return 'commitment'
    if not doc:return 'absent'
    if doc['kind']!=REQUIRED[topic]:return 'kind'
    if doc['signoff']!='yes':return 'unsigned'
    current=int(doc['age'])+d
    if 0<=current<=limit:return 'original'
    issue=max(0,limit-int(doc['age']))
    if delay=='never':return 'expired'
    if d<issue+int(delay):return 'waiting'
    return 'replacement' if d<=issue+limit else 'expired'
def calendar(claims,docs,limit,lag):
    if limit<=0 or lag not in ('never',0,1,7,14):raise ValueError('calendar')
    log=[];summ=[]
    total=lost=recoveries=0
    history=defaultdict(list)
    for day in range(61):
        current=0
        for vendor,commit in claims.items():
            statuses={k:reason(commit[k],docs.get((vendor,k)),k,limit,day,lag) for k in REQUIRED}
            passed=int(all(v in ('original','replacement') for v in statuses.values()))
            prev=history[vendor]
            if prev and prev[-1] and not passed and 0 not in prev[prev.index(1):]:
                lost+=1
            recoveries+=int(bool(prev) and not prev[-1] and any(prev) and passed)
            history[vendor].append(passed)
            current+=passed
            log.append(dict(limit=limit,lag=lag,day=day,vendor=vendor,**statuses,complete=passed))
        total+=current
        if day%15==0:
            summ.append(dict(limit=limit,lag=lag,decision=day,complete=current,vendor_days=total,
                             first_losses=lost,recoveries=recoveries))
    return summ,log
def check_controls(jobs,views,raw,claims,docs):
    matches=[]
    def confirm(code,rows):
        for file in (P/'results'/(code+'.csv'),C/'labs'/code/'comparison.csv'):
            assert read(file)==[{k:str(v) for k,v in r.items()} for r in rows],code
        matches.append(dict(project=code,settings=len(rows),prior_exact=1,studio_exact=1))
    results=[]
    for mode,omit in product(['existing','reduced','union','task'],['none','language','reason','slot','token','type']):
        pairs=[(r,need,(need if mode=='task' else views[r][mode])-{omit}) for r in jobs for _,need in jobs[r]]
        results.append(dict(setting=f'{mode} omit {omit}',tasks_possible=sum(n<=v for r,n,v in pairs),
                           roles_blocked=len({r for r,n,v in pairs if n-v}),excess_exposures=sum(len(v-n) for r,n,v in pairs),
                           observed_fields=sum(len(v) for r,n,v in pairs)))
    confirm('HG-01',results)
    results=[];reference=stats(raw)
    expected=sum(r['gyro'] or 0 for r in raw)/sum(r['gyro'] is not None for r in raw)
    for mode,task in product(['raw','summary','rounded','mean','with peak'],['mean','coverage','peak']):
        packet=wire(prepare(raw,mode))
        sent=json.loads(packet);r=stats(sent) if mode=='raw' else sent
        fields=['mean']+(['count'] if task!='mean' else [])+(['peak'] if task=='peak' else [])
        checks=[(f in x, x.get(f)==y[f]) for x,y in zip(r,reference) for f in fields]
        if task!='mean':
            n=sum(x.get('count',0) for x in r)
            checks.append((bool(n),bool(n) and sum((x['mean'] or 0)*x['count'] for x in r)/n==expected))
        absent=sum(not a for a,b in checks)
        wrong=sum(a and not b for a,b in checks)
        results.append(dict(setting=mode+' for '+task,fields_shared=len(sent[0]),payload_bytes=len(packet),rows=len(sent),
                           unavailable=absent,incorrect=wrong,exact=int(absent+wrong==0)))
    confirm('HG-02',results)
    results=[]
    for scope,limit,policy in product(['all',*REQUIRED],[15,30,60],['promise','file','documented']):
        passed=strict=0
        for v in claims:
            ok=full=True
            for k in REQUIRED if scope=='all' else [scope]:
                file=docs.get((v,k));promise=claims[v][k]=='yes'
                valid=reason(claims[v][k],file,k,limit,0,'never')=='original'
                ok=ok and {'promise':promise,'file':promise and bool(file),'documented':valid}[policy]
                full=full and valid
            passed+=ok;strict+=full
        results.append(dict(setting=f'{scope} {limit}d {policy}',vendors_passed=passed,documented=strict,
                           unsupported_passes=passed-strict,vendors_held=len(claims)-passed))
    confirm('HG-04',results)
    return matches
def build(out):
    frozen()
    j,v=task_data();a,b=sources();raw=ticks()
    tables={'controls':check_controls(j,v,raw,a,b)}
    tables.update({k:[] for k in ['HG-01','roles','matrix','HG-02','transfers','HG-04','log']})
    for q in product(['source','reverse'],[0,2,5,12],['task','union','reduced'],[0,2,5,10]):
        r,roles,cells=display(j,v,*q)
        tables['HG-01'].append(r);tables['roles']+=roles;tables['matrix']+=cells
    for q in product(['raw','summary','peak'],[0,40,60,80,100,120,160,200,250,400,800],['early','late','dense']):
        r,tx=transfer(raw,*q)
        tables['HG-02'].append(r);tables['transfers']+=tx
    for q in product([15,30,60],['never',0,1,7,14]):
        r,log=calendar(a,b,*q)
        tables['HG-04']+=r;tables['log']+=log
    out.mkdir()
    for name,rows in tables.items():save(out/(name+'.csv'),rows)
if __name__=='__main__':build(Path(sys.argv[1]))
