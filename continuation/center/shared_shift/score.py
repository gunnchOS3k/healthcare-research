"""Evaluate fixed calendars. No modification or refitting of training rules."""
import sys
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean,stdev
from math import sqrt
from shifts import D,CUT,WEEK,VOLUMES,PATTERNS,read,dump,inputs,calendar,ward,demand,verify

def load():
    verify('selected.sha256')
    plans={r['rule']:r['calendar'].split() for r in read('training/decisions.csv') if r['status']=='scored'}
    plans['retimed']=[r['retimed'] for r in read('training/retime.csv')]
    plans['double']=['WWW']*13
    return plans

def summarize(rows,limit):
    avg=mean(rows);margin=1.96*stdev(rows)/sqrt(len(rows))
    return dict(mean=round(avg,6),low=round(avg-margin,6),high=round(avg+margin,6),
                half1=round(mean(rows[:64]),6),half2=round(mean(rows[64:]),6),
                below=sum(x<0 for x in rows),tie=sum(x==0 for x in rows),above=sum(x>0 for x in rows),
                direction=('lower' if avg+margin < -limit else 'higher' if avg-margin>limit else 'unclear') if limit else '')

def evaluate(out):
    weeks,old=inputs()
    plans=load()
    acad={m:calendar(weeks,plans['academic' if m=='double' else m]) for m in plans}
    out.mkdir()
    rows=[];visits=[];shifts=[];quarter=[];stats=[];pairs=[];arrivals=[]
    for scenario,(n,delay) in VOLUMES.items():
        count=n*39
        measures=defaultdict(list)
        for q in range(64,192):
            trials={}
            for w,*_ in weeks:
                new=demand(q,w,n)
                if scenario=='surge':
                    arrivals.extend(dict(q=q,week=w,visit=k,arrival=v[0],stay=v[3],forms=v[4],transport=v[5]) for k,v in new.items())
                for p in PATTERNS:
                    a,tr=ward(w,old if w==1 else {},new,p,delay)
                    trials[w,p]=a
                    rows.append(dict(setting=scenario,q=q,week=w,plan=p,**a))
                    if q==64 and scenario=='regular':
                        for name,path in plans.items():
                            if p!=path[w-1] or name not in ('clear','limit2','retimed','double'):continue
                            for k,v in sorted(tr.items()):
                                visits.append(dict(rule=name,week=w,visit=k,**dict(zip('arrival placed room clear depart start clean post audit'.split(),v))))
                            for d,key in enumerate(('mon','tue','wed')):
                                t=CUT+(w-1)*WEEK+1440*d+960
                                duty=acad[name][0][w-1][key]
                                def line(worker,job,used):
                                    shifts.append(dict(rule=name,week=w,day=key,staff=worker,start=t,end=t+240,
                                                       duty=job,active_min=used,idle_min=240-used,paid_usd=192))
                                line('F',duty,a[key] if duty=='ward' else 0 if duty=='idle' else 240)
                                if name=='double':line('F2','ward',a[key])
            for name,path in plans.items():
                cal,req=acad[name]
                extra=39 if name=='double' else 0
                totals=Counter()
                for w,p in enumerate(path,1):totals.update(trials[w,p])
                wage=(39+extra)*192
                total=wage+91*(256+25+480+40)+5*totals['clean']+8*totals['audit']
                used=sum(totals[d] for d in ('mon','tue','wed'))
                assigned=sum(p.count('W') for p in path)
                assert used<=(240-delay)*assigned
                assert (39+extra)*4==assigned*4+sum(12-r['ward_h'] for r in cal)
                assert totals['post']==count+sum(v[7] is None for v in old.values())
                r=dict(setting=scenario,q=q,rule=name,arrivals=count,wait=totals['wait'],long=totals['long'],
                       maximum=max(trials[w,p]['maximum'] for w,p in enumerate(path,1)),old_wait=totals['inherited'],
                       last=max(trials[w,p]['last'] for w,p in enumerate(path,1)),ward_shifts=assigned,
                       office_extra_min=used,handover_min=delay*assigned,backlog=cal[-1]['open'],
                       block_weeks=sum(c['open'] for c in cal),done=sum(c['done'] for c in cal),
                       second_worker_h=extra*4,float_pay=wage,clean=totals['clean'],post=totals['post'],
                       audit=totals['audit'],spend=total,credits=100*totals['post'])
                quarter.append(r)
                measures[name,'mean_min'].append(r['wait']/count)
                measures[name,'over60_pct'].append(100*r['long']/count)
            assert len({r['spend']-r['float_pay'] for r in quarter[-len(plans):]})==1
        for (name,k),v in measures.items():
            stats.append(dict(setting=scenario,rule=name,metric=k,**summarize(v,0)))
        for left,right in [('limit2','clear'),('retimed','clear'),('limit2','retimed')]+[(x,'double') for x in ('academic','ward','clear','limit2','retimed')]:
            for k in ('mean_min','over60_pct'):
                diff=[a-b for a,b in zip(measures[left,k],measures[right,k])]
                pairs.append(dict(setting=scenario,left=left,right=right,metric=k,**summarize(diff,5 if k=='mean_min' else 0)))
    for p,data in [('weeks',rows),('arrivals',arrivals),('visits',visits),('shifts',shifts),('quarters',quarter),('summaries',stats),('pairs',pairs)]:
        dump(out/(p+'.csv'),data)
if __name__=='__main__':evaluate(Path(sys.argv[1]))
