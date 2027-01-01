"""Independent ACS benchmark calculations, page audit and separate synthetic handoff."""
import argparse
import csv
from itertools import product
from math import sqrt
from pathlib import Path

BASE = Path(__file__).resolve().parent


def require(test, message):
    if not test:
        raise ValueError(message)


def read(name, *keys):
    out = {}
    with (BASE/(name+'.csv')).open(encoding='utf8') as src:
        for row in csv.DictReader(src):
            key = tuple(row[k] for k in keys) if len(keys)>1 else row[keys[0]]
            require(key not in out and key, 'Check keys in '+name)
            out[key]=row
    return out


def save(folder, name, fields, rows):
    with (folder/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def blocks():
    t=read('tracts','GEO_ID')
    v=read('vehicles','GEO_ID')
    require(t.keys()==v.keys() and len(t)==206,'Tract frame mismatch')
    out={}
    for k,r in t.items():
        x=v[k]
        n=int(r['B28001_E001'])
        m=int(r['B28001_M001'])
        for p,s in [('B28002',r),('B08201',x)]:
            require((n,m)==(int(s[p+'_E001']),int(s[p+'_M001'])),'Different household bases')
        a=int(r['B28001_E011'])
        b=n-int(r['B28002_E004'])
        c=int(x['B08201_E002'])
        require(b==sum(int(r['B28002_E'+u]) for u in ('003','012','013')),'Complement check')
        margins=(int(r['B28001_M011']),int(r['B28002_M004']),int(x['B08201_M002']))
        require(all(0<=z<=n for z in (a,b,c)) and min(m,*margins)>=0,'Invalid estimate or margin')
        out[k]=(n,(a,b,c),m,margins)
    return out


def sdr(p,rr):
    require(len(rr)==80,'Expected eighty replicate ratios')
    return 1.645*sqrt(sum((q-p)**2 for q in rr)/20)


def region(t):
    reps=read('replicates','GEO_ID','table','line')
    require(len(reps)==4*len(t),'Incomplete variance data')
    n=sum(r[0] for r in t.values())
    point=[sum(r[1][i] for r in t.values())/n for i in (0,1)]
    rates=[[],[]]
    for i in range(1,81):
        col='Var_Rep'+str(i)
        total=a=b=0
        for k in t:
            z=int(reps[k,'B28001','1'][col])
            require(z==int(reps[k,'B28002','1'][col]),'Replicate misalignment')
            total+=z
            a+=int(reps[k,'B28001','11'][col])
            b+=z-int(reps[k,'B28002','4'][col])
        for s,y in enumerate((a,b)):
            rates[s].append(y/total if total else 0)
    return point,[sdr(q,rr) for q,rr in zip(point,rates)]


def rank(scores,size):
    require(0<size<=len(scores),'Invalid shortlist size')
    order=sorted(scores,key=lambda k:(-scores[k],k))
    edge=scores[order[size-1]]
    ties=sum(x==edge for x in scores.values())-1
    return order[:size],ties


def benchmarks(out,t):
    point,moe=region(t)
    save(out,'benchmarks','gap rate_pct moe90_pp',[(k,p*100,m*100) for k,p,m in zip(['device','broadband'],point,moe)])
    save(out,'coverage','tract n zero under500 device_boundary broadband_boundary vehicle_boundary',
         [[k,n,int(n==0),int(0<n<500),*(int(x in (0,n)) if n else '' for x in vals)] for k,(n,vals,_,_) in t.items()])
    rows=[]
    common=[]
    names={0:'central',1:'upper',-1:'lower'}
    for size in (10,5,20):
        for i,j,floor in [(*pair,1) for pair in product((0,-1,1),repeat=2)]+[(0,0,500)]:
            x,y=point[0]+i*moe[0],point[1]+j*moe[1]
            require(min(x,y)>0,'Undefined benchmark ratio')
            scores={k:min(a[0]/n/x,a[1]/n/y) for k,(n,a,_,_) in t.items() if n>=floor}
            pick,ties=rank(scores,size)
            if i==j==0 and floor==1:
                ref=set(pick)
            if size==10 and floor==1:
                common.append(set(pick))
            label=f'{size} sites, device {names[i]}, broadband {names[j]}, floor {floor}'
            rows.append([label,x*100,y*100,len(scores),sum(s>1 for s in scores.values()),
                         len(ref.intersection(pick)),ties,' '.join(pick)])
    save(out,'PH-02','setting device_pct broadband_pct eligible above_both retained cutoff_ties detail',rows)
    save(out,'core','tract',[[k] for k in sorted(set.intersection(*common))])


def stress(r,step):
    # Move the *subscriber* count opposite the gap. Its complement shares n.
    n,(a,b,c),m,(ma,ms,mc)=r
    low=n-step*m
    d=max(0,a+step*ma)
    car=max(0,c+step*mc)
    if low<=0:
        return [1.,1.,1.],[min(n+m,d),max(0,n+m-max(0,n-b-ms)),min(n+m,car)]
    sub=max(0,n-b-step*ms)
    big=n+step*m
    rate=[min(1,d/low),max(0,1-sub/big) if big>0 else 0., min(1,car/low)]
    return rate,[min(n+m,d),max(0,big-sub),min(n+m,car)]


def priorities(out,t):
    settings=[]
    table=[]
    for step,name in [(0,'Point'),(-1,'Lower'),(1,'Upper')]:
        levels={k:stress(r,step) for k,r in t.items() if r[0]}
        w=[sum(v[1][i] for v in levels.values()) for i in range(3)]
        require(sum(w)>0,'No affected totals')
        for method in ('Equal rates','Affected counts','Weighted rates'):
            scores={}
            for k,(rates,nums) in levels.items():
                scores[k]={'Equal rates':sum(rates)*100/3,'Affected counts':sum(nums)/3,
                           'Weighted rates':100*sum(a*b for a,b in zip(rates,w))/sum(w)}[method]
            ordered=rank(scores,len(scores))[0]
            pick,ties=rank(scores,10)
            if step==0 and method=='Equal rates':
                ref=set(pick)
            for j,k in enumerate(ordered,1):
                table.append([name,method,k,j,scores[k],*levels[k][0],*levels[k][1]])
            settings.append([f'{name} · {method}',len(ref.intersection(pick)),ties,sum(t[k][0] for k in pick),
                             *[100*u/sum(w) if method=='Weighted rates' else 100/3 for u in w],' '.join(pick)])
    save(out,'CP-01','setting retained cutoff_ties area_households device_weight_pct broadband_weight_pct vehicle_weight_pct detail',settings)
    save(out,'ranks','view rule tract rank score device_rate broadband_rate vehicle_rate device_count broadband_count vehicle_count',table)


def audit(out):
    urls=read('directory','page')
    codes=read('codes','page')
    require(urls.keys()==codes.keys(),'Missing page code')
    rows=[]
    for allow in (False,True):
        for omit in [None,*codes]:
            flags=[]
            for k,d in codes.items():
                if k!=omit:
                    cells=[d[c] for c in ('intake','language','group')]
                    require(set(cells)<={'1','0','?'},'Unrecognized audit code')
                    flags.append([int(x=='1' or (x=='?' and allow)) for x in cells])
            rows.append([('Generous' if allow else 'Strict')+(' without '+omit if omit else ' all pages'),
                         len(flags),*[len(flags)-sum(col) for col in zip(*flags)],sum(all(f) for f in flags),
                         'Unclear counts as '+('present' if allow else 'missing')])
    save(out,'PH-03','setting pages missing_hours missing_language missing_group complete detail',rows)


def route(q,units,max_age,limit):
    events=[]
    minutes=attempts=0
    for key in ('first','backup') if max_age else ('first',):
        unit=q[key]
        u=units[unit]
        if max_age and int(u['age_days'])>max_age:
            events.append(unit+' stale')
            continue
        if not all(u[a]==q[a] and q[a] for a in ('group','language')):
            events.append(unit+' incompatible or incomplete')
            continue
        attempts+=1
        minutes+=int(u['delay'])
        if u['reply']=='yes' and u['owner']:
            events.append(unit+' accepted by '+u['owner'])
            return (int(minutes<=limit),attempts,minutes,' / '.join(events))
        events.append(unit+(' owner missing' if u['reply']=='yes' else ' rejected'))
    return (0,attempts,'',' / '.join(events))


def referral(out):
    units=read('routing','unit')
    cases=read('referrals','case')
    for u in units.values():
        require(min(int(u['delay']),int(u['age_days']))>=0 and u['reply'] in ['yes','no'],'Invalid timing or reply')
    rows=[]
    events=[]
    for limit,age in product((480,120),(0,30,90)):
        label=('Primary only' if not age else f'Fallback, {age} days')+f', {limit} minutes'
        total=late=attempts=0
        missing=[]
        for k,q in cases.items():
            require(q['first']!=q['backup'] and {q['first'],q['backup']}<=units.keys(),'Route mismatch')
            ok,count,time,notes=route(q,units,age,limit)
            events.append([label,k,ok,count,time,notes])
            total+=ok
            late+=int(time!='' and time>limit)
            attempts+=count
            if not ok:
                missing.append(k)
        rows.append([label,total,late,len(cases)-total-late,attempts,'Review '+' '.join(missing)])
    save(out,'CP-04','setting on_time late no_owner attempts detail',rows)
    save(out,'trace','setting case on_time attempts owner_minute trail',events)


def run(out):
    out.mkdir(parents=True,exist_ok=True)
    t=blocks()
    benchmarks(out,t)
    priorities(out,t)
    audit(out)
    referral(out)
    from draw import charts
    charts(out)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=BASE/'results')
    run(parser.parse_args().output)
