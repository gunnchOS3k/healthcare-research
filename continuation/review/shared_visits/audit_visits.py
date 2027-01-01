"""What can the data fields answer independently of the arrival process?"""
from pathlib import Path
import sys,csv,hashlib,zipfile,io
from itertools import permutations,product,groupby
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def put(p,rows):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def load():
    for line in (D/'sources.sha256').read_text().splitlines():
        h,path=line.split('  ',1)
        if hashlib.sha256((D/path).read_bytes()).hexdigest()!=h:raise ValueError(path)
    raw=[]
    for source in csv.DictReader(['ref,project,kind,file,member,labs,bytes_sha,content_sha\n']+(D/'original_match.csv').read_text().splitlines(True)):
        with zipfile.ZipFile(D.parents[1]/source['file']) as z:
            b=z.read(source['member'])
            assert hashlib.sha256(b).hexdigest()==source['bytes_sha']
            raw.append(b)
            if 'slots.csv' in z.namelist():slots=list(csv.DictReader(io.StringIO(z.read('slots.csv').decode())))
    assert len(raw)==2 and raw[0]==raw[1]
    visits=list(csv.DictReader(io.StringIO(raw[0].decode())))
    return visits,slots
def linkage(visits,slots):
    records={v['visit']:int(v['minutes']) for v in visits}
    booked={r['slot']:r['encounter'] for r in slots if r['booking']=='booked'}
    assert len(booked)==4 and [v for v in booked.values() if v]==list(records)
    out=[]
    for row,variant in [(38,'original'),(43,'swap')]:
        r=read(D.parent/'arrival_audit/results/HI-01.csv')[row-2]
        assert (r['variant'],r['cutoff_utc'],r['feed_delay_min'])==(variant,'14:01','0')
        b=dict(booked)
        if variant=='swap':b['s1'],b['s2']=b['s2'],b['s1']
        v=dict(booked=len(b),supported=sum(i in records for i in b.values()),minutes=sum(records.get(i,0) for i in b.values()),
               wrong_supported=sum(booked[k]!=i and i in records for k,i in b.items()))
        assert all(str(x)==r[k] for k,x in v.items())
        out.append(dict(row=row,variant=variant,**v))
    return out
def catalog(visits,e):
    rows=[]
    for r in visits:
        k=r['visit'];p=r['patient'];n=int(r['minutes'])
        if e==2 and k=='v2':n+=5
        if e==3 and k=='v2':p='sim-a'
        rows.append((k,p,n))
    return rows
def replay(r,t):
    received=[]
    for e in (1,2,3):
        d=r['delay_'+str(e)]
        if d=='missing':continue
        arrival=4*(e-1)+int(d)
        if t>=arrival:received.append((arrival,e))
        if t>=12>=arrival and int(r['repeat_edition'])==e:received.append((12.5,e))
    issued=1+(t>=4)+(t>=8)
    if not received:return issued,0
    rule=r['rule']
    shown=max(received)[1] if rule=='arrival' else max(i for _,i in received)
    threshold={'arrival':1,'highest':1,'notice':issued,'notice_lag3':1+(t>=7)+(t>=11)}[rule]
    return issued,shown if shown>=threshold else 0
def clocks(visits):
    def signs(c):
        return sum(n for k,p,n in c)>=55,sum(n for k,p,n in c if p=='sim-a')>40
    sig={e:signs(catalog(visits,e)) for e in range(1,4)}
    raw_total={e:sum(v[2] for v in catalog(visits,e)) for e in range(1,4)}
    clock=defaultdict(Counter);summary=[]
    for n,r in enumerate(read(D.parent/'revisions/results/cases.csv'),2):
        labels=[];errors=[0,0,0]
        for t in range(20):
            now,seen=replay(r,t)
            outcome='held' if not seen else 'current' if seen==now else 'stale'
            labels.append(outcome)
            equal=False
            if seen:
                for i in (0,1):errors[i]+=sig[seen][i]!=sig[now][i]
                equal=now!=seen and raw_total[seen]==raw_total[now]
                errors[2]+=equal
            clock[r['rule']][seen,outcome,equal]+=1
        def streak(k):return max([0]+[len(list(v)) for j,v in groupby(labels) if k==j])
        obs=[labels.count(k) for k in ['current','stale','held']]+errors+[streak('stale'),streak('held'),labels[-1]]
        assert list(r.values())[5:]==list(map(str,obs)),(n,obs,r)
        summary.append(dict(row=n,rule=r['rule'],observations=len(labels),measures=len(obs)))
    assert len(summary)==768
    return clock,summary
def count(catalog_rows,subset):
    messages=Counter()
    for order in permutations(catalog_rows):
        msg=tuple(sorted(tuple(v for k,v in zip('SVAM',(i,*r)) if k in subset) for i,r in enumerate(order,1)))
        messages[msg]+=1
    assert len(set(messages.values()))==1
    return len(messages),max(messages.values())
def build(out):
    vs,slots=load();clock,controls=clocks(vs)
    fields=[];timing=[]
    for mode in ('actual','binned'):
        for bits in product([0,1],repeat=4):
            key=''.join(k for k,b in zip('SVAM',bits) if b) or 'none'
            maps={}
            for e in (1,2,3):
                source=[(v,a,d if mode=='actual' else 20) for v,a,d in catalog(vs,e)]
                visible,amb=count(source,key)
                minimal=int(amb==1 and all(count(source,key.replace(f,''))[1]>1 for f in key))
                fields.append(dict(mode=mode,key=key,edition=e,observed_patterns=visible,maps_per_pattern=amb,minimal=minimal))
                maps[e]=amb
            for rule,freq in clock.items():
                p=Counter()
                for (edition,state,same),n in freq.items():
                    label='ambiguous' if edition and maps[edition]>1 else state
                    p[label]+=n
                    if label=='stale' and same:p['equal']+=n
                assert sum(p[k] for k in ('current','stale','held','ambiguous'))==3840
                timing.append(dict(mode=mode,key=key,rule=rule,current=p['current'],stale=p['stale'],missing=p['held'],
                                 ambiguous=p['ambiguous'],same_total_stale=p['equal']))
    out.mkdir()
    for name,v in [('history',controls),('slots',linkage(vs,slots)),('fields',fields),('crossed',timing)]:put(out/(name+'.csv'),v)
if __name__=='__main__':build(Path(sys.argv[1]))
