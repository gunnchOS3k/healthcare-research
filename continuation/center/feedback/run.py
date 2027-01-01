"""Minute-based ward + administrative office. Independent of both previous implementations."""
from pathlib import Path
import csv,itertools,sys
from collections import Counter
D=Path(__file__).resolve().parent
O=D.parents[1]/'operations'
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def save(file,a):
    with file.open('w',newline='') as f:
        w=csv.DictWriter(f,list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
def replay(early,mode,academic,extra,outage):
    if early not in [9,16] or mode not in ['immediate','posted'] or academic not in [0,1] or extra not in [0,2] or outage not in [0,120]:raise ValueError('unknown setting')
    key=f'{early}-{mode}-{academic}-{extra}-{outage}'
    initial=rows(O/'HA-04/discharges.csv');src=rows(O/'HA-03/requests.csv')
    pending=sorted(src[:early]+src[16:],key=lambda r:(int(r['arrival']),r['visit']))
    log={};jobs=[];charges=[];posted=[];audited=set();taught=set();wake=clean_free=0
    def admit(r,t,room):
        vid=r['visit']
        if vid in log:raise ValueError('duplicate')
        end=int(r['clear']) if 'clear' in r else t+int(r['stay'])
        log[vid]=dict(setting=key,visit=vid,room=room,arrival=int(r.get('arrival',0)),placed=t,clear=end,
            depart=end+max(int(r['transport']),int(r['forms'])),start=None,clean=None,release=None,post=None)
    for r in initial:admit(r,0,int(r['room']))
    for day in range(6):
        fee=520+256+25+48*extra+(90 if day==0 and academic else 0)
        lesson=academic
        def available(start,minutes):
            return start>=480 and start+minutes<=960+extra*60 and not (start<750 and start+minutes>720) and not (outage and day==1 and start<660 and start+minutes>540)
        for minute in range(1440):
            t=day*1440+minute
            if t>=clean_free and (420<=minute<=855 or 900<=minute<=1335):
                due=[r for r in log.values() if r['depart']<=t and r['start'] is None]
                if due:
                    x=min(due,key=lambda e:(e['depart'],e['visit']))
                    clean_free=t+45;x.update(start=t,clean=clean_free)
                    if mode=='immediate':x['release']=clean_free
                    fee+=5
            if t>=wake and minute%15==0 and available(minute,15):
                wait=sorted((r['clean'],v) for v,r in log.items() if r['post'] is None and r['clean'] is not None and r['clean']<=t)
                teach=[v for v in posted if v not in taught]
                audit=[v for v in posted if v not in audited]
                if lesson and teach and 780<=minute<=840 and available(minute,60):
                    v,job,duration=teach[0],'teach',60
                    lesson=0;taught.add(v);fee+=40
                elif wait:
                    v,job,duration=wait[0][1],'post',15
                    posted.append(v);log[v]['post']=t+15
                    if mode=='posted':log[v]['release']=t+15
                elif academic and audit and available(minute,30):
                    v,job,duration=audit[0],'audit',30
                    audited.add(v);fee+=8
                else:job=None
                if job:
                    wake=t+duration
                    jobs.append(dict(setting=key,day=day,visit=v,job=job,start=t,end=wake))
            while pending and int(pending[0]['arrival'])<=t:
                busy={r['room'] for r in log.values() if r['release'] is None or r['release']>t}
                if len(busy)>=8:break
                admit(pending.pop(0),t,min(set(range(1,9))-busy))
            if t==1440:board=len(pending)
        charges.append(fee)
        if day==1:unfinished=early+12-len(posted);audit_gap=early+12-len(audited) if academic else 0
        if day>=1 and len(posted)==early+12:break
    else:raise ValueError('incomplete after six days')
    wait=sum(r['placed']-r['arrival'] for r in log.values())
    late=sum(r['placed']-r['arrival'] for v,r in log.items() if v.startswith('L'))
    hold=sum(r['release']-r['clean'] for r in log.values())
    cost=sum(charges); receipts=100*len(posted)
    metrics=dict(setting=key,wait_min=wait,late_min=late,authorization_hold_min=hold,boarders=board,unposted_at48=unfinished,academic_gap_at48=audit_gap,
       days=len(charges),clean_paid_h=16*len(charges),office_paid_h=(8+extra)*len(charges),cart_shifts=2*len(charges),terminal_min=sum(r['end']-r['start'] for r in jobs),
       posts=len(posted),classes=len(taught),audits=len(audited),spend_usd=cost,bridge_usd=max(0,cost-1800),receipts_usd=receipts,settled_usd=1800+receipts-cost)
    return metrics,list(log.values()),jobs
def main(folder):
    folder.mkdir(exist_ok=True,parents=True)
    data=[];episodes=[];jobs=[];paired=[]
    for early,academic,extra,outage in itertools.product([9,16],[0,1],[0,2],[0,120]):
        for mode in ['immediate','posted']:
            m,e,j=replay(early,mode,academic,extra,outage)
            data.append(m);episodes.extend(e);jobs.extend(j)
        a,b=data[-2:]
        paired.append(dict(setting=b['setting'],**{k:b[k]-a[k] for k in ('wait_min','late_min','boarders','unposted_at48','days','audits','spend_usd','bridge_usd')}))
    for f,t in [('scenarios',data),('episodes',episodes),('office',jobs),('differences',paired)]:save(folder/(f+'.csv'),t)
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else D/'results')
