"""Audit a time-stamped visit file without calling the event simulator."""
from collections import defaultdict

def no_collision(rows):
    by=defaultdict(list)
    for rule,staff,start,end in rows:
        if end<=start:raise ValueError('non-positive duration')
        by[rule,staff].append((start,end))
    for key,tasks in by.items():
        tasks.sort()
        if any(b>c for (_,b),(c,_) in zip(tasks,tasks[1:])):raise ValueError('overlap '+str(key))

def intervals(trace,schedule):
    tasks=[]
    used=defaultdict(int)
    seen=set()
    for r in trace:
        m=r['rule'];v=r['visit'];w=int(r['week'])
        key=m,v
        if key in seen:raise ValueError('duplicate visit')
        seen.add(key)
        start=2880+(w-1)*10080
        a,p,b,c,d,s,h,t,u=map(int,(r[k] for k in 'arrival placed room clear depart start clean post audit'.split()))
        if not (1<=b<=8 and a<=p<=c<=d<=s==h-45<=t-60<=u-90 and u<=start+10080):raise ValueError('sequence')
        tasks.extend([(m,'room'+str(b),p,t),(m,'cleaning',s,h),(m,'terminal',t-15,t),(m,'terminal',u-30,u)])
        if not (420<=s%1440<=855 or 900<=s%1440<=1335):raise ValueError('cleaning shift')
        for x,y in [(t-15,t),(u-30,u)]:
            if x<2880:continue
            k=x%1440
            if (480<=k and k+y-x<=720) or (750<=k and k+y-x<=960):continue
            day=(x-start)//1440
            if not (0<=day<3 and 960<=k and k+y-x<=1200):raise ValueError('desk shift')
            used[m,w,('mon','tue','wed')[day]]+=y-x
    for r in schedule:
        m=r['rule'];w=int(r['week']);d=r['day']
        a,b=map(int,[r['start'],r['end']])
        if a!=2880+(w-1)*10080+1440*('mon','tue','wed').index(d)+960 or b!=a+240:raise ValueError('calendar')
        tasks.append((m,r['staff'],a,b))
        x,y=int(r['active_min']),int(r['idle_min'])
        if x+y!=240 or x<0 or y<0 or int(r['paid_usd'])!=192:raise ValueError('minutes or charge')
        if r['duty']=='ward' and used.pop((m,w,d),0)!=x:raise ValueError('ward use')
    if used:raise ValueError('uncovered desk')
    no_collision(tasks)
    check_trace(trace,schedule)

def check_trace(trace,staff):
    """Match each visit to its own duration inputs and all bookings to worker duties."""
    from pathlib import Path
    import csv
    home=Path(__file__).resolve().parent
    def data(name):
        with (home/name).open() as f:yield from csv.DictReader(f)
    fresh={r['visit']:r for r in data('evaluation/arrivals.csv') if r['q']=='64' and int(r['visit'][-2:])<=12}
    initial={r['visit']:r for r in data('../desk_window/results/episodes.csv') if r['case']=='16-16-60-0-60-60'}
    waiting={r['visit']:r for r in data('../../operations/HA-03/requests.csv')}
    duties={}
    for r in data('training/calendars.csv'):
        for day in ['mon','tue','wed']:duties[r['rule'],r['week'],day]=r[day]
    expected={}
    for r in data('training/retime.csv'):
        w=r['week']
        days=['mon','tue','wed']
        academic=iter([duties['clear',w,day] for day in days if duties['clear',w,day]!='ward'])
        for day,role in zip(days,r['retimed']):
            expected['retimed',w,day,'F']='ward' if role=='W' else next(academic)
            for key in ('clear','limit2'):expected[key,w,day,'F']=duties[key,w,day]
            expected['double',w,day,'F']=duties['academic',w,day]
            expected['double',w,day,'F2']='ward'
    for r in staff:
        if expected.pop((r['rule'],r['week'],r['day'],r['staff']),None)!=r['duty']:raise ValueError('unmatched duty')
        if r['duty']!='ward' and int(r['active_min'])!=(0 if r['duty']=='idle' else 240):raise ValueError('academic use')
    if expected:raise ValueError('absent booking')
    keys={(k,v) for k in ('double','clear','limit2','retimed') for v in fresh.keys()|initial.keys()}
    for r in trace:
        v=r['visit'];keys.remove((r['rule'],v))
        if v in initial:
            if r['week']!='1' or any(r[c]!=initial[v][c] for c in ['arrival','placed','room','clear','depart','start','clean','post'] if initial[v][c]):
                raise ValueError('opening changed')
            if initial[v]['placed']:continue
            raw=waiting[v]
        else:
            raw=fresh[v]
            if r['week']!=raw['week']:raise ValueError('wrong week')
        if r['arrival']!=raw['arrival'] or int(r['clear'])-int(r['placed'])!=int(raw['stay']) or int(r['depart'])-int(r['clear'])!=max(int(raw['forms']),int(raw['transport'])):
            raise ValueError('duration input')
    if keys:raise ValueError('missing visits')
