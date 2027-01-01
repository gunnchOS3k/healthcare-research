"""Area-under-the-queue verification from only the bundled inputs and private comparison tables."""
import csv
import io
from collections import defaultdict, deque
from heapq import heappush, heappop
from pathlib import Path
from statistics import NormalDist
from zipfile import ZipFile
import math

HERE = Path(__file__).resolve().parent
PACK = HERE/'A02-practice.zip'
ARMS = {'desk':(3,6),'bay':(2,7)}


def requests(name):
    groups = defaultdict(list)
    with ZipFile(PACK) as z, z.open(name) as raw, io.TextIOWrapper(raw,encoding='utf-8') as stream:
        rows = csv.reader(stream)
        if next(rows)!=['rate','day','ident','arrival','intake','uniform','mixture']:
            raise ValueError('Request fields changed')
        for rate,d,i,arrival,intake,uniform,mixture in rows:
            group = groups[rate,int(d)]
            if int(i)!=len(group):
                raise ValueError('Unexpected ID')
            group.append(tuple(map(float,(arrival,intake,uniform,mixture))))
    return groups


def measure(rows,desks,bays,k):
    # Occupancy is integrated over time. 'ready' includes both seated and blocked transfers.
    seats = len(rows) if k=='open' else int(k)
    desk,bay,ready = [],[],deque()
    arrived = admitted = served = over_hour = out = 0
    now = before = held = between = desk_time = bay_time = 0.
    size = len(rows)
    while arrived<size or desk or bay:
        t = min(rows[arrived][0] if arrived<size else math.inf,
                desk[0][0] if desk else math.inf,bay[0] if bay else math.inf)
        dt = t-now
        blocked = max(0,len(ready)-seats)
        before += dt*(arrived-admitted)
        held += dt*blocked
        between += dt*(len(ready)-blocked)
        desk_time += dt*(len(desk)+blocked)
        bay_time += dt*len(bay)
        now = t
        while arrived<size and rows[arrived][0]==t:
            arrived += 1
        while desk and desk[0][0]==t:
            _,ident = heappop(desk)
            ready.append(ident)
        while bay and bay[0]==t:
            heappop(bay)
        while ready and len(bay)<bays:
            ident = ready.popleft()
            arrival,service,stay = rows[ident]
            over_hour += t-arrival-service>60
            out += t+stay<=600
            heappush(bay,t+stay+10)
            served += 1
        free = desks-len(desk)-max(0,len(ready)-seats)
        if free<0:
            raise ValueError('Desk capacity exceeded')
        for _ in range(min(free,arrived-admitted)):
            heappush(desk,(t+rows[admitted][1],admitted))
            admitted += 1
    if served!=size or ready:
        raise ValueError('Undrained day')
    n = size or 1
    return {'visits':size,'mean':(before+held+between)/n,'tail':100*over_hour/n,
            'intake':before/n,'held':held/n,'between':between/n,'desk_min':desk_time,
            'bay_min':bay_time,'over':max(0,now-600),'out':out,'active':size-out}


def source_rows(path):
    with path.open(newline='') as f:
        yield from csv.DictReader(f)


def day_inputs(groups,r):
    index = 2 if r['shape']=='uniform' else 3
    scale = float(r['scale'])
    return [(v[0],v[1],scale*v[index]) for v in groups[r['rate'],int(r['day'])]]


def verify():
    error = {}
    def check(section,r,values):
        delta = max(abs(float(r[key])-v) for key,v in values.items())
        if not math.isfinite(delta) or delta>1e-9:
            raise ValueError((section,r,values))
        error[section] = max(error.get(section,0.),delta)

    groups = requests('requests_control.csv')
    history = set()
    for r in source_rows(HERE.parent/'validation/results/daily.csv'):
        if (r['rush'],r['occupied'])!=('0','0'):
            continue
        data = day_inputs(groups,r)
        a,b = [measure(data,*setting,'open') for setting in ARMS.values()]
        check('prior controls',r,{'visits':len(data),'diff_min':b['mean']-a['mean'],
                                  'diff_pp':b['tail']-a['tail'],'desk_over_min':a['over'],'bay_over_min':b['over']})
        history.add((r['rate'],r['shape'],r['scale'],r['day']))
    if len(history)!=3600:
        raise ValueError('Missing prior controls')
    groups = requests('requests_new.csv')
    arm_days = defaultdict(dict)
    for r in source_rows(HERE/'results/days.csv'):
        key = (r['rate'],r['shape'],r['scale'],r['places'])
        data = day_inputs(groups,r)
        actual = measure(data,*ARMS[r['arm']],r['places'])
        check('daily values',r,actual)
        arm_days[key][r['day'],r['arm']] = actual
    if len(arm_days)!=20 or any(len(v)!=1800 for v in arm_days.values()):
        raise ValueError('Unexpected arm-day count')
    z = NormalDist().inv_cdf(1-.05/144)
    def series(key,name):
        return [arm_days[key][str(d),'bay'][name]-arm_days[key][str(d),'desk'][name]
                for d in range(1,901)]
    for name,expected in [('levels',20),('changes',16)]:
        results = list(source_rows(HERE/'results'/(name+'.csv')))
        if len(results)!=expected:
            raise ValueError('Missing summary rows')
        for r in results:
            key = (r['rate'],r['shape'],r['scale'],r['places'])
            output = {}
            for field,suffix in (('mean','min'),('tail','pp')):
                a = series(key,field)
                if name=='changes':
                    a = [x-y for x,y in zip(a,series(key[:3]+('open',),field))]
                mean = sum(a)/900
                se = math.sqrt(sum((x-mean)**2 for x in a)/(899*900))
                for col,v in zip(('diff','se','lo','hi'),(mean,se,mean-z*se,mean+z*se)):
                    output[col+'_'+suffix] = v
            if name=='levels':
                lo,hi = output['lo_min'],output['hi_min']
                result = 'desk' if lo>3 else 'bay' if hi< -3 else 'within' if lo>=-3 and hi<=3 else 'unresolved'
                warning = int((result=='bay' and output['lo_pp']>2) or (result=='desk' and output['hi_pp']< -2))
                if r['decision']!=result:
                    raise ValueError((r['decision'],result))
                output['adverse_tail'] = warning
                for col in ('intake','held','between','over'):
                    output[col+'_min'] = sum(series(key,col))/900
                for arm in ARMS:
                    output[arm+'_wait'] = sum(arm_days[key][str(d),arm]['mean'] for d in range(1,901))/900
            check(name,r,output)
    return error


if __name__=='__main__':
    for name,err in verify().items():
        print(name,format(err,'.12g'))
