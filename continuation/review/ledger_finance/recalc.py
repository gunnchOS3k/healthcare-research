"""Numerical reconstruction of all 15 frozen tables. No project code imports."""
from collections import Counter
import csv
from decimal import Decimal as D, getcontext
from functools import lru_cache
from itertools import product, combinations
from pathlib import Path
from random import Random
import hashlib, json

getcontext().prec=42
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]
PROJECTS=BASE/'projects'
IDS={'HF-01':'A05','VC-01':'G04','SC-01':'G01','RA-02':'G13'}
def rows(p):
    with p.open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def frozen():
    lines=(HERE/'freeze.sha256').read_text().splitlines()
    if len(lines)!=30: raise ValueError('Incomplete manifest')
    for item in lines:
        sha,path=item.split('  ',1)
        if digest(HERE/path)!=sha:raise ValueError('Changed '+path)

def hf():
    p=json.loads((PROJECTS/'HF-01/inputs.json').read_text(),parse_float=D)
    costs={'manual':dict(annual_fee=0,capital=0,training=0),**p['options']}
    potential=D(p['annual_coordination_tasks']*p['minutes_released_per_task'])/60
    cap=p['annual_overtime_hours']
    hourly=p['overtime_cost_per_hour']
    factors=[(1+p['discount_rate'])**(-i) for i in range(6)]
    def flows(k,early,late,x):
        c=costs[k]
        for t,d in enumerate(factors):
            investment=c['capital'] if t==0 else 0
            expense=c['annual_fee']*(t>0)+c['training']*(t==1)
            hours=potential*(early if t==1 else late) if t and k!='manual' else D(0)
            used=min(hours*x,cap)
            amount=used*hourly-expense-investment
            yield (investment,expense,hours,used,used*hourly,amount,amount*d)
    def total(k,a,b,x):
        return sum(row[-1] for row in flows(k,a,b,x))
    def root(k,a,b):
        # Interpolate within each linear segment, including overtime saturation.
        if k=='manual':return ''
        edges=sorted({D(0),D(1),*(min(1,D(cap)/(potential*r)) for r in (a,b) if r)})
        for left,right in zip(edges,edges[1:]):
            low,high=[total(k,a,b,x) for x in (left,right)]
            if low<=0<=high:
                return 100*(left-low*(right-left)/(high-low))
        return 'unreachable'
    def options(m,n):
        return {k:(m-c['capital'],n-c['annual_fee']-c['training']) for k,c in costs.items()}
    for label,over in [('base',{}),*p['overrides'].items()]:
        conf={**p['base'],**over}
        a,b,x,m,n=conf.values()
        fit=options(m,n)
        values={k:total(k,a,b,x) for k in costs}
        winner=max((k for k in costs if min(fit[k])>=0),key=values.get)
        for k in costs:
            lines=list(flows(k,a,b,x))
            for t,line in enumerate(lines):yield 'budget',3,(label,k,t,*line)
            yield 'decisions',2,(label,k,a,b,x,m,n,*fit[k],min(fit[k])>=0,sum(z[-2] for z in lines),
                                  values[k],root(k,a,b),winner==k)
    for label,m,n in product(['expected','slow'],[70000,88000,90000],[30000,35000]):
        a,b=map(D,('0.5','0.8') if label=='expected' else ('0.25','0.65'))
        valid=[k for k,v in options(m,n).items() if min(v)>=0]
        freq=Counter()
        entry=('', 'none')
        for pct in range(0,101,5):
            values={k:total(k,a,b,D(pct)/100).quantize(D('.01')) for k in costs}
            win=max(valid,key=values.get)
            freq[win]+=1
            if win!='manual' and not entry[0]:entry=(pct,win)
            yield 'grid',6,(label,a,b,m,n,pct,'subscribe' in valid,'purchase' in valid,
                           values['subscribe'],values['purchase'],win,values[win])
        yield 'switches',5,(label,a,b,m,n,'|'.join(valid[1:]) or 'none',
                            min((root(k,a,b) for k in valid[1:]),default=''),*entry,*(freq[k] for k in costs))

