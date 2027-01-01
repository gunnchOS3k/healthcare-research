"""Private instructor checks. No imported project code, solution tables or historical outputs."""
import csv
import json
from random import Random
from math import hypot,floor
from pathlib import Path
from itertools import product
from fractions import Fraction as F
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from hashlib import sha256

HERE=Path(__file__).resolve().parent
EXAMPLE='1400000US18091042602'


def read(folder,name):
    with (folder/'inputs'/name).open(newline='',encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def sector(rows):
    for t in rows:
        n=int(t['B28001_E001'])
        if n:
            x=sum(int(t[k]) for k in ['B28002_E003','B28002_E012','B28002_E013'])
            x-=int(t['B28003_E003'])+int(t['B28003_E005'])
            yield t['GEO_ID'],n,x


def small_tract(rows,variable):
    # Enumerate small feasible count tables directly. No computed endpoint files.
    r=next(t for t in rows if t['GEO_ID']==EXAMPLE)
    def band(a,b):
        k=f'B2800{a}_E{b:03d}'
        center,radius=int(r[k]),int(r[k.replace('_E','_M')])//4
        return range(max(0,center-radius),center+radius+1)
    points=[]
    for n in band(1,1) if variable else [int(r['B28001_E001'])]:
        values=set()
        for d,w,z in product(band(1,11),band(3,3),band(3,5)):
            c=n-d-w-z
            if d not in band(3,6) or n-d not in band(3,2) or c not in band(3,4):
                continue
            for q,i,j in product(band(2,3),band(2,12),band(2,13)):
                g=n-q-i-j
                if g in band(2,4) and q>=w and i+j>=z and g>=c:
                    values.add(q+i+j-w-z)
        if values:
            for x in values:
                points.append((F(min(n,100)*x,n),n,x))
    return len(set(n for _,n,x in points)),min(points),max(points)


def robust(folder):
    rows=read(folder,'tract_counts.csv')
    other={r['GEO_ID']:r for r in rows if r['GEO_ID'][9:14]!='18097'}
    for path in ('northwest_devices.csv','northwest_cross.csv'):
        sources=read(folder,path)
        check(len(sources)==len(other)==206,'Frame')
        for r in sources:
            check(all(v==other[r['GEO_ID']][k] for k,v in r.items() if k.startswith('B28')),'Inputs')
    marion=sorted(x for g,n,x in sector(rows) if g[9:14]=='18097')
    _,a,b=small_tract(rows,False)
    return sum(marion[-10:]),a[2],b[2]


def contact_limits(folder):
    rows=read(folder,'tract_counts.csv')
    ranked=sorted([(F(x*min(100,n),n),g) for g,n,x in sector(rows) if g[9:14]!='18097'],
                  key=lambda y:(-y[0],y[1]))
    # Greedy quota requirement independently checks the split search.
    totals=[]
    for k in range(4):
        base=[]
        for c in ('18089','18091','18127'):
            base.extend([row for row in ranked if row[1][9:14]==c][:k])
        best=base+[r for r in ranked if r not in base][:10-len(base)]
        totals.append(f'{float(sum(v for v,g in best)):.8f}')
    count,a,b=small_tract(rows,True)
    return tuple(totals),count,(a[1],a[2]),(b[1],b[2])


def forecast_holdout(folder):
    history=[tuple(int(t[k]) for k in ['Meadow','Harbor','Central','Market']) for t in read(folder,'demand.csv')]
    weeks=[tuple(sum(col) for col in zip(*history[-63+d:-7:7])) for d in range(7)]
    # Rebuild the primary two methods directly from date lags and exact fractions.
    sums=[0,0]
    for seed in range(4100,4132):
        rand=Random(seed)
        past=list(history)
        for d in range(84):
            supply=floor(F(sum(weeks[d%7]),8)+F(1,2))
            forecasts=[[],[]]
            for j in range(4):
                def measure(k):
                    v=past[-k][j]
                    return 3*v//4 if k<=7 and j<2 else v
                forecasts[0].append(sum(measure(k) for k in (7,14,21,28)))
                recent=sum(measure(k) for k in range(1,8))
                near=sorted(range(7,57,7),key=lambda k:abs(recent-sum(measure(k+i) for i in range(1,8))))
                forecasts[1].append(sum(measure(k) for k in near[:3]))
            actual=[max(0,(s+4)//8+floor(rand.random()*(2*r+1))-r) for s,r in zip(weeks[d%7],[2,3,8,6])]
            if 28<=d<56:
                for j,amount in enumerate((6,4)):
                    moved=min(amount,actual[j+2])
                    actual[j+2]-=moved
                    actual[j]+=moved
            for which,weights in enumerate(forecasts):
                quota=[F(s*supply,sum(weights)) for s in weights]
                counts=list(map(floor,quota))
                order=sorted(range(4),key=lambda k:(counts[k]-quota[k],(k-d)%4))
                for area in order[:supply-sum(counts)]:
                    counts[area]+=1
                check(sum(counts)==supply,'Capacity')
                sums[which]+=sum(max(0,x-y) for x,y in zip(actual,counts))-max(0,sum(actual)-supply)
            past.append(tuple(actual))
    return tuple(F(v,32) for v in sums)


def transport_bound(folder):
    rows=read(folder,'itinerary.csv')
    totals=[]
    for limit in (0,5):
        robust=set()
        for s in range(555,841,15):
            for i,j in product(rows,repeat=2):
                # At either end of each interval, require every condition for both days.
                for e,delay,u,v,duration in product((0,limit),(0,30),(5,30),(5,30),(120,180)):
                    arrival=int(i['stop_out'])+delay+u
                    finish=s+e+duration
                    if not (arrival<=s-10 and 0<=s+e-arrival-10<=90 and finish<=840 and
                            0<=int(j['stop_back'])-finish-v-10<=90):
                        break
                else:
                    robust.add(s)
        totals.append(tuple(sorted(robust)))
    return tuple(totals),sum(int(r['B08201_E002']) for r in read(folder,'households.csv') if 'County' in r['NAME'])


def benefit_overlap(folder):
    weights={r['id']:set() for r in read(folder,'partners.csv') if r['day']=='1'}
    no_vehicle={}
    for t in read(folder,'tracts.csv'):
        g=t['GEO_ID']
        no_vehicle[g]=int(t['B08201_E002'])
        for s in read(folder,'partners.csv'):
            y=111*(float(s['lat'])-float(t['lat']))
            x=83*(float(s['lon'])-float(t['lon']))
            if s['day']=='1' and hypot(x,y)<=20*24/(60*1.25):
                weights[s['id']].add(g)
    base=set.union(*(v for k,v in weights.items() if k.startswith('H')))
    mass=lambda ids:sum(no_vehicle[g] for g in ids-base)
    def two(left,right):
        a,b=weights[left],weights[right]
        # Direct assignment of the exclusive parts, then whatever fits of the shared part.
        fixed=min(3000,mass(a-b))+min(3000,mass(b-a))
        return fixed+min(6000-fixed,mass(a&b))
    return two('B','C'),two('A','C')


def payment_timing(folder):
    data=read(folder,'months.csv')
    values=[]
    for receive in (28,5):
        balance=3000000
        low=balance
        negative=0
        for index in range(720):
            month,day=index//30+1,index%30+1
            if month<=12 and day in (10,25):
                amount=600000+7500*int(data[month-1]['visits'])
                balance-=amount//2+(day==25)*(amount%2)
            if 3<=month<=14 and day==receive:
                r=data[month-3]
                balance+=int(r['members'])*(1456 if int(r['process_pct'])>=90 else 1344)
            if (month,day)==(16,28):
                balance+=sum(500*int(r['members'])-50*int(r['outside_dollars']) for r in data)
            low=min(balance,low)
            negative+=balance<0
        values.append((negative,low,balance))
    return tuple(values)


def scheduling(folder):
    terms=json.loads((folder/'inputs/terms.json').read_text(),parse_float=F)
    values=[]
    for window in [12,1]:
        pv=-terms['startup_usd']
        for y in range(1,terms['years']+1):
            pool=convert=paid=0
            for m in range(1,13):
                pool+=F(terms['paid_overtime_hours'],6 if m<=4 else 24)
                if y>1:
                    convert+=terms['yearly_released_hours']*F(80,100)*F(55,100)/12
                if m%window==0:
                    paid+=min(pool,convert)
                    pool=convert=0
            pv+=(paid*terms['wage_usd']-terms['annual_fee_usd']-(y==1)*terms['training_usd'])/(1+terms['rate'])**y
        values.append(f'{float(pv):.2f}')
    return tuple(values)


def evaluate(test):
    name=test.__name__+'.zip'
    hashes={f:h for h,f in (r.split() for r in (HERE/'archives.sha256').read_text().splitlines())}
    check(sha256((HERE/name).read_bytes()).hexdigest()==hashes[name],'Archive hash')
    with TemporaryDirectory(dir=HERE) as tmp,ZipFile(HERE/name) as z:
        dest=Path(tmp)
        for p in z.namelist():
            check((dest/p).resolve().is_relative_to(dest),'Unsafe archive path')
        z.extractall(dest)
        return test(dest)


CASES=(robust,contact_limits,forecast_holdout,transport_bound,benefit_overlap,payment_timing,scheduling)
if __name__=='__main__':
    for test in CASES:
        print(test.__name__,evaluate(test))
