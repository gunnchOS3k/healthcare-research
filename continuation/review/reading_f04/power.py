from pathlib import Path
from functools import lru_cache
import csv
from itertools import product
D=Path(__file__).resolve().parent
INPUT=D/'../../energy/EX-02/inputs'
def read(path):
    return list(csv.DictReader(path.read_text().splitlines()))
LOADS=read(INPUT/'services.csv')
OFFICE={p:tuple(int(row[p])*1000 for row in read(INPUT/'capacity.csv')) for p in ('regular','heat')}
RATING={r['sheet']:{t:int(r['at'+t+'_w']) for t in ('25','40','65')} for r in read(D/'ratings.csv')}
FLOOR={'basic':(1,1,1,1),'extended':(1,2,1,2)}
OPTIONS=('unchanged','energy','archive','ceiling')
TEMPS=('25','40','65','vary')
def columns(setting):
    return ('25','40','65','65','40','25') if setting=='vary' else (setting,)*6

def masks(load):
    return tuple(tuple(int(bool(int(job['id'])&m)) for job in load) for m in range(16))
BITS=masks(LOADS)
def dot(a,b):
    return sum(x*y for x,y in zip(a,b))
SCORE=tuple(int(r['points']) for r in LOADS)
def watts(delta):
    return tuple(int(x['kW'])*1000-(delta if x['job']=='archive' else 0) for x in LOADS)
def facts(path,budget,sheet,temp,effect,option):
    watts_added=effect*5 if option=='ceiling' else 0
    gain=effect*40 if option=='energy' else 0
    archive=effect*10 if option=='archive' else 0
    limits=tuple(min(a,RATING[sheet][t]+watts_added) for a,t in zip(OFFICE[path],columns(temp)))
    return limits,watts(archive),1000*budget+gain

@lru_cache(None)
def states(choices):
    # Count each task's hours. Keep the earliest mask sequence for equal counts.
    prev={(0,0,0,0):()}
    for valid in choices:
        nxt={}
        for count,seq in prev.items():
            for code in valid:
                a,b,c,d=count
                e,f,g,h=BITS[code]
                key=(a+e,b+f,c+g,d+h)
                cand=seq+(code,)
                if key not in nxt or cand<nxt[key]:
                    nxt[key]=cand
        prev=nxt
    return tuple(prev.items())

@lru_cache(None)
def choose(limits,load,available,floor,mode='main'):
    needs=tuple(dot(bits,load) for bits in BITS)
    opts=tuple(tuple(i for i,p in enumerate(needs) if p<=w) for w in limits)
    def ranked():
        for count,seq in states(opts):
            if any(i<j for i,j in zip(count,floor)):continue
            used=dot(count,load)
            if used>available:continue
            hours=sum(count)
            points=dot(count,SCORE)
            rank=(-hours,-points) if mode=='main' else (-hours if mode=='hours' else -points,)
            yield (*rank,used,seq),hours,points,used,seq
    return min(ranked(),default=None)

def run():
    for path,budget,sheet,floor,effect in product(OFFICE,(12,16,20),RATING,FLOOR,(50,100)):
        key=dict(path=path,budget=budget,sheet=sheet,floor=floor,effect=effect)
        for temp in TEMPS:
            rows=[]
            for option in OPTIONS:
                limits,load,total=facts(path,budget,sheet,temp,effect,option)
                ans=choose(limits,load,total,FLOOR[floor])
                nominal=choose(facts(path,budget,sheet,'25',effect,option)[0],load,total,FLOOR[floor])
                breach='' if not nominal else sum(dot(BITS[x],load)>c for x,c in zip(nominal[-1],limits))
                hours,points,used,seq=ans[1:] if ans else ('','','',())
                rows.append(dict(**key,temp=temp,option=option,available_wh=total,
                    caps_w=' '.join(map(str,limits)),archive_w=load[2],feasible=int(bool(ans)),
                    hours=hours,points=points,used_wh=used,plan=' '.join(map(str,seq)),nominal_breaches=breach))
            best=max((r['hours'] for r in rows if r['feasible']),default=None)
            for row in rows:
                yield dict(**row,top_hours=int(row['hours']==best))
def save(path):
    rows=list(run())
    with path.open('w',newline='') as file:
        w=csv.DictWriter(file,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
if __name__=='__main__':
    save(D/'choices.csv')
