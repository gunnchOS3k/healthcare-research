"""Fixed-estimate algebra. No microdata linkage or timetable weights."""
from collections import defaultdict
from records import check


def index(data):
    keyed={row['GEO_ID']:row for row in data}
    check(len(keyed)==len(data)==206,'Tract keys')
    return keyed


def bounds(n,v,d):
    check(0<=v<=n and 0<=d<=n,'Invalid counts')
    return max(0,v+d-n),min(v,d)


def combine(areas,vehicles,devices,cross):
    vmap,dmap,cmap=map(index,(vehicles,devices,cross))
    check(vmap.keys()==dmap.keys()==cmap.keys(),'Frame mismatch')
    counts=[]
    geography=defaultdict(list)
    targets={row['GEO_ID'][-5:]:row for row in areas if row['GEO_ID'].startswith('050')}
    for ident,v in vmap.items():
        d,c=dmap[ident],cmap[ident]
        county=ident[9:14]
        check(county in targets,'Unexpected county')
        n,absent=int(v['B08201_E001']),int(v['B08201_E002'])
        nc=int(d['B28001_E011'])
        bb=int(d['B28002_E004'])
        total,comp,dial,both,unsub,none=(int(c[f'B28003_E00{i}']) for i in range(1,7))
        check(total==n==int(d['B28001_E001'])==int(d['B28002_E001']) and nc==none and
              comp+none==n and dial+both+unsub==comp and
              min(nc,comp,dial,both,unsub,bb-both)>=0 and bb<=n, 'Inconsistent tract '+ident)
        gap=nc-(bb-both)
        low,high=bounds(n,absent,gap)
        row=dict(tract=ident,county=county,households=n,no_vehicle=absent,digital_gap=gap,
                 min_both=low,max_both=high)
        counts.append(row)
        geography[county].append(row)
    summary=[]
    for group,rows in [*sorted(geography.items()),('NW',counts)]:
        n,v,d,l,h=(sum(r[k] for r in rows) for k in ('households','no_vehicle','digital_gap','min_both','max_both'))
        if group in targets:
            check((n,v)==tuple(int(targets[group][f'B08201_E00{i}']) for i in (1,2)),'County mismatch')
        lo,hi=bounds(n,v,d)
        summary.append(dict(area=group,tracts=len(rows),empty=sum(r['households']==0 for r in rows),
                            households=n,no_vehicle=v,digital_gap=d,tract_min=l,tract_max=h,
                            pooled_min=lo,pooled_max=hi,upper_reduction=hi-h))
    check(sum(r['digital_gap'] for r in counts)==13269,'Original digital result changed')
    return dict(boundary=summary,tracts=counts)
