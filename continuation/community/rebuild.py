"""Recheck every local cell and subset variance replicate tables from the downloaded release."""
import csv, hashlib, io, sys
from pathlib import Path
from zipfile import ZipFile

here = Path(__file__).resolve().parent
raw = Path(sys.argv[1])
dest = Path(sys.argv[2])
dest.mkdir(exist_ok=True, parents=True)

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

for line in (here/'acquisition.log').read_text().splitlines()[-7:]:
    digest, name = line.split()
    check(hashlib.sha256((raw/name).read_bytes()).hexdigest()==digest, name)
    print('Release SHA-256 matches', name)

def subset(filename, gaz=False):
    found={}
    with (raw/filename).open(encoding='latin1') as f:
        rows=csv.DictReader(f, delimiter='\t' if gaz else '|')
        for row in rows:
            key='1400000US'+row['GEOID'] if gaz else row['GEO_ID']
            if key.startswith(('1400000US18089','1400000US18091','1400000US18127')):
                check(key not in found, 'Duplicate geography '+key)
                found[key]={k.strip():v.strip() for k,v in row.items() if k and v}
    check(len(found)==206,filename)
    return found

names=subset('Geos20245YR.txt')
points=subset('2024_gaz_tracts_18.txt',True)
computer, internet, car = [subset('acsdt5y2024-'+t+'.dat') for t in ('b28001','b28002','b08201')]
check(all(s.keys()==names.keys() for s in (points,computer,internet,car)), 'Tract mismatch')
for filename in ('vehicles.csv','tracts.csv'):
    with (here/filename).open() as src,(dest/filename).open('w',newline='') as out:
        order=next(csv.reader(src))
        w=csv.DictWriter(out,order,lineterminator='\n')
        w.writeheader()
        for k in sorted(names):
            row=dict(**computer[k])
            row.update(internet[k])
            row.update(car[k])
            row.update(NAME=names[k]['NAME'],lat=points[k]['INTPTLAT'],lon=points[k]['INTPTLONG'])
            w.writerow({f:row[f] for f in order})
    check((dest/filename).read_bytes()==(here/filename).read_bytes(),filename)
    print(filename,'matches original extract exactly',len(names),'rows',len(order),'columns')

data={}
reps=['Var_Rep'+str(i) for i in range(1,81)]
for t,chosen,source in [('B28001','11',computer),('B28002','4',internet)]:
    with ZipFile(raw/(t+'_18.csv.zip')) as z, z.open(z.namelist()[0]) as fh:
        rows=csv.DictReader(io.TextIOWrapper(fh,encoding='latin1'))
        check(rows.fieldnames[9:]==reps,'Replicate keys')
        next(rows)
        check(next(rows)['TITLE'].split() == ['Universe:','Households'],'Universe')
        for r in rows:
            k,i=r['GEOID'],r['ORDER']
            if k not in names or i not in ('1',chosen):
                continue
            key=(k,t,i)
            check(key not in data and r['TBLID']==t,'Duplicate or wrong table')
            for a,b in [('E','ESTIMATE'),('M','MOE')]:
                check(source[k][t+'_'+a+i.zfill(3)]==r[b],str((key,b,r[b])))
            data[key]=[int(r[c]) for c in reps]
check(len(data)==206*4,'Incomplete replicate files')
with (dest/'replicates.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['GEO_ID','table','line',*reps])
    for k in sorted(names):
        check(data[k,'B28001','1']==data[k,'B28002','1'],k+' unmatched denominators')
    for key in sorted(data):
        w.writerow([*key,*data[key]])
print('All four estimates and margins agree in 206 tracts. Shared denominator matches across all 16480 tract-replicate pairs.')
