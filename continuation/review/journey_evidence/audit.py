"""Offline G06 checks of aggregate reporting and administrative stage visibility."""
import csv
import hashlib
import heapq
import io
import json
import sys
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path

D = Path(__file__).resolve().parent
Q = D.parents[1] / 'queues/PE-02/inputs/requests.csv'
VIEWS = ('elapsed','review','form','first_desk','complete')


def need(test, label):
    if not test:
        raise ValueError(label)


def read(path):
    return list(csv.DictReader(path.read_text(encoding='utf-8-sig').splitlines()))


def encode(rows):
    buf=io.StringIO()
    out=csv.DictWriter(buf,fieldnames=rows[0],lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
    return buf.getvalue().encode()


def freeze():
    for line in (D/'inputs.sha256').read_text().splitlines():
        h,path=line.split()
        need(hashlib.sha256((D/path).read_bytes()).hexdigest()==h,path)


def notices(query, screen):
    rows=query['records']
    need(len(screen)==len(rows)==query['hits']==9 and len({r['pmid'] for r in rows})==9,'search set')
    for r,s in zip(rows,screen):
        need((r['pmid'],r['doi'])==(s['pmid'],s['doi']), 'citation identity')
        if r['pmid']=='36821535':
            need('Retracted Publication' in r['pubTypeList']['pubType']
                 and s['decision']=='exclude retracted' and {(x['source'],x['id'],x['type']) for x in r['links']}==
                 {('MED','42545954','Erratum in'),('MED','42658836','Retraction in')},'notice chain')
        else:
            need(not r['links'] and 'Retracted Publication' not in r['pubTypeList']['pubType']
                 and not r['title'].upper().startswith('RETRACTED'), 'reopen screen')
    need([s['pmid'] for s in screen if s['decision']=='primary methods']==['36595527'],'comparator')
    need([s['pmid'] for s in screen if s['decision']=='exclude retracted']==['36821535'],'exclusion')


def near_frac(percent,n):
    # Closed display band, deliberately include ties.
    digits=len(percent.partition('.')[2])
    tol=F(1,2*10**digits)
    allowed=[k for k in range(n+1) if abs(F(100*k,n)-F(percent))<=tol]
    return allowed


def fmt(x):
    return f'{float(x):.6f}'


def source_check():
    x={r['field']:r['value'] for r in read(D/'printed.csv')}
    def v(k):return int(x[k])
    totals=[]
    for field in ['abstract','body']:
        n=sum(v(field+'_'+c) for c in ('A','B','C','other'))
        selected=n-v(field+'_other')
        target=v('group1_selected')+v('group2_selected')
        totals.append(dict(partition=field,plans=n,selected=selected,other=v(field+'_other'),
                           selected_minus_conformance=selected-target))
    need(sum(v('group2_'+c) for c in 'ABC')==v('group2_selected') and
         v('group1')+v('group2')==v('plans'),'group accounting')
    rates=[]
    for field,n in [('abstract_A_pct',v('plans')),('previous_pct',v('people')),('single_pct',v('people'))]:
        allowed=near_frac(x[field],n)
        closest=min(range(n+1), key=lambda i:abs(F(100*i,n)-F(x[field])))
        rates.append(dict(field=field,display=x[field],denominator=n,
                          allowed_counts='|'.join(map(str,allowed)) or 'none',nearest_count=closest,
                          nearest_pct=fmt(F(100*closest,n))))
    timing=[]
    for row in read(D/'times.csv'):
        c=row['category']
        count2=v('group2_'+c)
        for completed in (0,1):
            count1=v('body_'+c)-count2-completed*v('incomplete1_'+c)
            entries=[(n,j) for j,n in enumerate([count1,count2],1) if n]
            def vals(field):
                return [(n,F(row[f'group{j}_{field}'])) for n,j in entries]
            mean=sum(n*m for n,m in vals('mean'))/(count1+count2)
            checks={'mean':mean,'min':min(m for _,m in vals('min')),'max':max(m for _,m in vals('max'))}
            checks={key:abs(y-F(row['overall_'+key]))<=F(1,100) for key,y in checks.items()}
            timing.append(dict(category=c,completed_only=completed,group1=count1,group2=count2,
                               derived_mean=fmt(mean),overall_mean=row['overall_mean'],
                               **{k+'_compatible':int(ok) for k,ok in checks.items()}))
    park=[dict(unit='events per outpatient case',numerator=v('outpatient_events'),
               denominator=v('outpatient_cases'),ratio=fmt(F(v('outpatient_events'),v('outpatient_cases'))))]
    return {'partitions':totals,'rates':rates,'pooling':timing,'park':park}


def timeline(day, staff, spaced, duplicate):
    """Separate desk event heap, then reviewer availability by earliest release."""
    arrivals={i:15+q[0]+(6*(i-1) if spaced else 60*((i-1)//10)) for i,q in day.items()}
    pending=[(t,i,False) for i,t in arrivals.items()]
    heapq.heapify(pending)
    ready=[]
    desk=0
    while pending:
        at,i,returning=heapq.heappop(pending)
        _,form,first,second,_=day[i]
        desk=max(desk,at)+(second if returning else first)
        after=desk+(8 if form and not returning else 0)
        if form and duplicate and not returning:
            heapq.heappush(pending,(after,i,True))
        else:
            ready.append((after,i))
    rooms=[0]*staff
    out={}
    for at,i in sorted(ready):
        _,form,first,second,review=day[i]
        start=max(at,heapq.heappop(rooms))
        heapq.heappush(rooms,start+review)
        duration=start+review-arrivals[i]
        queue=duration-first-review-form*(8+second*duplicate)
        need(queue>=0,'negative wait')
        out[i]=(duration,queue)
    return out


@lru_cache(maxsize=100000)
def candidates(left,right,form,first,second,review):
    """Return all (removal, spacing) queue pairs. None denotes hidden information."""
    desk_low,desk_high=(3,7) if first is None else (first,first)
    rev_low,rev_high=(9,17) if review is None else (review,review)
    pairs=set()
    for flag in ((0,1) if form is None else (form,)):
        extra=(range(3,7) if second is None else (second,)) if flag else (0,)
        for x in extra:
            lo=desk_low+rev_low+8*flag
            hi=min(left,right-x,desk_high+rev_high+8*flag)
            for w in range(lo,hi+1):
                pairs.add((left-w,right-w-x))
    need(pairs,'no compatible service')
    return frozenset(pairs)


def measures(x,y):
    return (x-y,int(x>y),int(x>60)-int(y>60))


def assess():
    raw=defaultdict(dict)
    for item in read(Q):
        d,i,dev,form,desk,second,review=map(int,item.values())
        need(i not in raw[d] and form in (0,1) and 3<=desk<=7 and 3<=second<=6 and 9<=review<=17,'key or value')
        raw[d][i]=(dev,form,desk,second,review)
    need(set(raw)==set(range(1,61)) and all(set(g)==set(range(1,61)) for g in raw.values()),'frame')
    prior={(int(r['day']),int(r['id']),int(r['reentry'])):int(r['wait'])
           for r in read(D.parent/'reading_g06/visits.csv')}
    need(len(prior)==7200,'old controls')
    totals=defaultdict(lambda:[0,0,0])
    sums=defaultdict(lambda:[0]*14)
    for staff in [2,3]:
        for d,day in raw.items():
            full={}
            for spaced,back in product((0,1),repeat=2):
                full[spaced,back]=t=timeline(day,staff,spaced,back)
                row=totals[f'{staff}-{spaced}-{back}']
                for i,(elapsed,q) in t.items():
                    if staff==2 and not spaced:
                        need(prior[d,i,back]==q,'old queue')
                    row[0]+=1
                    row[1]+=q
                    row[2]+=elapsed
            for i,(_,f,s,x,u) in day.items():
                a,qa=full[0,0][i]
                b,qb=full[1,1][i]
                prev=None
                for j,view in enumerate(VIEWS):
                    p=candidates(a,b,f if j>=2 else None,s if j>=3 else None,x if j>=4 else None,u if j>=1 else None)
                    need((qa,qb) in p and (prev is None or p<=prev),'containment')
                    prev=p
                    low,high=zip(*[(min(c),max(c)) for c in zip(*(measures(*z) for z in p))])
                    data=[1,a-b,*measures(qa,qb),*measures(a,b),*low,*high]
                    for group in (['all',str(f)] if j>=2 else ['all']):
                        r=sums[staff,view,group]
                        for n,y in enumerate(data):
                            r[n]+=y
    controls=[]
    for row in read(D.parents[1]/'labs/PE-02/comparison.csv'):
        key=row['setting']
        n,w,e=totals[key]
        need(n==3600 and F(fmt(w/n))==F(row['wait_min']) and F(fmt(e/n))==F(row['elapsed_min']),'prior means')
        controls.append(dict(setting=key,n=n,queue_sum=w,elapsed_sum=e,mean_queue=fmt(w/n),mean_elapsed=fmt(e/n)))
    output=[]
    for (staff,view,group),r in sums.items():
        n,elapsed,diff,more,net,naive,proxy,proxynet,lo,minmore,minnet,hi,maxmore,maxnet=r
        output.append(dict(reviewers=staff,visible=view,form_group=group,visits=n,
                           elapsed_delta=fmt(elapsed/n),added_minutes_to_tie=fmt(-elapsed/n) if elapsed<=0 else 'already longer',
                           queue_lower=fmt(lo/n),queue_upper=fmt(hi/n),queue_exact=fmt(diff/n),
                           longer_min=minmore,longer_max=maxmore,longer_exact=more,longer_if_elapsed=proxy,
                           long_net_min=minnet,long_net_max=maxnet,long_net_exact=net,long_net_if_elapsed=proxynet))
    return {'anchors':controls,'bounds':output}


def build():
    freeze()
    notices(json.loads((D.parent/'citation_paths/corrected/G06.json').read_text()),read(D/'screen.csv'))
    return {k+'.csv':encode(v) for k,v in {**source_check(),**assess()}.items()}


if __name__=='__main__':
    need(sys.argv[1:] in ([],['--write']),'usage: python3 -B audit.py [--write]')
    tables=build()
    results=D/'results'
    if sys.argv[1:]:
        results.mkdir(exist_ok=False)
        for k,b in tables.items():(results/k).write_bytes(b)
    need(all((results/k).read_bytes()==b for k,b in tables.items()),'rebuild differs')
    print(len(tables),'tables matched')