def vc():
    data=[tuple(map(int,r.values())) for r in rows(PROJECTS/'VC-01/months.csv')]
    expense=[6000+75*n for _,_,n,_,_ in data]
    for plan,lag,share,mult in [('visit',1,0,100),*(('linked',*v) for v in product([0,1,3],[0,50,100],[80,100,120]))]:
        key=(plan,lag,share,mult)
        adj=sum((1000*m-mult*out) for _,m,_,_,out in data)*D(share)/10000
        gross=[D(140*n) if plan=='visit' else D(m*14*(104 if score>=90 else 96))/100
               for _,m,n,score,out in data]
        balance=[]
        pending=[]
        def due(z,t): return z[t-1] if 1<=t<=len(z) else 0
        for t in range(1,17):
            earned=sum(gross[:t])+adj*(t>=12)
            received=sum(gross[:max(0,t-lag)])+adj*(t>=13+lag)
            pending.append(earned-received)
            balance.append(30000+received-sum(expense[:t]))
            yield 'cash',5,(*key,t,due(gross,t),adj*(t==12),due(expense,t),due(gross,t-lag),
                          adj*(t==13+lag),due(gross,t)+adj*(t==12)-due(expense,t),pending[-1],balance[-1])
        net=sum(gross)+adj-sum(expense)
        yield 'summary',4,(*key,sum(gross),adj,sum(gross)+adj,sum(expense),net,100*net/(sum(gross)+adj),
                             balance[11],pending[11],balance.index(min(balance))+1,min(balance),balance[-1])

def sc():
    p=json.loads((PROJECTS/'SC-01/inputs.json').read_text())
    N=p['runs']
    streams=[]
    for i in range(N):
        rng=Random(p['seed']+i)
        streams.append([(p['demand_low']+int((p['demand_high']-p['demand_low']+1)*rng.random()),
                         rng.random()<p['delay_probability'],rng.random()<p['delay_probability'])
                        for d in range(p['days'])])
    lot=p['lot']
    for budget,shock in product(p['budgets_usd'],['independent','shared']):
        candidates=[]
        for level in p['points']:
            outcomes=[]
            for src in ('single','split'):
                key=(budget,shock,level,src)
                b=0 if src=='single' else lot//2
                price=(lot-b)*p['supplier_a_usd']+b*p['supplier_b_usd']
                sample=[]
                for r,seq in enumerate(streams,1):
                    due=Counter()
                    requested=deficit=short=spend=closing_sum=blocked=total_bought=0
                    delivered=p['initial_units']
                    for day,(qty,A,B) in enumerate(seq,1):
                        B=A if shock=='shared' else B
                        delivered+=due[day]
                        requested+=qty
                        # Prefix deficit is cumulative lost sales. No backorders.
                        loss=max(0,requested-delivered-deficit)
                        deficit+=loss
                        short+=bool(loss)
                        remaining=delivered-requested+deficit
                        closing_sum+=remaining
                        position=p['initial_units']+total_bought-requested+deficit
                        ordered=0
                        if level>=position and day+p['normal_days']<=p['days']:
                            if spend+price<=budget:
                                ordered=lot
                                spend+=price
                                total_bought+=lot
                                for amount,late in [(lot-b,A),(b,B)]:
                                    due[day+p['normal_days']+late*p['extra_days']]+=amount
                            else: blocked+=1
                        transit=p['initial_units']+total_bought-delivered
                        if (r,budget,level)==(1,12000,70):
                            yield 'ledger',5,(*key,day,qty,int(A),int(B),due[day],qty-loss,loss,
                                            remaining,position,ordered,transit,spend)
                    rec=(requested,deficit,short,D(closing_sum*p['holding_cents_per_unit_day'])/100,
                         spend,blocked,remaining,transit)
                    sample.append(rec)
                    yield 'trials',5,(*key,r,*rec)
                sums=list(map(sum,zip(*sample)))
                result=(D(100)*(sums[0]-sums[1])/sums[0],*(D(sums[i])/N for i in (2,1,3,4,5,6,7)))
                yield 'policies',4,(*key,*result)
                fill,days,loss,holding,committed,*_=result
                candidates.append((fill,days,holding,committed,level,src))
                outcomes.append([row[2] for row in sample])
            dif=[y-x for x,y in zip(*outcomes)]
            avg=D(sum(dif))/N
            se=((sum(v*v for v in dif)-N*avg**2)/(N-1)/N).sqrt()
            yield 'paired',3,(budget,shock,level,avg,se,avg-D('1.96')*se,avg+D('1.96')*se,
                              sum(v<0 for v in dif),dif.count(0),sum(v>0 for v in dif))
        for floor in p['minimum_fill_pct']:
            def winner(idx):
                options=[(v[idx],v[3-idx],*v[3:]) for v in candidates if v[0]>=floor]
                if not options:return 'none'
                *_,point,src=min(options)
                return f'{src}-{point}'
            yield 'decisions',3,(budget,shock,floor,winner(1),winner(2))

