"""Check a separate local ACS extract. No original replacement or availability claim."""
from check import D,SOURCES,CHECK,rows,check,encode,date
from pathlib import Path
import sys,csv,math,re
from collections import defaultdict
IDs=('1600000US1714000','0500000US18089','0500000US18127','0500000US18091')
CODES={x[-5:] for x in IDs[1:]}
SIZE={'1','2','3','4+'}
def dates(today=CHECK):
    out=[]
    for basis,d in [('end of survey years',date(2024,12,31)),('announced public release',date(2026,1,29))]:
        limit=d.replace(year=d.year+2)
        out.append(dict(as_of=today,basis=basis,anchor=d,second_anniversary=limit,days_past_anniversary=(today-limit).days,older_than_two_years=int(today>limit)))
    return out
def counts(r,columns):
    check(all(re.fullmatch('[0-9]+',r.get(m,'') or '') for m in columns),('missing or invalid cell',r['GEO_ID']))
    a,b,c,d=[int(r[k]) for k in columns]
    check(a>=c,('numerator exceeds universe',r['GEO_ID']))
    return a,c
def frame(path):
    values=[r['GEO_ID'] for r in rows(path)]
    check(values and len(values)==len(set(values)),'invalid control frame')
    return set(values)
def geography(area,size,tract,expected=None):
    units={};strata={};seen=set();collection=defaultdict(list)
    keys=['B08201_E001','B08201_M001','B08201_E002','B08201_M002']
    for r in area:
        id=r['GEO_ID']
        check(id in IDs and id not in units,'unexpected or duplicate area')
        units[id]=counts(r,keys)
        check(units[id][0]>0,'empty area')
    check(set(units)==set(IDs),'missing area')
    for r in size:
        id=(r['GEO_ID'],r['size'])
        check(id[0] in units and id[1] in SIZE and id not in strata,'duplicate or unknown stratum')
        strata[id]=counts(r,['households','households_moe','no_vehicle','no_vehicle_moe'])
    check(len(strata)==len(IDs)*len(SIZE),'incomplete size bridge')
    for r in tract:
        key=r['GEO_ID']
        check(re.fullmatch('1400000US[0-9]{11}',key) and key not in seen and key[9:14] in CODES,'duplicate or unexpected tract')
        seen.add(key)
        a,b=counts(r,keys)
        lat,lon=float(r['lat']),float(r['lon'])
        check(-90<=lat<=90 and -180<=lon<=180,'invalid coordinates')
        collection[key[9:14]].append((a,b))
    check(set(collection)==CODES,'missing county')
    if expected is None:expected=frame(D.parents[1]/'community/vehicles.csv')
    check(seen==expected,'tract frame mismatch, including zero households')
    out=[]
    for id in IDs:
        n,x=units[id]
        check([sum(strata[id,z][i] for z in SIZE) for i in [0,1]]==[n,x],('size reconciliation',id))
        group=collection.get(id[-5:],[])
        if group:check([sum(y[i] for y in group) for i in [0,1]]==[n,x],('tract reconciliation',id))
        out.append(dict(area=id,households=n,without_vehicle=x,percent=format(100*x/n,'.8f'),strata=4,tracts=len(group),positive=sum(row[0]>0 for row in group)))
    return out
def compare(folder):
    expected=None if folder.resolve()==SOURCES.resolve() else frame(folder/'frame.csv')
    return geography(*(rows(folder/file) for file in ['households.csv','sizes.csv','tracts.csv']),expected=expected)
def original():
    result=compare(SOURCES)
    areas=rows(SOURCES/'results/areas.csv')
    check(len(areas)==len(result),'original area count')
    for r,a,h in zip(result,areas,rows(SOURCES/'households.csv')):
        check((h['NAME'],r['households'],r['without_vehicle'],r['percent'])==
              (a['geography'],int(a['households']),int(a['no_vehicle']),a['no_vehicle_pct']),'original summary')
    return {'dates.csv':dates(),'areas.csv':result}
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--inspect':
        folder=Path(sys.argv[2]).resolve()
        check(folder!=SOURCES.resolve(),'use default for the historical extract')
        print(encode(compare(folder)).decode(),end='')
    else:
        if sys.argv[1:] not in ([],['--write']):raise SystemExit('Use --inspect DIRECTORY or no arguments')
        for file,data in original().items():
            if '--write' in sys.argv:(D/file).write_bytes(encode(data))
            check((D/file).read_bytes()==encode(data),file)
