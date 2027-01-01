"""Post-cutoff administration using independent, precomputed two-day states."""
import csv, hashlib, sys
from collections import Counter, defaultdict
from pathlib import Path
D=Path(__file__).resolve().parent
SRC=D.parent/'desk_window/results'
DAY=1440
POLICIES={'short':(720,128),'regular':(960,256),'extended':(1080,352)}
AXES='early relief_hour duty_min outage_min day1_offset day2_offset'.split()

def read(path):
    with path.open() as f:return list(csv.DictReader(f))

def group(table):
    result=defaultdict(list)
    for row in read(SRC/(table+'.csv')):result[row['case']].append(row)
    return result

def load():
    for line in (D/'inputs.sha256').read_text().splitlines():
        digest,path=line.split('  ',1)
        if hashlib.sha256((D/path).read_bytes()).hexdigest()!=digest:raise ValueError(path)
    req={r['visit']:r for r in read(D/'../../operations/HA-03/requests.csv')}
    records,jobs,days,groups=map(group,['episodes','office','daily','groups'])
    pairs=read(SRC/'pairs.csv')
    assert len(pairs)==len({r['case'] for r in pairs})==592
    for src in pairs:
        k=src['case']
        v={row['visit']:{c:int(v) if v else None for c,v in row.items() if c not in ('visit','case')} for row in records[k]}
        for item in v.values():item['audit']=None
        for r in jobs[k]:
            assert int(r['end'])<=DAY*2
            if r['job']=='post':assert v[r['visit']]['post']==int(r['end'])
            if r['job']=='audit':
                u=v[r['visit']]
                assert u['audit'] is None and u['post']<=int(r['start'])
                u['audit']=int(r['end'])
        assert len(v)==int(src['early'])+12 and len(days[k])==2
        assert int(src['classes48'])==2
        assert int(src['audits48'])==sum(w['audit'] is not None for w in v.values())
        assert int(src['spend48_usd'])==sum(int(day['spend_usd']) for day in days[k])
        assert int(src['unposted_at48'])==sum(w['post'] is None for w in v.values())
        assert int(src['unplaced48'])==sum(w['placed'] is None for w in v.values())
        assert int(src['academic_gap_at48'])==sum(w['audit'] is None for w in v.values())
        for g in groups[k]:
            if g['hour']!='48':continue
            prefix=g['group'][0].upper()
            selected=[r for i,r in v.items() if i.startswith(prefix)]
            start_wait=sum((r['placed'] if r['placed'] is not None else 2*DAY)-r['arrival'] for r in selected)
            assert int(g['wait_min'])==start_wait and len(selected)==int(g['visits'])
        yield src,v,days[k],req

def slots(start,stop):
    return [m for m in range(start,stop,15) if m not in (720,735)]

def cash(charges,posts,lag):
    bal=low=1800
    events=defaultdict(lambda:[0,0])
    for day,(debit,n) in enumerate(zip(charges,posts)):
        events[day][0]=debit
        events[day+lag][1]+=100*n
    for day,(debit,credit) in sorted(events.items()):
        bal-=debit;low=min(bal,low);bal+=credit
    return max(0,-low),bal

