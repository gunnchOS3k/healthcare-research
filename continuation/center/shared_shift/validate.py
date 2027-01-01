"""Held-out policy evaluation for prespecified academic delay allowances."""
import sys
from pathlib import Path
from statistics import mean
from shifts import inputs,verify,read,dump,PATTERNS,ward,demand,calendar
from score import load,summarize

def check(out):
    verify('frontier.sha256')
    weeks,old=inputs()
    ref=load()
    plans={x:ref[x] for x in ('clear','limit2')}
    catalog={};roster=[];requests=[]
    for r in read('budgets.csv'):
        name=r['max_ward']+'-'+r['budget']
        if not int(r['feasible']):continue
        plans[name]=r['calendar'].split()
        a,b=calendar(weeks,plans[name])
        assert sum(x['open'] for x in a)==int(r['block_weeks'])<=int(r['budget'])
        assert sum(x['ward_h'] for x in a)==4*int(r['ward_shifts'])<=4*int(r['max_ward'])
        assert len(b)==64 and max(x['delay'] for x in b)<=2 and sum(x['delay'] for x in b)==int(r['block_weeks'])
        roster.extend(dict(name=name,**x) for x in a)
        requests.extend(dict(name=name,**x) for x in b)
        catalog[name]=r
    runs=[];raw=[];summaries=[]
    out.mkdir()
    for q in range(192,320):
        outcomes={}
        for w,*_ in weeks:
            data=demand(q,w,12)
            for pattern in PATTERNS:
                x,_=ward(w,old if w==1 else {},data,pattern)
                outcomes[w,pattern]=x
                raw.append(dict(q=q,week=w,plan=pattern,**x))
        for m,plan in plans.items():
            selected=[outcomes[w,p] for w,p in enumerate(plan,1)]
            runs.append(dict(q=q,name=m,wait=sum(x['wait'] for x in selected),long=sum(x['long'] for x in selected)))
    wait={m:[r['wait']/468 for r in runs if r['name']==m] for m in plans}
    tail={m:[r['long']*100/468 for r in runs if r['name']==m] for m in plans}
    for m in plans:
        diff=summarize([a-b for a,b in zip(wait[m],wait['clear'])],5)
        over=summarize([a-b for a,b in zip(tail[m],tail['clear'])],0)
        half=summarize([x-(a+b)/2 for x,a,b in zip(wait[m],wait['clear'],wait['limit2'])],0)
        summaries.append(dict(name=m,wait_min=round(mean(wait[m]),6),over60_pct=round(mean(tail[m]),6),
                    **{label+'_'+k:r[k] for label,r in [('delta',diff),('tail_pp',over),('half',half)] for k in ('mean','low','high')},
                    wins=diff['below'],ties=diff['tie'],losses=diff['above'],screen=diff['direction']))
    for file,data in [('weeks',raw),('quarters',runs),('scores',summaries),('calendars',roster),('requests',requests)]:
        dump(out/(file+'.csv'),data)
if __name__=='__main__':check(Path(sys.argv[1]))