def ra():
    files={r['id']:{k:int(x) for k,x in list(r.items())[2:]} for r in rows(PROJECTS/'RA-02/proposals.csv')}
    limits=json.loads((PROJECTS/'RA-02/limits.json').read_text())
    def groups(s):
        return [''.join(group) for n in range(len(s)+1) for group in combinations(s,n)]
    pool=groups(sorted(files))
    costs={}
    for s in pool:
        costs[s]=(len(s),*(sum(files[i][key] for i in s) for key in ('internal_usd','award_usd','hours')),
                  sum(any(files[i][key] for i in s) for key in ('access','operations','workforce','informatics','methods')))
        yield 'subsets',1,(s or 'none',*costs[s])
    def rank(s):
        n,c,a,h,t=costs[s]
        return (-t,-a,c,s)
    @lru_cache(None)
    def calendar(s,h,late):
        # Build possible schedules from available seats month by month.
        valid=[]
        for tup in product(range(1,4),repeat=len(s)):
            loads=[0,0,0]
            for i,m in zip(s,tup):
                r=files[i]
                loads[m-1]+=r['hours']
                if loads[m-1]>h or not r['ready']+r['late_by']*(i in late)<=m<=r['latest']:
                    break
            else:
                valid.append((tup,loads))
        if valid:
            days,used=min(valid)
            return (' '.join(f'{i}{t}' for i,t in zip(s,days)) or 'none',*used)
    def retained(plan,h,late):
        choices=[s for s in groups(plan) if calendar(s,h,late)]
        best=min(choices,key=lambda s:(-len(s),rank(s)))
        return (len(plan)-len(best),best or 'none',costs[best][2],costs[best][4],*calendar(best,h,late))
    for h,b in product(limits['monthly_hours'],limits['budgets_usd']):
        funded=[s for s in pool if costs[s][1]<=b]
        for when,late in [('timely',''),('delayed','BCE')]:
            actual=[s for s in funded if calendar(s,h,late)]
            for s in actual:
                yield 'feasible',4,(b,h,when,s or 'none',*costs[s],*calendar(s,h,late))
            for policy,choices in [('budget',funded),('pooled',[s for s in funded if costs[s][3]<=h*3]),('calendar',actual)]:
                plan=min(choices,key=rank)
                yield 'decisions',4,(b,h,when,policy,len(choices),plan,*costs[plan],*retained(plan,h,late))
                if when=='timely':
                    for state in groups('BCE'):
                        yield 'stress',5,(b,h,policy,plan,state or 'none',*retained(plan,h,state))

def canonical(x):
    if isinstance(x,(int,float,D)) and type(x)!=bool:
        return str(D(str(x)).normalize()) if D(str(x))%1 else str(int(x))
    try: return canonical(D(x)) if type(x)==str and x else str(x)
    except ArithmeticError:return str(x)

def criterion(p,f,k):
    if p=='HF-01':
        if k=='break_even_pct':return 3
        if k.endswith('_usd') or k in ('hours_released','overtime_hours_avoided'):return 2
    if p=='VC-01' and k=='margin_pct':return 6
    if p=='SC-01' and (k.startswith('mean_') or k in ('fill_pct','split_minus_single','mcse','low','high','holding_usd')):return 8
    return None

def verify():
    frozen()
    originals={}
    evidence={}
    report=[]
    for p,model in zip(IDS,[hf,vc,sc,ra]):
        proposed={}
        for f,n,values in model():
            tag=p,f
            if tag not in proposed:proposed[tag]=(n,{})
            k=tuple(map(canonical,values[:n]))
            if k in proposed[tag][1]:raise ValueError('Duplicate model key')
            proposed[tag][1][k]=values
        for (_,f),(n,index) in proposed.items():
            file=PROJECTS/p/'results'/(f+'.csv')
            loc=file.relative_to(BASE).as_posix()
            data=rows(file)
            for line,item in enumerate(data,2):
                key=tuple(map(canonical,list(item.values())[:n]))
                fresh=index.pop(key)
                if len(fresh)!=len(item):raise ValueError('Field count')
                originals[p,f,line]=item
                evidence[p,f,line]=dict(zip(item,fresh))
                for field,val in zip(item,fresh):
                    digits=criterion(p,f,field)
                    if digits is not None and val!='':
                        val=round(D(val),digits)
                    if canonical(val)!=canonical(item[field]):
                        raise ValueError((p,f,line,field,item[field],val))
            if index:raise ValueError('Missing rows')
            report.append(dict(project=p,source=loc,rows=len(data),all_cells=len(data)*len(data[0]),keys=' '.join(list(data[0])[:n]),verdict='matched',sha256=digest(file)))
    return originals,evidence,report
