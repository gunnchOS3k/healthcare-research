"""Rebuild local margins from the same seeded demand and the same 48 clean windows."""
import csv
from collections import deque
from hashlib import sha256
from heapq import heappop, heappush
from itertools import product
import json
import math
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
PROJ=HERE/'../../../projects'
LAB=HERE/'../../labs'
RULES=('rows','strict','reconcile','expanded')
CLEAN=('original','reverse','converted')
FAULT=('mis_scaled','cycles','swapped','slots')
VARIANTS=CLEAN+FAULT
PLANS=('base','intake','bay','reset')
FACTORS=('1','1.25')
DURATIONS=(10,15,20)
DEVICES='ABCD'
FIELDS='faulty clean detected missed false_alarms quiet_clean'.split()


def need(condition, detail):
    if not condition:
        raise ValueError(detail)


def freeze():
    manifest=HERE/'inputs.sha256'
    need(sha256(manifest.read_bytes()).hexdigest()==
         '974486a22b49050dbfc917c9ddc93ee33fbc4bfce40c0ecaeaae31bb8cc55d9f','manifest changed')
    for line in manifest.read_text().splitlines():
        expected,file=line.split('  ',1)
        need(sha256((HERE/file).read_bytes()).hexdigest()==expected,f'changed input {file}')


def read(path):
    with path.open(newline='',encoding='utf8') as f:
        reader=csv.DictReader(f)
        need(reader.fieldnames and len(set(reader.fieldnames))==len(reader.fieldnames),'bad header')
        data=list(reader)
    need(data and all(None not in r and all(r.values()) for r in data),f'missing field in {path}')
    return data


def index(rows,keys,expected):
    result={}
    for row in rows:
        need(all(k in row and str(row[k]).strip() for k in keys),'empty identity')
        key=tuple(row[k] for k in keys)
        need(key not in result,f'duplicate {key}')
        result[key]=row
    required=set(expected)
    need(set(result)==required,f'key mismatch, missing {len(required-set(result))}, extra {len(set(result)-required)}')
    return result


def demand(seed,factor):
    # Same draw order as the extension. No new days or fitted parameters.
    uniform=random.Random(seed).random
    jobs=[]
    for left,right,hourly in ((0,120,4),(120,360,6),(360,480,4)):
        arrival=left
        while True:
            arrival-=math.log1p(-uniform())*60/(float(factor)*hourly)
            if arrival>=right:
                break
            jobs.append((arrival,12+12*uniform(),30+60*uniform()))
    return jobs


def run_day(jobs,plan,duration,config):
    """Chronological events. Free bays form a FIFO by ready time."""
    need(plan in PLANS and duration in DURATIONS,'unregistered design')
    roles=config['roles']
    counts={r:roles[r]['count']+int(r==plan) for r in roles}
    wages={r:roles[r]['shift_usd'] for r in roles}
    payroll=sum(wages[r]*counts[r] for r in roles)
    close=config['planned_end_min']
    last={r:[0.]*counts[r] for r in roles}
    def book(role,request,length):
        free=last[role]
        j=min(range(len(free)),key=free.__getitem__)
        free[j]=max(free[j],request)+length
        return free[j]
    times=[]
    holds={}
    for j,(arrival,intake,stay) in enumerate(jobs):
        need(arrival>=0 and intake>0 and stay>0 and (j==0 or jobs[j-1][0]<=arrival),'invalid visits')
        finish=book('intake',arrival,intake)
        holds[j]=max(0.,finish-intake-arrival)
        heappush(times,(finish,2,j))  # intake completion
    free=deque(range(counts['bay']))
    waiting=deque()
    served=set()
    while times:
        t,event,i=heappop(times)
        if event==0:  # bay departure, reserve next reset worker in departure order
            ready=book('reset',t,duration)
            need(ready>=t+duration,'reset shortened')
            last['bay'][i]=ready
            heappush(times,(ready,1,i))
        elif event==1:
            free.append(i)
        else:
            waiting.append((i,t))
        while waiting and free:
            visit,ready_for_bay=waiting.popleft()
            bay=free.popleft()
            need(last['bay'][bay]<=t and visit not in served,'premature or repeated assignment')
            served.add(visit)
            holds[visit]+=t-ready_for_bay
            heappush(times,(t+jobs[visit][2],0,bay))
    need(len(served)==len(jobs) and not waiting and sorted(free)==list(range(counts['bay'])),'unfinished day')
    overtime=math.fsum(max(0,t-close)*wages[r]*1.5/close for r,ends in last.items() for t in ends)
    wait=math.fsum(holds.values())/len(jobs) if jobs else 0.
    return payroll,overtime,wait


def payroll_inputs():
    config=json.loads((PROJ/'EX-01/assumptions.json').read_text())
    need(config['planned_end_min']==600 and config['payroll_cap_usd']==3600,'different payroll assumptions')
    daily=[]
    for factor,i in product(FACTORS,range(100)):
        seed=9200000+i
        jobs=demand(seed,factor)
        for duration,plan in product(DURATIONS,PLANS):
            pay,ot,wait=run_day(jobs,plan,duration,config)
            daily.append(dict(factor=factor,reset_min=duration,plan=plan,day=i,seed=seed,
                              visits=len(jobs),scheduled_usd=pay,overtime_usd=ot,mean_wait_min=wait,
                              over=int(ot>config['payroll_cap_usd']-pay)))
    return daily


