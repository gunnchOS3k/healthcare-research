"""Independent checks from raw records, using interval union and integer search."""
from collections import defaultdict
from itertools import product
from records import HERE,load,read,check


def equal(row,**kw):
    for k,v in kw.items():
        check(row[k]==str(v),f'{row} differs at {k}, expected {v}')


def table(label,keys,n):
    rows=read(HERE/'results'/(label+'.csv'))
    data={tuple(r[k] for k in keys):r for r in rows}
    check(n==len(rows)==len(data),'Row or key count '+label)
    return data


def valid(a,b,stops,rule,w):
    intervals=[(t-w,t) for t in stops]
    if rule=='fixed':
        return any(lo<=a<=b<=hi for lo,hi in intervals)
    # Combine closed intervals. Gaps narrower than one minute are not ignored.
    through=None
    for left,right in intervals:
        if through is None:
            if left<=a<=right:
                through=right
        elif left<=through:
            through=right
        if through is not None and through>=b:
            return True
    return False


def search(a,b,stops,rule):
    lo,hi=-1,1440
    if not valid(a,b,stops,rule,hi):
        return None
    while hi-lo>1:
        w=(lo+hi)//2
        if valid(a,b,stops,rule,w):
            hi=w
        else:
            lo=w
    check(valid(a,b,stops,rule,hi) and (hi==0 or not valid(a,b,stops,rule,hi-1)), 'Threshold not sharp')
    return hi


def edges(trip,hours,limit,stress,row):
    start,close=hours
    cases=[]
    for d,p,dur,q in product((0,30),(5,limit),(120,240 if stress=='long_visit' else 180),
                             (5,limit+(15 if stress=='return_plus15' else 0))):
        site=trip[2]+d+p
        registration=max(start,site)
        cases.append((registration,registration-site,registration+dur,registration+dur+q+10))
    arrivals,idle,finish,returns=zip(*cases)
    gate='timing'
    if stress in ('outbound_link_lost','return_link_lost','no_intake'):
        gate=stress
    elif max(idle)>(0 if stress=='no_early_wait' else 90):
        gate='early_wait'
    elif max(arrivals)>close:
        gate='registration'
    elif stress!='register_only' and max(finish)>close:
        gate='completion'
    equal(row,first_entry=min(arrivals),last_entry=max(arrivals),early_idle=max(idle),
          latest_finish=max(finish),min_ready=min(returns),max_ready=max(returns),gate=gate)
    return (min(returns),max(returns)) if gate=='timing' else None


def timing(trips,days):
    controls=['day','link_cap','grid','choice','stress']
    summaries=table('travel',controls,80)
    intervals=table('intervals',['day','link_cap','stress','row'],68)
    data=table('schedules',controls+['extra'],11226)
    processed=0
    tested=set()
    for state,summary in summaries.items():
        day,link,grid,rule,stress=state
        spans=[]
        for trip in trips:
            k=day,link,stress,str(trip[0])
            tested.add(k)
            spans.append(edges(trip,days[day],int(link),stress,intervals[k]))
        times={t[3] for t in trips}
        if stress=='lost_return3':
            times.remove(882)
        extra=[None]
        if int(grid):
            extra.extend(t for t in range(0,1440,int(grid)) if 522<=t<=1002 and t not in times)
        achievable=defaultdict(list)
        at_cap=defaultdict(list)
        for t in extra:
            label='none' if t is None else str(t)
            stops=sorted(times if t is None else times|{t})
            row=data[(*state,label)]
            values=[]
            missed=0
            for span in spans:
                w=None
                if span is not None:
                    w=search(*span,stops,rule)
                    if rule=='flexible' and not valid(*span,stops,rule,90):
                        missed+=int(all(valid(q,q,stops,rule,90) for q in span))
                values.append(w)
            numeric=[w for w in values if w is not None]
            double=min((max(a,b) for j,a in enumerate(numeric) for b in numeric[j+1:]),default='impossible')
            protected=[q for q in numeric if q<=90]
            peak=max(protected,default='none')
            equal(row,**{'wait'+str(j):('impossible' if w is None else w) for j,w in enumerate(values,1)},
                  wait_for_two=double,protected_90=len(protected),endpoint_false_90=missed)
            if double!='impossible':
                achievable[double].append(label)
            at_cap[len(protected)].append((peak,label))
            processed+=1
        floor=min(achievable,default='impossible')
        extra_best=achievable[floor][0] if achievable else 'none'
        n=max(at_cap)
        peak,label=min(at_cap[n],key=lambda p:p[0])
        equal(summary,wait_for_two=floor,extra_for_two=extra_best,protected_90=n,extra_at_90=label,
              peak_at_90=peak,schedules=len(extra),verified_routes=0)
    check(processed==len(data) and len(tested)==len(intervals),'Incomplete timing coverage')
    return len(summaries),len(tested),processed


def households(vehicles,devices,cross):
    rows=table('tracts',['tract'],206)
    summary=table('boundary',['area'],4)
    ids=lambda rs:{r['GEO_ID']:r for r in rs}
    source1,source2=ids(devices),ids(cross)
    sums=defaultdict(list)
    for v in vehicles:
        key=v['GEO_ID']
        zone=key[9:14]
        n,no_car=int(v['B08201_E001']),int(v['B08201_E002'])
        d,c=source1[key],source2[key]
        # Non-broadband total minus computer households with dial-up or no subscription.
        gap=int(d['B28002_E003'])+int(d['B28002_E012'])+int(d['B28002_E013'])
        gap-=int(c['B28003_E003'])+int(c['B28003_E005'])
        # Search every attainable joint count via the other three cells.
        possible=[u for u in range(no_car+1) if gap-u>=0 and n-no_car-gap+u>=0]
        check(possible==list(range(possible[0],possible[-1]+1)),'Unexpected hole')
        equal(rows[key,],county=zone,households=n,no_vehicle=no_car,digital_gap=gap,
              min_both=possible[0],max_both=possible[-1])
        for code in (zone,'NW'):
            sums[code].append((n,no_car,gap,possible[0],possible[-1]))
    for area,values in sums.items():
        n,v,d,lo,hi=map(sum,zip(*values))
        pool=[q for q in range(v+1) if 0<=d-q<=n-v]
        equal(summary[area,],tracts=len(values),empty=sum(r[0]==0 for r in values),
              households=n,no_vehicle=v,digital_gap=d,tract_min=lo,tract_max=hi,
              pooled_min=pool[0],pooled_max=pool[-1],upper_reduction=pool[-1]-hi)
    return len(rows),len(summary)


if __name__=='__main__':
    trips,days,_,*tracts=load()
    print('Summary, interval and candidate rows',timing(trips,days))
    print('Tract and area checks',households(*tracts))
