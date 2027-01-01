"""Reconstruct complete day-one routes independently of both study engines."""
import csv,io,itertools,hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
C=D.parents[1]
def check():
    for item in (D/'inputs.sha256').read_text().splitlines():
        sha,p=item.split('  ')
        assert hashlib.sha256((D/p).read_bytes()).hexdigest()==sha,p
def table(name):
    return list(csv.DictReader((C/name).read_text().splitlines()))
def encode(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return f.getvalue().encode()
def day(staff,space,back):
    # Advance in integer minutes, pool all ready jobs before assigning any server.
    raw=table('queues/PE-02/inputs/requests.csv')
    data={int(r['id']):{k:int(v) for k,v in r.items()} for r in raw if r['day']=='1'}
    events={}
    for i,r in data.items():
        a=15+(6*(i-1) if space else 60*((i-1)//10))+r['deviation']
        events[i]=dict(setting=f'{staff}-{space}-{back}',id=i,repeat=r['repeat'],arrival=a)
    free=0;reviewers=[0]*staff
    for minute in range(3000):
        desk=[];review=[]
        for i,row in events.items():
            if 'exit' in row:continue
            if 'start' not in row:
                if row['arrival']<=minute:desk.append((row['arrival'],i,'start'))
                continue
            form=row['finish']+8*row['repeat']
            if form>minute:continue
            if 'second_start' not in row:
                if back and row['repeat']:
                    desk.append((form,i,'second_start'))
                    continue
                row['second_start']=row['second_end']=form
            if row['second_end']<=minute:review.append((row['second_end'],i))
        if free<=minute and desk:
            _,i,k=min(desk)
            second=k=='second_start'
            events[i][k]=minute
            free=minute+data[i]['reentry' if second else 'desk']
            events[i]['second_end' if second else 'finish']=free
        available=[k for k,x in enumerate(reviewers) if x<=minute]
        for server,(_,i) in zip(available,sorted(review)):
            events[i]['room_start']=minute
            reviewers[server]=minute+data[i]['review']
            events[i]['exit']=reviewers[server]
        if all('exit' in t for t in events.values()):break
    assert len(events)==60 and all('exit' in t for t in events.values())
    return list(events.values())
def split(r):
    a,b,c,d,e,f,g=[int(r[k]) for k in ['arrival','start','finish','second_start','second_end','room_start','exit']]
    h=8*int(r['repeat'])
    times=[b-a,c-b,h,d-c-h,e-d,f-e,g-f]
    assert min(times)>=0 and sum(times)==g-a
    return dict(**r,form_end=c+h,wait_desk=b-a,active_desk=c-b,form=h,wait_return=d-c-h,active_return=e-d,wait_review=f-e,active_review=g-f,wait=b-a+d-c-h+f-e,elapsed=g-a)
def workflow(r,rule):
    if rule not in ('dual','prefill','confirm'):raise ValueError(rule)
    hold=lambda why:dict(outcome='hold',reason=why,typed='',checks='',correction='',final='')
    if not r['intake_id']:return hold('missing ID')
    if r['desk_id']!=r['intake_id']:return hold('identity conflict')
    if not r['intake_route'] or r['desk_route']!=r['intake_route']:return hold('route conflict')
    typed=sum(bool(r['intake_'+k]) for k in ('id','language','route'))
    final=r['intake_language']
    correction=0
    if rule=='dual':
        assert r['desk_language'],'outside the historical complete desk inputs'
        typed+=3;final=r['desk_language']
    elif rule=='confirm':
        if not r['confirmed_language']:return hold('no confirmation')
        correction=int(final!=r['confirmed_language'])
        final=r['confirmed_language'];typed+=correction
    return dict(outcome='complete' if final and final==r['confirmed_language'] else 'language discrepancy',
                reason='',typed=typed,checks=int(rule=='confirm'),correction=correction,final=final)
def produce():
    check()
    routes=[]
    src=table('queues/results/journey_log.csv')
    for k in itertools.product((2,3),(0,1),(1,0)):routes+=day(*k)
    key=lambda r:(r['setting'],int(r['id']))
    assert len(src)==len(routes)==480 and len(set(map(key,src)))==len(src)
    assert sorted(src,key=key)==sorted([{k:str(x) for k,x in t.items()} for t in routes],key=key)
    paths=[split(r) for r in routes]
    index={key(r):r for r in paths}
    out=[]
    for r in paths:
        if not r['setting'].endswith('-1'):continue
        s=r['setting'][:-1]+'0';n=index[s,r['id']]
        assert r['arrival']==n['arrival'] and r['form']==n['form']
        out.append(dict(setting=s,id=r['id'],repeat=r['repeat'],wait_change=n['wait']-r['wait'],exit_change=n['exit']-r['exit'],
                        first_queue=n['wait_desk']-r['wait_desk'],return_queue=-r['wait_return'],review_queue=n['wait_review']-r['wait_review'],desk_work=-r['active_return']))
    forms=table('informatics/HI-04/inputs/forms.csv')
    history=[r for r in table('informatics/results/audit.csv') if r['project']=='HI-04']
    cases=[]
    for r in forms:
        for trial,edit in [('original',{}),('identity absent',dict(intake_id='')),('wrong person',dict(desk_id='other')),('wrong route',dict(desk_route='other')),('unconfirmed',dict(confirmed_language=''))]:
            for rule in ('dual','prefill','confirm'):
                if trial=='unconfirmed' and rule!='confirm':continue
                x=workflow(dict(r,**edit),rule)
                cases.append(dict(visit=r['visit'],trial=trial,rule=rule,**x))
    for z in history:
        a=z['trial']=='identity absent'
        row,=[r for r in cases if r['visit']==z['stream'] and r['trial']==('identity absent' if a else 'original') and r['rule']==('dual' if a else z['trial'])]
        assert row['outcome']==z['outcome'] and (row['reason'] or f"{row['typed']} entries + {row['checks']} checks")==z['field']
    assert len(history)==16 and len(cases)==52
    text=json.dumps(dict(routes=paths,forms=forms,cases=cases),separators=(',',':')).replace('<','\\u003c')
    return {'paths.csv':encode(paths),'changes.csv':encode(out),'field_audit.csv':encode(cases),'index.html':(D/'shell.html').read_text().replace('/*EMBED*/',text).encode()}
if __name__=='__main__':
    for name,data in produce().items():
        if '--write' in sys.argv:(D/name).write_bytes(data)
        else:assert (D/name).read_bytes()==data,name
