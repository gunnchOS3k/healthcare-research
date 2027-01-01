"""Pinned source controls. No prior implementation imported."""
from csv import DictReader
from hashlib import sha256
from itertools import product
from math import sqrt
from pathlib import Path

HERE=Path(__file__).resolve().parent
CONT=HERE.parents[1]
PH=CONT.parent/'projects'/'PH-01'
OLDER=CONT/'extensions'/'people'
FIXED=HERE.parent/'transport_bound'/'tables'
PACKET={'walkin/timetable.csv':OLDER/'itinerary.csv','walkin/windows.csv':HERE/'windows.csv',
        'households/areas.csv':PH/'households.csv','households/vehicle.csv':PH/'tracts.csv',
        'households/device.csv':PH.parent/'PH-02'/'tracts.csv','households/cross.csv':HERE.parent/'access'/'B28003.csv'}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(f):
    with f.open(newline='',encoding='utf-8') as stream:
        return list(DictReader(stream))


def load():
    digest=lambda f:sha256(f.read_bytes()).hexdigest()
    check(digest(HERE/'inputs.sha256')==(HERE/'frozen.txt').read_text().splitlines()[1].split()[0],
          'Manifest mismatch')
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        expected,path=line.split(maxsplit=1)
        check(digest(HERE/path)==expected,'Changed '+path)
    records=[read(p) for p in PACKET.values()]
    times,dayrows,*datasets=records
    trips=[tuple(map(int,r.values())) for r in times]
    windows={r['day']:(int(r['open']),int(r['close'])) for r in dayrows}
    check(len(trips)==4 and all(t[0]==i and t[1]<=t[2]<t[3] for i,t in enumerate(trips,1)), 'Times')
    check(len(dayrows)==len(windows)==3 and all(a<b for a,b in windows.values()), 'Day windows')
    return trips,windows,*datasets


def verify_row(saved, values):
    check(list(saved.values())==list(map(str,values)),f'Control mismatch {saved} against {values}')


def areas(rows):
    old=read(PH/'results.csv')
    extra=read(OLDER/'results'/'areas.csv')
    full=read(PH/'results'/'areas.csv')
    check(len(old)==len(extra)==len(full)==len(rows)==4,'Wrong area count')
    out=[]
    for r,a,b,c in zip(rows,old,extra,full):
        n,ne,v,ve=[int(r['B08201_'+k]) for k in ('E001','M001','E002','M002')]
        share=100*v/n
        value=ve**2-(v*ne/n)**2
        margin=100*sqrt(value if value>=0 else ve**2+(v*ne/n)**2)/n
        common=[r['NAME'],n,ne,v,ve]
        for data,places in ((a,4),(b,6)):
            verify_row(data,common+[round(share,places)])
        check(list(c.values())[:5]==list(map(str,common)) and all(
            abs(float(c[k])-val)<1e-7 for k,val in [('no_vehicle_pct',share),('moe_pp',margin),
            ('lower_pct',max(0,share-margin)),('upper_pct',min(100,share+margin))]), 'Area share or margin')
        out.append(dict(area=r['NAME'],households=n,count_moe=ne,no_vehicle=v,no_vehicle_moe=ve,
                        pct=f'{share:.4f}',approx_moe_pp=f'{margin:.4f}'))
    return out


def flexible(trips,windows):
    ref=read(OLDER/'results/PH-01.csv')
    check(len(ref)==24 and ref==read(CONT/'labs/PH-01/comparison.csv'),'Course file altered')
    cases=product(('Tue','Wed'),(5,15,30),(0,30),(120,180))
    for row,(day,walk,lag,duration) in zip(ref,cases):
        flags=[]
        for _,_,stop,_ in trips:
            finish=max(stop+walk+lag,windows[day][0])+duration
            flags.append(int(any(t[3]>=finish+walk for t in trips) and finish<=windows[day][1]))
        verify_row(row,[f'{day} walk {walk} delay {lag} visit {duration}',sum(flags),0,*flags])
    return len(ref)


def fixed(trips,windows):
    endpoints=read(FIXED/'windows.csv')
    summary=read(FIXED/'settings.csv')
    minima=read(FIXED/'minimum_wait.csv')
    check((len(endpoints),len(summary),len(minima))==(640,258,32),'Fixed table sizes')
    for row in endpoints:
        day,drift,cap,i,j=list(row.values())[:5]
        o,c=windows[day]
        a,b=trips[int(i)-1][2],trips[int(j)-1][3]
        lows=[('opening',o+10),('arrival',a+70)]
        highs=[('closing',c-180-int(drift)),('boarding',b-220-int(drift))]
        if cap!='none':
            lows.append(('post_wait',b-135-int(cap)))
            highs.append(('pre_wait',a+15+int(cap)-int(drift)))
        lo=max(t for _,t in lows)
        hi=min(t for _,t in highs)
        names=lambda seq,x:'+'.join(k for k,v in seq if v==x)
        verify_row(row,[day,drift,cap,i,j,lo,hi,names(lows,lo),names(highs,hi),max(0,hi-lo+1)])
    # Independently scan every nominal start. Use actual time and feasibility at extremes.
    cache={}
    for day,delay,fast in product(('Tue','Wed'),(0,5,15,30),(False,True)):
        open_,close=windows[day]
        allowed=[]
        for start in range(open_+10,close+1):
            end=start+delay+(120 if fast else 180)
            if end>close:
                continue
            for i,_,arr,_ in trips:
                if arr+(5 if fast else 60)>start-10:
                    continue
                for j,_,_,back in trips:
                    if end+(5 if fast else 30)+10<=back:
                        wait=max(start+delay-arr-15,back-start-135)
                        allowed.append((wait,start,i,j))
        cache[day,delay,fast]=allowed
    for r in minima:
        day,lag,grid=list(r.values())[:3]
        candidates=[q for q in cache[day,int(lag),False] if q[1]%int(grid)==0]
        verify_row(r,[day,lag,grid,*min(candidates,default=('','','',''))])
    for r in summary:
        model,lag,cap,grid,omit,day=list(r.values())[:6]
        active='Tue' if day=='both' else day  # The only difference is the later Wednesday closing.
        plans=[s for w,s,i,j in cache[active,int(lag),model=='optimistic']
               if model!='unusable' and j!=int(omit) and s%int(grid)==0 and (cap=='none' or w<=int(cap))]
        verify_row(r,[model,lag,cap,grid,omit,day,len(set(plans)),len(plans),
                      min(plans,default=''),max(plans,default=''),0])
    return len(endpoints),len(summary),len(minima)
