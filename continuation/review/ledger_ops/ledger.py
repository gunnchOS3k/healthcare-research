"""Read-only numeric provenance from the original private snapshot. No model imports."""
import csv
import hashlib
import json
import math
import random
import re
import statistics as stats
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

HOME=Path(__file__).resolve().parent
REVIEW=HOME.parent
BASE=HOME.parents[2]
IDS={'A01':'EX-01','A02':'HA-01','G03':'HW-02','G05':'OR-01'}
TOKEN=re.compile(r'[-−+]?\$?\d[\d,]*(?:\.\d+)?%?')


def need(condition,reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def guard():
    for entry in (HOME/'inputs.sha256').read_text().splitlines():
        digest,path=entry.split('  ',1)
        need(sha(HOME/path)==digest,path)


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    need(len(rows)+1==len(path.read_bytes().splitlines()),'embedded line break '+str(path))
    return rows


def short(lines):
    chunks=[]
    for i in sorted(set(lines)):
        if chunks and chunks[-1][1]+1==i:
            chunks[-1][1]=i
        else:
            chunks.append([i,i])
    return '|'.join(str(a) if a==b else f'{a}-{b}' for a,b in chunks)


class Evidence(NamedTuple):
    computed: object
    source:str
    source_lines:str
    field:str
    denominator:str
    calculation:str
    kind:str


def metric(value,rows,field,den,calc,kind='recomputed'):
    locations=defaultdict(list)
    for r in rows:
        locations[r['_file']].append(r['_line'])
    return Evidence(value,' + '.join(locations),' + '.join(short(seq) for seq in locations.values()),
                    field,str(den),calc,kind)


def parameter(file,lines,field,value,calc='fixed design value',den='setting'):
    return Evidence(value,file,str(lines),field,den,calc,'parameter')


def direct(row,key,den='setting',kind='selector'):
    return metric(float(row[key]),[row],key,den,'read specified field',kind)


def resultfile(doc,name):
    return f'projects/{IDS[doc]}/results/{name}.csv'


@lru_cache(None)
def data(doc,name):
    filename=resultfile(doc,name) if not name.endswith('.csv') else f'projects/{IDS[doc]}/{name}'
    return [dict(r,_file=filename,_line=i) for i,r in enumerate(read(BASE/filename),2)]


def subset(doc,name,**filters):
    result=[r for r in data(doc,name) if all(r[k]==str(v) for k,v in filters.items())]
    need(result, (doc,name,filters))
    return result


def one(doc,name,**filters):
    r=subset(doc,name,**filters)
    need(len(r)==1,(doc,name,filters))
    return r[0]


def values(rows,k):
    return [float(r[k]) for r in rows]


def average(rows,k,den=None):
    return metric(stats.mean(values(rows,k)),rows,k,den or f'{len(rows)} days','arithmetic mean')


def diff(a,b,field=None):
    need(a.source==b.source and a.denominator==b.denominator,'incompatible subtraction')
    return Evidence(a.computed-b.computed,a.source,a.source_lines+' minus '+b.source_lines,
                    field or a.field+' minus '+b.field,a.denominator,
                    'subtract unrounded quantities in listed order ('+a.calculation+')','recomputed')


def count(rows,field,unit):
    return metric(len(rows),rows,field,unit,'row count')


def a01(out):
    doc='A01'
    def days(d='usual',s=15,m='linked',p='bay'):
        return subset(doc,'daily',demand=d,reset_min=s,model=m,plan=p)
    def paired(d,s,ceiling):
        winners=[]
        groups=[]
        for mode in ('split','linked'):
            rows=subset(doc,'daily',demand=d,reset_min=s,model=mode)
            groups.extend(rows)
            eligible={r['plan'] for r in rows if int(r['payroll_usd'])<=ceiling}
            choices=[]
            for plan in eligible:
                a=days(d,s,mode,plan)
                choices.append((stats.mean(values(a,'wait_min')),int(a[0]['payroll_usd']),plan))
            winners.append(min(choices)[2])
        left,right=[{r['day']:float(r['wait_min']) for r in days(d,s,'linked',p)} for p in winners]
        need(left.keys()==right.keys() and len(left)==40,'pairing')
        z=[v-right[k] for k,v in left.items()]
        msg=f'cap {ceiling}, minimize mean then payroll, linked replay {winners[0]} minus {winners[1]}'
        return tuple(metric(v,groups,'wait_min payroll_usd day','40 matched days',msg+', '+op)
                     for v,op in ((stats.mean(z),'mean'),(stats.stdev(z)/math.sqrt(len(z)),'sample SD / sqrt(days)'),
                                  (sum(x>0 for x in z),'positive differences'),(len(z),'number of pairs')))
    assumed='projects/EX-01/assumptions.json'
    spec=json.loads((BASE/assumed).read_text())
    def cost(k,i):
        return parameter(assumed,i,k,spec[k])
    def sl(s):
        return direct(days(s=s)[0],'reset_min')
    n=count(days(),'day','usual 15 linked bay')
    out[4]=[n,cost('payroll_cap_usd',7)]
    for i,p in enumerate(('base','intake','bay','reset'),13):
        left,right=days(m='split',p=p),days(p=p)
        out[i]=[average(left,'payroll_usd'),average(left,'wait_min'),average(right,'wait_min'),average(right,'overrun_min')]
    for i,(d,s) in enumerate(( (d,s) for d in ('usual','surge') for s in (10,15,20)),19):
        out[i]=[sl(s),*paired(d,s,3600)]
    out[5]=[sl(10),sl(15),out[20][1],out[23][1],sl(20),count(data(doc,'daily'),'day','all scenario-days')]
    groups=[subset(doc,'arrivals.csv',demand=d) for d in ('usual','surge')]
    pars=[parameter('projects/EX-01/generate.py',12 if i<3 else 18,'arrival rate' if i<3 else 'uniform support',x)
          for i,x in enumerate((4,6,4,12,24,30,90))]
    out[7]=[n,'identifier',*pars,*[count(g,'visit',g[0]['demand']+' visits') for g in groups]]
    out[8]=[sl(s) for s in (10,15,20)]
    out[9]=[parameter(assumed,i,k+'.shift_usd',spec['roles'][k]['shift_usd'])
            for i,k in enumerate(('intake','bay','reset'),3)]+[out[4][1],cost('kit_usd',8),cost('planned_end_min',9)]
    out[10]=[n]
    out[11]=[out[9][-1],'citation']
    out[12]=['table label',sl(15)]
    def event(m,v):
        return one(doc,'ledger',demand='usual',model=m,plan='bay',day=1,reset_min=15,visit=v)
    u,v,w=event('split',1),event('linked',2),event('linked',1)
    left=days(m='split')
    conflict=metric(sum(int(r['peak_resets'])>1 for r in left),left,'peak_resets','40 usual split bay days','count days above one worker')
    def at(row,key):
        return direct(row,key,'one day-one visit','source cell')
    out[17]=[sl(15),conflict,direct(u,'visit'),at(u,'departure'),direct(v,'visit'),at(v,'ready'),
            at(u,'ready'),at(w,'ready'),metric(int(left[0]['payroll_usd'])+8*int(left[0]['visits']),left[:1],
            'payroll_usd visits','one day','payroll + 8 per visit'),at(left[0],'visits')._replace(denominator='one day')]
    out[25]=[sl(10),average(days(s=10),'wait_min'),average(days(s=10,p='reset'),'wait_min'),
             parameter(assumed,7,'alternative ceiling',3500,'hypothetical lower cap, absent from baseline file')._replace(kind='scenario assumption',source='',source_lines=''),
             sl(10),paired('usual',10,3500)[0]]
    out[26]=[out[20][1],out[15][1],out[16][2],out[15][2],out[16][2],sl(10),sl(15)]


@lru_cache(None)
def flow(demand,pct,seed,n):
    """Independent ordered resource lists for verifying the archived HA frontier."""
    days=[]
    total_visits=0
    long=Counter()
    for day in range(n):
        visits=[]
        for add in range(1+(demand=='surge')):
            gen=random.Random(seed+2*day+add)
            for start,end,rate in ((0,120,4),(120,360,6),(360,480,4)):
                t=start
                while True:
                    t+=-math.log1p(-gen.random())*60/(rate*(.25 if add else 1))
                    if t>=end:
                        break
                    visits.append((t,gen.uniform(12,24),gen.uniform(30,90)*(pct/100)))
        total_visits+=len(visits)
        means=[]
        for name,n_desks,n_bays in [('bay',2,7),('intake',3,6)]:
            desks=[0.]*n_desks
            waiting=[]
            for idx,(time,intake,stay) in sorted(enumerate(visits),key=lambda pair:pair[1][0]):
                start=max(time,min(desks))
                desks[desks.index(min(desks))]=start+intake
                waiting.append((start+intake,idx,stay,start-time))
            ready=[0.]*n_bays
            total=0.
            for t,idx,stay,w in sorted(waiting):
                start=max(t,min(ready))
                ready[ready.index(min(ready))]=start+stay+10
                queue=w+(start-t)
                long[name]+=queue>60
                total+=queue
            means.append(total/len(visits) if visits else 0)
        days.append(means)
    delta=[bay-desk for bay,desk in days]
    y=stats.mean(delta)
    half=1.96*stats.stdev(delta)/math.sqrt(n)
    return dict(difference_min=y,days=n,visits=total_visits,better_days=sum(x<0 for x in delta),
                lower_min=y-half,upper_min=y+half,bay_min=stats.mean(v[0] for v in days),
                intake_min=stats.mean(v[1] for v in days),bay_long=long['bay'],intake_long=long['intake'],
                bay_long_pct=100*long['bay']/total_visits,intake_long_pct=100*long['intake']/total_visits)


def a02(out):
    doc='A02'
    def prm(line,k,x,calc='fixed design value'):
        return parameter('projects/HA-01/run.py',line,k,x,calc)
    def get(demand,pct,k,second=False,reverse=False):
        seed,n=(90000,1000) if second else (271828,500)
        archived=one(doc,'recheck' if second else 'frontier',demand=demand,stay_pct=pct)
        replay=flow(demand,pct,seed,n)
        need(all(abs(float(archived[j])-v)<.00000051 for j,v in replay.items()),('stream mismatch',demand,pct,seed))
        methods={'bay_min':'mean of daily bay policy means','intake_min':'mean of daily intake policy means',
                 'difference_min':'mean daily bay minus intake','days':'number of paired days','visits':'sum day counts once',
                 'better_days':'count daily bay minus intake below zero','lower_min':'paired mean minus 1.96 sample SE',
                 'upper_min':'paired mean plus 1.96 sample SE'}
        op=methods.get(k,'count waits strictly above 60 min'+(' × 100 / visits' if k.endswith('pct') else ''))
        den=f"{replay['visits']} visits" if 'long' in k else f'{n} days'
        return metric((-1 if reverse else 1)*replay[k],[archived],k,den,
                      f"independent stream {seed}, {demand}, {pct}% "+op+(', negate for reduction' if reverse else ''))
    u='usual'
    out[32]=[get(u,100,'days'),get(u,100,'difference_min',reverse=True),get(u,50,'difference_min')]
    out[36]=[prm('17|41','arrival blocks',x) for x in (4,0,120,6,120,360,4,360,480)]
    for factor in (1,1.25):
        out[36].append(prm('17|108-114','expected count',(4*2+6*4+4*2)*factor,'integrate rates times '+str(factor)))
    out[36].append(prm(15,'CLOSE',600))
    out[37]=[prm(48,'service time endpoints',v) for v in (12,24,30,90)]+[direct(one(doc,'case_mix',demand=u,stay_scale='0.500000'),'stay_scale')]
    out[38]=[direct(one(doc,'summary',policy='current',demand=u),'seed')]
    out[39]=[out[32][0],prm(104,'nominal normal coverage',95,'approximate central coverage of 1.96 SE'),prm(104,'normal multiplier',1.96),out[32][0]]
    def scale(p):
        return direct(one(doc,'frontier',demand=u,stay_pct=p),'stay_pct')
    out[40]=[scale(50),scale(100),prm(74,'long wait cutoff',60),get(u,80,'days',True),prm(181,'second seed',90000)]
    out[41]=[out[39][1]]
    for i,(d,p) in enumerate([(u,100),('surge',100),(u,50),('surge',50)],42):
        out[i]=[prm('48|114','observation bounds',v*p/100,'endpoint times scale') for v in (30,90)]
        out[i].extend(get(d,p,k) for k in ('intake_min','bay_min','difference_min','lower_min','upper_min','better_days','days'))
    def mean(policy,k,demand=u):
        return average(subset(doc,'daily',demand=demand,policy=policy),k)
    out[46]=[mean('current','total_min'),diff(mean('current','intake_min'),mean('intake','intake_min')),
        diff(mean('intake','bay_min'),mean('current','bay_min')),mean('current','remaining'),
        mean('bay','remaining'),mean('bay','remaining','surge')]
    out[47]=[get(u,100,'visits'),get('surge',100,'visits'),get(u,100,'bay_long'),get(u,100,'intake_long'),
        scale(75),get(u,75,'bay_long'),get(u,75,'intake_long')]
    out[48]=[out[40][2]]*2
    for i,p in enumerate((75,80,85),49):
        out[i]=[scale(p),get(u,p,'difference_min'),get(u,p,'difference_min',True),get(u,p,'bay_long_pct'),get(u,p,'intake_long_pct')]
    out[52]=[scale(80)]+[get(u,80,k,second) for second in (False,True) for k in ('lower_min','upper_min')]
    out[52].extend([get(u,80,'better_days'),get(u,80,'days'),get(u,80,'bay_long_pct',True),
        get(u,80,'intake_long_pct',True),get('surge',80,'difference_min'),get('surge',80,'difference_min',True)])
    out[53]=[prm('14|48','nominal bay cycle',(30+90)/2+10,'uniform midpoint plus turnover'),
             prm('14|19|48','nominal throughput',6*60/70,'6 bays × 60 min / 70 min')]
    out[54]=[scale(80)]


def g03(out):
    doc='G03'
    def cfg(line,k,v,gen=False):
        return parameter('projects/HW-02/'+('generate.py' if gen else 'run.py'),line,k,v)
    def measure(k,r='middle',dept='West',scenario='base',role=None):
        rows=subset(doc,'daily',department=dept,scenario=scenario,roster=r)
        if role:
            rows=[x for x in rows if x['role']==role]
        n=sum(values(rows,'arrivals'))
        dates={x['day'] for x in rows}
        need(len(dates)==14 and len(rows)==14*(1 if role else 2),'roster rows')
        if k in ('wait','done'):
            field,scale=('wait_hours',60) if k=='wait' else ('completed',100)
            return metric(scale*sum(values(rows,field))/n,rows,field+' arrivals',f'{n:g} tasks',
                          f'{scale} × sum({field}) / sum(arrivals)')
        if k in ('min','max'):
            means=[]
            for day in dates:
                a=[x for x in rows if x['day']==day]
                means.append(60*sum(values(a,'wait_hours'))/sum(values(a,'arrivals')))
            return metric((min if k=='min' else max)(means),rows,'wait_hours arrivals','14 daily rates',
                          k+' of daily (60 × role-summed hours / role-summed arrivals)')
        fields=['overtime_usd','scheduled_usd'] if k=='total' else [k]
        return metric(sum(sum(values(rows,key)) for key in fields)/14,rows,' + '.join(fields),
                      '14 days','sum across days and included roles / 14')
    arrivals=data(doc,'arrivals.csv')
    days=metric(len({r['day'] for r in arrivals}),arrivals,'day','each department','distinct dates')
    hours=metric(len({r['hour'] for r in arrivals}),arrivals,'hour','one day','distinct hours')
    out[338]=[measure('scheduled_usd'),days]
    out[341]=[count(arrivals,'hour','all department-day-hours'),hours,*[cfg(21,'jitter',j,True) for j in (-1,0,1)],
              cfg(15,'seed',27182,True),cfg(7,'West RN peak hours',6,True),cfg(7,'West RN peak hours',7,True),
              cfg(10,'East PCT peak hour',9,True),days]
    out[342]=[hours,cfg(10,'RN',40),cfg(10,'PCT',20),parameter('projects/HW-02/run.py','10-12','core budget',
              12*(40+20),'hours × combined hourly charge'),parameter('projects/HW-02/run.py','10-12','flexible budget',
              1040-12*(40+20),'budget minus core')]
    for i,roster in enumerate(('early','middle','late','split','RN focus','PCT focus')):
        row=one(doc,'rosters.csv',roster=roster)
        starts=[]
        staffed=[]
        for role in ('RN','PCT'):
            field=role.lower()+'_blocks'
            for j,x in enumerate(row[field].split(),1):
                starts.append(metric(int(x),[row],field,roster+' '+role,f'start {j}','selector'))
            log=subset(doc,'coverage',department='West',scenario='base',roster=roster,role=role)
            staffed.append(metric(sum(values(log,'staff')),log,'staff',roster+' '+role+' per day','sum hourly staffing'))
        out[343+i]=starts+staffed
        out[352+i]=[measure(k,roster,dept) for dept in ('West','East') for k in ('wait','overtime_usd')]
    out[349]=[parameter('projects/HW-02/run.py','10|88',k,1.5*price,'1.5 × scheduled rate') for k,price in (('RN',40),('PCT',20))]
    out[350]=[cfg(98,'minutes per hour',60),days]
    out[351]=[measure('arrivals',dept=d) for d in ('West','East')]
    out[358]=[measure(k,r) for pair in [('gap_hours','done'),('min','max')] for r in ('middle','split') for k in pair]
    out[358]+=[diff(out[353][1],out[355][1]),diff(out[355][0],out[353][0])]
    out[359]=[measure('gap_hours',r,dept,role=role) for r,dept,role in [
        ('RN focus','West','RN'),('middle','West','RN'),('middle','West','PCT'),('RN focus','West','PCT'),
        ('late','East','RN'),('late','East','PCT')]]+[measure(k,'late','East') for k in ('min','max')]
    out[360]=[measure(k,r,d,'late wave') for d,r,ks in (
        ('West','middle',('wait','overtime_usd')),('West','late',('overtime_usd','wait')),
        ('East','late',('wait','done','total'))) for k in ks]
    out[339]=[out[353][0],out[355][0],out[358][8],out[354][2],measure('overtime_usd','late','East','late wave')]


def g05(out):
    doc='G05'
    def g(line,k,v,gen=False):
        return parameter('projects/OR-01/'+('generate.py' if gen else 'run.py'),line,k,v)
    buffers=(0,5,10,15,20,25)
    @lru_cache(None)
    def group(b,s,mode='linked'):
        rows=subset(doc,'daily',pairing=mode,beds=b,buffer=s)
        need([int(x['day']) for x in rows]==list(range(1,201)), 'unpaired days')
        return rows
    def total(b,s,field):
        rows=group(b,s)
        return metric(sum(values(rows,field)),rows,field,'200 days / 1023 bookings','sum over lists')
    def score(b,s,w=60,mode='linked'):
        rows=group(b,s,mode)
        n=sum(values(rows,'scheduled'))
        return metric((sum(values(rows,'overtime'))+w*sum(values(rows,'cancelled')))/n,rows,
                      'overtime cancelled scheduled',f'{n:g} bookings',f'(sum OT + {w} × sum cancellations) / sum scheduled')
    def win(b,w=60,mode='linked'):
        policies=[(score(b,s,w,mode).computed,s) for s in buffers]
        rows=[r for s in buffers for r in group(b,s,mode)]
        return metric(min(policies)[1],rows,'buffer overtime cancelled scheduled',
                      '1023 bookings per policy',f'min (sum OT + {w} × sum cancellations) / sum scheduled then shortest buffer')
    def uncertainty(b,s):
        test,base=group(b,s),group(b,0)
        n=values(test,'scheduled')
        need(n==values(base,'scheduled'),'schedule mismatch')
        loss=lambda r:int(r['overtime'])+60*int(r['cancelled'])
        changes=[loss(a)-loss(z) for a,z in zip(test,base)]
        delta=sum(changes)/sum(n)
        se=stats.stdev(x-delta*y for x,y in zip(changes,n))/(math.sqrt(len(n))*stats.mean(n))
        return [metric(delta+q*se,test+base,'overtime cancelled scheduled','1023 bookings, 200 paired lists',
                      f'buffer {s} minus 0, penalty 60, sum D / sum N plus {q} × residual SE')
                for q in (0,-1.96,1.96)]
    cases=data(doc,'cases.csv')
    counts=Counter(x['day'] for x in cases)
    by_size=[metric(sum(n==size for n in counts.values()),cases,'day position','200 lists',
                   f'count days with {size} bookings') for size in (4,5,6)]
    n=metric(len(counts),cases,'day','all lists','distinct days')
    w=g(11,'weight',60)
    out[395]=[n,count(cases,'position','all bookings'),w]
    out[398]=[g(7,'seed',271828,True),n,*[g(15,'procedure support',x,True) for x in (45,105)],
              *[g(16,'recovery increment',x,True) for x in (10,80)],*by_size]
    out[399]=[g(40,'planned spacing',80),*[direct(group(1,s)[0],'buffer') for s in buffers],
              parameter('projects/OR-01/run.py','40|51','procedure allowance',80-10,'spacing less turnover'),
              g(51,'turnover',10),g(42,'cutoff',410),g(42,'lateness',45)]
    out[400]=[out[399][8]]
    out[401]=[g(60,'planned end',480)]
    out[402]=[w,g(11,'weight',15),g(11,'weight',120)]
    out[403]=[n,g(73,'normal multiplier',1.96)]
    out[404]=[n,w]
    for i,(b,s) in enumerate([(1,0),(1,10),(1,15),(1,20),(2,0),(2,10),(2,15),(2,25),(3,10)],405):
        r=group(b,s)[0]
        out[i]=[direct(r,'beds'),direct(r,'buffer'),total(b,s,'cancelled'),total(b,s,'overtime'),score(b,s)]
    out[396]=[win(1),*out[407][2:4],win(2),*out[410][2:4],*out[412][1:3],win(1,60,'rotated')]
    left=uncertainty(1,15)
    right=uncertainty(2,10)
    change=diff(out[411][3],out[410][3])
    crossing=metric(change.computed/(out[410][2].computed-out[411][2].computed),group(2,10)+group(2,15),
                    'overtime cancelled','additional cancellations','OT(15) minus OT(10) divided by cancellations(10) minus cancellations(15)')
    out[414]=[out[407][1],left[0],g(73,'nominal coverage',95),*left[1:],out[410][1],*right,
              out[410][1],change,out[411][1],crossing]
    out[415]=[out[410][1],total(2,0,'late'),total(2,10,'late'),total(2,0,'cutoff'),total(2,10,'cutoff'),
        out[412][1],direct(one(doc,'trace',pairing='linked',beds=2,buffer=25,position=5),'planned','day 1 booking 5','source cell'),
        *by_size[1:],metric(sum(max(v-4,0) for v in counts.values()),cases,'day position',
                           '1023 bookings','sum positions after fourth by day')]
    out[416]=[out[410][1],diff(total(2,10,'blocked'),total(3,10,'blocked'))]
    out[417]=[win(1,15),out[402][1],win(1,120),out[402][2],win(2,15),win(2,120),w,
              win(1),win(1,60,'rotated'),score(1,15),score(1,20,60,'rotated'),win(2,60,'rotated')]
    for weight in (15,60,120):
        need(win(2,weight).computed==win(3,weight).computed,'combined bed claim')
    need(win(2,60,'rotated').computed==win(3,60,'rotated').computed,'rotated claim')


def numeric(token):
    return Decimal(token.strip('$%').replace('−','-').replace(',','').replace('$',''))


def adjudicate(token,value):
    shown=numeric(token)
    actual=Decimal(str(value))
    places=max(0,-shown.as_tuple().exponent)
    tolerance=Decimal(5).scaleb(-places-1)+Decimal('0.000002') if places else Decimal(0)
    delta=shown-actual
    return ('integer exact' if not places else f'{places} decimals',str(tolerance),str(delta),
            'match' if abs(delta)<=tolerance else 'unresolved')


def inventory():
    claims={}
    for worker in (a01,a02,g03,g05):
        worker(claims)
    for kind,ids in [('identifier',[2,3,27,30,31,55,337,394,418]),('table label',[18]),
                     ('citation',[6,28,29,33,34,35,56,57,58,340,361,362,397,419,420])]:
        for i in ids:
            claims[i]=kind
    routes={(r['draft'],int(r['line'])):r for r in read(REVIEW/'tables/queue.csv') if r['draft'] in IDS}
    rows=[]
    for i,r in enumerate(read(REVIEW/'number_inventory.csv'),2):
        doc=r['draft']
        if doc not in IDS:
            continue
        src=r['original_path']
        need(src==f'projects/{IDS[doc]}/{doc}.md' and doc==r['paper'],'wrong original')
        line=int(r['line'])
        body=(BASE/src).read_text().splitlines()[line-1]
        tokens=list(TOKEN.finditer(body))
        need([m.group() for m in tokens]==r['tokens_requiring_review'].split(),'token drift')
        annotations=claims.pop(i)
        if isinstance(annotations,str):
            annotations=[annotations]*len(tokens)
        need(len(annotations)==len(tokens),('count',i,len(annotations),len(tokens)))
        previous=routes.pop((doc,line))
        for j,(m,a) in enumerate(zip(tokens,annotations),1):
            if isinstance(a,str):
                a=Evidence('',src,str(line),'non-outcome','not applicable',
                    'external reference, verification pending' if a=='citation' else 'label or path token, outside outcome arithmetic',a)
                check=('','','','not evaluated')
            elif a.kind=='scenario assumption':
                a=a._replace(computed='',source=src,source_lines=str(line))
                check=('','','','stipulation only')
            else:
                check=adjudicate(m.group(),a.computed)
            rows.append(dict(project=IDS[doc],paper=doc,inventory_line=i,original=src,md_line=line,
                             token_number=j,character=m.start()+1,table_column=body[:m.start()].count('|') if body.startswith('|') else '',
                             token=m.group(),**a._asdict(),rounding=check[0],tolerance=check[1],
                             printed_minus_computed=check[2],result=check[3],
                             prior_line_checks=int(previous['automated_comparisons'])))
    need(not claims and not routes,'unmapped lines')
    return rows


def compare_prior(rows):
    used=set()
    matched=[]
    for i,old in enumerate(read(REVIEW/'tables/numeric.csv'),2):
        doc=old['document']
        if doc not in IDS:
            continue
        eligible=[r for r in rows if r['paper']==doc and str(r['md_line'])==old['md_line'] and
                  str(r['table_column'])==old['md_column'] and numeric(r['token'])==numeric(old['printed']) and
                  (r['inventory_line'],r['token_number']) not in used]
        need(eligible,('unmatched',i))
        r=eligible[0]
        used.add((r['inventory_line'],r['token_number']))
        source=BASE/old['source']
        need(sha(source)==old['source_sha256'] and sha(BASE/r['original'])==old['md_sha256'],'old hash mismatch')
        record=read(source)[int(old['csv_lines'])-2]
        value=Decimal(record[old['field_or_operation']])
        error=Decimal(str(r['computed']))-value
        need(abs(value-Decimal(old['reference']))<=Decimal('0.00000051'),('old field mismatch',i))
        verdict='match' if abs(error)<=Decimal('0.000002') and r['result']=='match' else 'unresolved'
        matched.append(dict(prior_file_line=i,project=r['project'],paper=doc,inventory_line=r['inventory_line'],
            md_line=r['md_line'],token_number=r['token_number'],token=r['token'],prior_source=old['source'],
            prior_source_line=old['csv_lines'],prior_field=old['field_or_operation'],prior_value=value,
            new_value=r['computed'],new_minus_prior=error,result=verdict))
    need(len(used)==len(matched)==131,'old comparison count')
    counts=Counter(r['inventory_line'] for r in matched)
    need(all(counts[r['inventory_line']]==r['prior_line_checks'] for r in rows),'historical queue mismatch')
    return matched


def write(path,rows):
    with path.open('x',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def run(out):
    guard()
    rows=inventory()
    old=compare_prior(rows)
    out.mkdir(exist_ok=False)
    write(out/'tokens.csv',rows)
    write(out/'prior.csv',old)
    report=[]
    for doc,project in IDS.items():
        part=[r for r in rows if r['paper']==doc]
        prior=[r for r in old if r['paper']==doc]
        report.append(dict(paper=doc,project=project,inventory_lines=len({r['inventory_line'] for r in part}),
            tokens=len(part),matched=sum(r['result']=='match' for r in part),
            recomputed=sum(r['kind']=='recomputed' for r in part),
            other_numbers=sum(r['result']=='not evaluated' for r in part),
            assumed=sum(r['result']=='stipulation only' for r in part),
            unresolved=sum(r['result']=='unresolved' for r in part),prior_checked=len(prior),
            prior_matched=sum(r['result']=='match' for r in prior)))
    write(out/'coverage.csv',report)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('directory')
    name=p.parse_args().directory
    if not name.isidentifier():
        p.error('Use a fresh local directory name')
    run(HOME/name)
