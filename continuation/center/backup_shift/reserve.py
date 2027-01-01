"""One absence over 39 shifts. Only published-in-workspace rosters are eligible."""
from pathlib import Path
from itertools import product
from collections import defaultdict
import csv,sys
D=Path(__file__).resolve().parent
S=D.parent/'shared_shift'
sys.path.insert(0,str(S))
import shifts as engine
NAMES=('20-11','39-10')
RULES=('fixed','later','next_week')
LIMIT=(0,0.5,1,1.5,2,3,4,5,6,8)
def read(f):return list(csv.DictReader(f.read_text().splitlines()))
def save(path,items):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=items[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(items)
def inputs():
    weeks,old=engine.inputs()
    calendars=read(S/'frontier/calendars.csv')
    assigned={n:''.join(r['plan'] for r in calendars if r['name']==n) for n in NAMES}
    train=defaultdict(int)
    for r in read(S/'training/weeks.csv'):
        train[int(r['week']),r['plan']]+=int(r['wait'])
    return weeks,old,assigned,train

def academic(weeks,plan):
    if len(plan)!=39 or set(plan)-set('AW-'):raise ValueError('assignment')
    queue=()
    schedule=[]
    for week in weeks:
        w=week[0]
        block=plan[3*w-3:3*w]
        result=engine.transition(week,queue,block.count('A'))
        if result is None:return None
        done,queue,_,_=result
        schedule.extend([(a,j,w-a) for a,j in done])
    if queue or max(d for a,j,d in schedule)>2:return None
    return sum(d for a,j,d in schedule)

def key(slot):
    return slot//3+1

def ward(plan):
    return [plan[i:i+3].replace('-','A') for i in range(0,39,3)]

def loss(plan,orig,train):
    return sum(train[w,j]-train[w,i] for w,(i,j) in enumerate(zip(ward(orig),ward(plan)),1))

def options(weeks,base,slot,rule,train):
    absent=base[:slot]+'-'+base[slot+1:]
    choices=[-1]
    if base[slot]=='A' and rule!='fixed':
        choices.extend(j for j in range(slot+1,39) if base[j]=='W' and (rule=='later' or key(j)>key(slot)))
    for j in choices:
        plan=absent if j==-1 else absent[:j]+'A'+absent[j+1:]
        delay=academic(weeks,plan)
        if delay is not None:
            yield loss(plan,base,train),delay,j,plan

def choose():
    weeks,_,assigned,train=inputs()
    detail=[];summary=[]
    for name,rule in product(NAMES,RULES):
        base=assigned[name]
        intact=academic(weeks,base)
        opt={i:list(options(weeks,base,i,rule,train)) for i in range(39)}
        for ceiling,limit in product(range(10,14),LIMIT):
            keyset=dict(name=name,rule=rule,ceiling=ceiling,margin=limit)
            if intact>ceiling:
                summary.append(dict(**keyset,status='baseline',standby='',retimed='',unassisted='',retainer='',low_cost='',worst_cost='',free_retainer='',high_retainer=''))
                continue
            booked=swapped=0
            for i in range(39):
                best=min((x for x in opt[i] if x[1]<=ceiling),default=None)
                if best is None:reason='office'
                elif best[0]>limit*64*468:reason='ward'
                else:reason='covered'
                count=int(reason!='covered')
                booked+=count
                minutes,delay,swap,plan=(0,intact,-1,base) if count else best
                swapped+=int(swap>=0)
                detail.append(dict(**keyset,date=i+1,week=key(i),day=i%3+1,original=base[i],reason=reason,
                           standby=count,move=swap+1 if swap>=0 else '',delay=delay,
                           best_without_backup='' if best is None else round(best[0]/(64*468),6),
                           trained_min=round(minutes/(64*468),6),plan=plan))
            summary.append(dict(**keyset,status='ok',standby=booked,retimed=swapped,
                       unassisted=39-booked-swapped,retainer=booked*25,low_cost=7488+booked*25,
                       worst_cost=7488+booked*25+240*int(booked>0),
                       free_retainer=7488+240*int(booked>0),high_retainer=7488+50*booked+240*int(booked>0)))
    return summary,detail
def write(folder):
    summary,detail=choose()
    save(folder/'limits.csv',summary)
    save(folder/'decisions.csv',detail)
if __name__=='__main__':write(D)