def payroll_checks(daily,saved):
    source=index(saved,['setting'],[(f'{f}-{p}-{r}',) for f,p,r in product(FACTORS,PLANS,DURATIONS)])
    keys=index(daily,['factor','reset_min','plan','day'],product(FACTORS,DURATIONS,PLANS,range(100)))
    control=[]
    for f,d,p in product(FACTORS,DURATIONS,PLANS):
        setting=f'{f}-{p}-{d}'
        ref=source[setting,]
        rows=[keys[f,d,p,i] for i in range(100)]
        for i,r in enumerate(rows):
            need(r['seed']==9200000+i and r['visits']==keys[f,d,'base',i]['visits'],'day mismatch')
            need(r['scheduled_usd']==int(ref['daily_pay_usd']) and
                 r['scheduled_usd']<=3600 and r['overtime_usd']>=0 and r['mean_wait_min']>=-1e-11,'cost or wait')
            need(r['over']==int(r['overtime_usd']>3600-r['scheduled_usd']),'breach coding')
        out=dict(setting=setting,days=len(rows),scheduled_usd=rows[0]['scheduled_usd'])
        for name,col in [('linked_wait_min','mean_wait_min'),('daily_ot_usd','overtime_usd')]:
            actual=math.fsum(r[col] for r in rows)/len(rows)
            need(abs(actual-float(ref[name]))<=.00000050001,f'{setting}: {name} mismatch')
            out[name]=ref[name]
            out['rebuilt_'+name]=f'{actual:.9f}'
        out['over_cap_days']=sum(r['over'] for r in rows)
        need(out['over_cap_days']==int(ref['over_cap_days']),'budget count')
        control.append(out)
    return keys,control


def alarm_observations():
    clean=read(PROJ/'HI-03/clean.csv')
    source=index(clean,['device','seq'],product(DEVICES,map(str,range(120))))
    records=[]
    for device,m in product(DEVICES,range(12)):
        start=10*m
        raw=[]
        for s in range(start,start+10):
            r=source[device,str(s)]
            deg=float(r['value'])
            need(r['unit'] in ('deg/s','rad/s') and math.isfinite(deg),'unexpected source unit')
            raw.append((s,int(r['time_ms']),deg,r['unit']))
        for v in VARIANTS:
            # Receivers below only see identity, time and labels.
            edited=list(raw)
            if v=='reverse':
                edited.reverse()
            if v in ('converted','mis_scaled'):
                scale=60 if v=='converted' else 1
                degrees=[(math.degrees(x) if u=='rad/s' else x) for _,_,x,u in raw]
                edited=[(s,t,y*scale,'deg/min') for (s,t,_,_),y in zip(raw,degrees)]
                need(any(abs(x/60-y)>1e-8 for (_,_,x,_),y in zip(edited,degrees))==(v=='mis_scaled'),'scale')
            if v=='cycles':
                edited=[(s,t,x,'cycles') for s,t,x,_ in raw]
            if v=='swapped':
                edited=[(s,raw[1-j][1] if j<2 else t,x,u) for j,(s,t,x,u) in enumerate(raw)]
            if v=='slots':
                edited[2],edited[4]=raw[1],raw[3]
            duplicate_or_gap=sorted(r[0] for r in edited)!=list(range(start,start+10))
            deviation=max(abs(t-(3000+6000*s)) for s,t,_,_ in edited)
            units={r[3] for r in edited}
            records.append(dict(variant=v,device=device,minute=m+1,faulty=int(v in FAULT),
                                rows=int(len(edited)!=10),
                                strict=int(duplicate_or_gap or deviation>50 or units!={'deg/s'}),
                                reconcile=int(duplicate_or_gap or deviation>250 or 'cycles' in units or 'deg/min' in units),
                                expanded=int(duplicate_or_gap or deviation>250 or 'cycles' in units)))
    return records


def alarm_checks(records,saved):
    source=index(saved,['setting'],[(rule+' '+v,) for rule,v in product(RULES,VARIANTS+('all',))])
    keys=index(records,['variant','device','minute'],product(VARIANTS,DEVICES,range(1,13)))
    for r in records:
        need(r['faulty']==int(r['variant'] in FAULT),'wrong truth class')
        need(all(r[k] in (0,1) for k in RULES),'invalid alarm')
    checks=[]
    for (setting,),ref in source.items():
        rule,v=setting.split()
        group=[r for r in records if v=='all' or r['variant']==v]
        n=sum(r['faulty'] for r in group)
        found=sum(r[rule] for r in group if r['faulty'])
        false=sum(r[rule] for r in group if not r['faulty'])
        values=[n,len(group)-n,found,n-found,false,len(group)-n-false]
        need(values==[int(ref[k]) for k in FIELDS],'class denominator or outcome mismatch')
        checks.append(dict(setting=setting,**dict(zip(FIELDS,values))))
    return keys,checks
