"""Independent follow-up to the three kinds of unpaired label."""
from replay import C,D,check,encode,read
import sys,hashlib
from decimal import Decimal as N, localcontext
from itertools import product,combinations
from collections import defaultdict

def old(k):
    return {r.pop('setting'):r for r in read(C/'labs'/k/'comparison.csv')}

def references():
    directory=C/'community'
    tracts={}
    for r in read(directory/'tracts.csv'):
        n=int(r['B28001_E001'])
        a=int(r['B28001_E011'])
        b=sum(int(r['B28002_E'+j]) for j in ('003','012','013'))
        check(int(r['B28002_E004'])+b==n==int(r['B28002_E001']),'denominator')
        tracts[r['GEO_ID']]=(n,a,b)
    check(len(tracts)==206,'frame')
    total,a,b=[sum(z) for z in zip(*tracts.values())]
    cols=defaultdict(list)
    for r in read(directory/'replicates.csv'):
        cols[r['table'],r['line']].append((r['GEO_ID'],[int(r['Var_Rep'+str(i)]) for i in range(1,81)]))
    rg={}
    for field,values in cols.items():
        check(len(values)==206 and {x for x,_ in values}==set(tracts),'replicate coverage')
        rg[field]=[sum(x) for x in zip(*(v for _,v in sorted(values)))]
    first=rg['B28001','1'];second=rg['B28002','1']
    check(first==second and min(first)>0,'replicates')
    check(sorted(cols['B28001','1'])==sorted(cols['B28002','1']),'household replicates')
    def band(value,numerators):
        ref=N(value)/total
        error=(sum((N(x)/y-ref)**2 for x,y in zip(numerators,first))/20).sqrt()*N('1.645')
        return {'central':ref,'lower':ref-error,'upper':ref+error}
    return tracts,band(a,rg['B28001','11']),band(b,[n-c for n,c in zip(second,rg['B28002','4'])])

def population():
    with localcontext() as ctx:
        ctx.prec=45
        t,device,broad=references()
        previous=old('PH-02')
        refrows=previous.copy()
        new=[];out=[]
        for size,i,j in product((5,10,20),device,broad):
            x=device[i];y=broad[j]
            prior=refrows[f'{size} sites, device central, broadband central, floor 1']['detail'].split()
            picks=[];members=[]
            for cutoff in [1,500]:
                name=f'{size} sites, device {i}, broadband {j}, floor {cutoff}'
                ranks=sorted((max(-N(a)/x,-N(b)/y)/n,k) for k,(n,a,b) in t.items() if n>=cutoff)
                keep=[k for score,k in ranks[:size]]
                union=len(set(keep)&set(prior));protected=sum(score<-1 for score,_ in ranks)
                ties=sum(score==ranks[size-1][0] for score,_ in ranks)-1
                picked=dict(eligible=len(ranks),above_both=protected,retained=union,cutoff_ties=ties,detail=' '.join(keep))
                if name in previous:
                    r=previous.pop(name)
                    check(all(str(v)==r[k] for k,v in picked.items()),(name,picked))
                    check(max(abs(100*z-N(r[key])) for key,z in [('device_pct',x),('broadband_pct',y)])<N('1e-11'),name)
                else:
                    new.append(dict(setting=name,device_pct=format(x*100,'.12f'),broadband_pct=format(y*100,'.12f'),**picked))
                picks.append(set(keep));members.append(union)
            out.append(dict(sites=size,device=i,broadband=j,reference_retained_floor1=members[0],reference_retained_floor500=members[1],
                difference=members[1]-members[0],pair_overlap=len(picks[0]&picks[1]),new_pair=int(i!='central' or j!='central')))
        check(not previous and len(new)==24,'population controls')
        return out,new