def dispatch(inputs,policy):
    src,source,days,req=inputs
    if policy not in POLICIES:raise ValueError(policy)
    end,wage=POLICIES[policy]
    records={k:dict(v) for k,v in source.items()}
    charges=[int(d['spend_usd']) for d in days]
    posts=[int(d['post_min'])//15 for d in days]
    remaining=sorted((r['arrival'],i) for i,r in records.items() if r['placed'] is None)
    rooms=set(range(1,9));daily=[];events=[]
    def act(job,i,t,width,room=''):
        events.append(dict(job=job,visit=i,start=t,end=t+width,room=room))
    for day in range(2,12):
        if all(r['audit'] is not None for r in records.values()):break
        cleaning=any(r['clean'] is None for r in records.values())
        windows=set(slots(480,end));begin=day*DAY
        crew=begin;kits=sent=reviewed=0
        for m in range(0,1380,5):
            t=begin+m
            if t>=crew and (420<=m<=855 or 900<=m<=1335):
                dirt=[(r['depart'],i) for i,r in records.items() if r['depart'] is not None and r['depart']<=t and r['clean'] is None]
                if dirt:
                    _,i=min(dirt);r=records[i]
                    assert cleaning
                    crew=t+45;kits+=1;r.update(start=t,clean=crew)
                    act('clean',i,t,45,r['room'])
            if m%15:continue
            while remaining:
                busy={r['room'] for r in records.values() if r['placed'] is not None and (r['release'] is None or r['release']>t)}
                if not rooms-busy:break
                arrival,i=remaining.pop(0);person=req[i];r=records[i]
                clear=t+int(person['stay']);depart=clear+max(int(person['transport']),int(person['forms']))
                r.update(room=min(rooms-busy),placed=t,clear=clear,depart=depart)
                act('stay',i,t,depart-t,r['room'])
            if m not in windows:continue
            ready=[(r['clean'],i) for i,r in records.items() if r['clean'] is not None and r['clean']<=t and r['post'] is None]
            audit=[(r['post'],i) for i,r in records.items() if r['post'] is not None and r['post']<=t and r['audit'] is None]
            if ready:
                _,i=min(ready);records[i].update(post=t+15,release=t+15)
                sent+=1;act('post',i,t,15,records[i]['room']);windows.remove(m)
            elif audit and m+15 in windows:
                _,i=min(audit);records[i]['audit']=t+30
                reviewed+=1;act('audit',i,t,30);windows.difference_update([m,m+15])
        fee=wage+25+520*cleaning+5*kits+8*reviewed
        daily.append(dict(day=day,office_paid=end-480,break_min=30 if end>720 else 0,clean_paid=int(cleaning)*960,
            kits=kits,clean_busy=kits*45,posts=sent,audits=reviewed,idle_office=15*len(windows),office_usd=wage,
            clean_usd=480*cleaning,carts_usd=40*cleaning,terminal_usd=25,direct_usd=5*kits+8*reviewed,charges_usd=fee,
            reimbursement_usd=100*sent))
        posts.append(sent);charges.append(fee)
    if any(r['audit'] is None for r in records.values()):raise RuntimeError('Unfinished')
    assert sum(posts)==len(records)
    for i,r in records.items():
        assert r['arrival']<=r['placed']<=r['clear']<=r['depart']<=r['start']==r['clean']-45<=r['post']-60
        assert r['release']==r['post']<=r['audit']-30
    wait=Counter()
    for i,r in records.items():wait[i[0]]+=r['placed']-r['arrival']
    due=max(r['audit'] for r in records.values())
    gap0,net=cash(charges,posts,0);gap30,check=cash(charges,posts,30)
    assert check==net==1800+100*len(records)-sum(charges)
    assert gap30==sum(charges)-1800 and gap0<=gap30
    period=dict(extra_days=len(daily),last_min=due,by72=int(due<=3*DAY),by96=int(due<=4*DAY),
        wait48=int(src['wait_min']),wait_final=wait['E']+wait['L'],early_wait=wait['E'],late_wait=wait['L'],
        unplaced48=int(src['unplaced48']),unposted48=int(src['unposted_at48']),audits48=int(src['audits48']),
        audits_final=len(records),cost48=int(src['spend48_usd']),extra_cost=sum(charges[2:]),total_cost=sum(charges),
        advance0=gap0,advance30=gap30,settled=net,extra_office_min=sum(d['office_paid'] for d in daily),
        extra_clean_min=sum(d['clean_paid'] for d in daily))
    return period,daily,events,records

def pick(items,deadline):
    fits=[r for r in items if deadline is None or r['last_min']<=deadline*60]
    return min(fits,key=lambda r:(r['total_cost'],r['last_min'],r['policy'])) if fits else None

def save(out,name,rows):
    with (out/(name+'.csv')).open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)

def build(out):
    out.mkdir(exist_ok=True)
    options=[];daily=[];events=[];choices=[];totals=[]
    for inputs in load():
        src=inputs[0];key=src['case'];label={k:src[k] for k in AXES}
        same=int(src['day1_offset']==src['day2_offset'])
        items=[]
        for policy in POLICIES:
            summary,days,jobs,records=dispatch(inputs,policy)
            items.append(dict(**label,policy=policy,**summary,repeated=same,case=key))
            daily.extend(dict(case=key,policy=policy,**x) for x in days)
            events.extend(dict(case=key,policy=policy,**x) for x in jobs)
        options+=items
        for hours in (72,96,None):
            selected=pick(items,hours)
            choices.append(dict(**label,hours=hours or 'all',policy=selected['policy'] if selected else 'none',
                cost48=items[0]['cost48'],total_cost=selected['total_cost'] if selected else '',
                last_min=selected['last_min'] if selected else '',repeated=same,case=key))
    for n in ('9','16'):
        for repeated in (0,1):
            for target in (72,96,'all'):
                data=[r for r in choices if r['early']==n and r['hours']==target and (not repeated or r['repeated'])]
                count=Counter(r['policy'] for r in data)
                least=min(r['cost48'] for r in data)
                complete=[r for r in data if r['total_cost']!='']
                min_final=min((r['total_cost'] for r in complete),default='')
                low=[r for r in data if r['cost48']==least]
                low_ok=[r for r in low if r['total_cost']!='']
                totals.append(dict(early=n,scope='fixed' if repeated else 'all',hours=target,settings=len(data),
                    **{name:count[name] for name in [*POLICIES,'none']},min_cost48=least,tied48=len(low),eligible_at_min48=len(low_ok),
                    lowest_final_at_min48=min((r['total_cost'] for r in low_ok),default=''),
                    highest_final_at_min48=max((r['total_cost'] for r in low_ok),default=''),min_final=min_final,
                    also_minimal=sum(r['total_cost']==min_final for r in low_ok)))
    for name,rows in [('options',options),('daily',daily),('events',events),('choices',choices),('summary',totals)]:save(out,name,rows)

if __name__=='__main__':build(Path(sys.argv[1]))