def routes():
    cases=sorted(read(C/'escalation/PE-04/inputs/complaints.csv'),key=lambda r:(int(r['opened']),r['case']))
    def schedule(rule,t,delay):
        logs=[]
        free={'A':t,'B':0}
        for r in cases:
            src=r['unit'];other='B' if src=='A' else 'A'
            opened,length,budget=map(int,[r['opened'],r['minutes'],r['budget']])
            local=max(free[src],opened)+length
            away=max(free[other],opened)+length+delay
            due=opened+budget
            change=(away<local and (rule=='central' or rule=='rescue' and local>due))
            desk=other if change else src
            end=away if change else local
            start=max(free[desk],opened)
            free[desk]=end
            logs.append((r['case'],src,desk,start,end,end-opened,max(0,end-due)))
        return logs
    def late(log):return {r[0] for r in log if r[-1]}
    previous=old('PE-04');out=[]
    for t,d in product((0,60,120),(0,15,30)):
        base=schedule('unit',t,0)
        check(schedule('unit',t,d)==base,'delayed unit control')
        for policy in ['unit','central','rescue']:
            if policy=='unit' and d:continue
            log=schedule(policy,t,d)
            ref=previous.pop(f'{policy} A starts {t} transfer {d}')
            result=(len(late(log)),sum(r[1]=='A' and r[-1]>0 for r in log),len(late(base)-late(log)),len(late(log)-late(base)),
                    sum(r[-1] for r in log),max(r[-2] for r in log),sum(r[1]!=r[2] for r in log),sum(r[4]-r[3] for r in log))
            check(result==tuple(map(int,ref.values())),ref)
            if policy=='central':
                out.append(dict(start=t,delay=d,unit=len(late(base)),central=result[0],
                    difference=result[0]-len(late(base)),recovered=result[2],newly_late=result[3],reused=int(d>0)))
    check(not previous,'complaint controls')
    return out

def hours():
    costs={r['provider']:int(r['usd']) for r in read(C/'planning/HS-04/inputs/partners.csv')}
    calendar=read(C/'planning/HS-04/inputs/calendar.csv')
    zones=sorted({r['zone'] for r in calendar})
    prev=old('HS-04');out=[];early={}
    for end in (21,20):
        offered=defaultdict(set)
        for r in calendar:
            for h in range(int(r['start']),min(end,int(r['end']))):
                offered[r['provider']].add((r['zone'],r['day'],h))
        prior=offered['Current']
        def score(plan):
            new=set().union(*(offered[p] for p in plan))-prior
            by={z:sum(tag==z for tag,_,_ in new) for z in zones}
            priority=sum(by[z] for z in zones if sum(tag==z for tag,_,_ in prior)<=1)
            return dict(new_hours=len(new),priority_hours=priority,price_usd=sum(costs[p] for p in plan),
                        **by,**{p:int(p in plan) for p in costs})
        for cap,objective in product((240,300,510,750),('Total','Priority')):
            metric='new_hours' if objective=='Total' else 'priority_hours'
            choices=[p for n in range(4) for p in combinations(sorted(costs),n) if sum(costs[x] for x in p)<=cap]
            p=min(choices,key=lambda v:(-score(v)[metric],-score(v)['new_hours'],score(v)['price_usd'],v))
            obs=score(p)
            name=f"End {end} USD {cap} {objective} pick "+'+'.join(p)
            ref=prev.pop(name)
            check(obs=={k:int(v) for k,v in ref.items()},name)
            if end==21:
                early[cap,objective]=p,obs
            else:
                base,fst=early[cap,objective];fixed=score(base)
                row=dict(cap=cap,objective=objective,end21='+'.join(base),end20='+'.join(p),choice_changed=int(p!=base))
                for k in ('new_hours','priority_hours','price_usd'):
                    row.update({k+'_21':fst[k],k+'_20_fixed':fixed[k],k+'_20_optimal':obs[k],k+'_delta':obs[k]-fst[k]})
                out.append(row)
    check(not prev,'partner controls')
    return out

def tables():
    for line in (D/'secondary.sha256').read_text().splitlines():
        h,path=line.split('  ',1);check(hashlib.sha256((D/path).read_bytes()).hexdigest()==h,path)
    interpretation,computed=population()
    return {'floor.csv':interpretation,'added.csv':computed,'response.csv':routes(),'closing.csv':hours()}
if __name__=='__main__':
    for name,rows in tables().items():
        if '--write' in sys.argv:(D/name).write_bytes(encode(rows))
        check(encode(rows)==(D/name).read_bytes(),name)
