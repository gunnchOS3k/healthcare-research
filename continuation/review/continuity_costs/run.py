"""Separate, finite administrative planning scenarios. Standard library."""
from itertools import product
from pathlib import Path
from collections import defaultdict,deque
from functools import lru_cache
from fractions import Fraction
import csv,hashlib,sys
D=Path(__file__).resolve().parent;C=D.parents[1];P=C/'energy'
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def fixture(key,name):
    return [{k:int(v) if v.isdigit() else v for k,v in row.items()} for row in read(P/key/'inputs'/(name+'.csv'))]
def save(p,rows):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def verify():
    for line in (D/'frozen.sha256').read_text().splitlines():
        sha,p=line.split('  ',1)
        if hashlib.sha256((D/p).read_bytes()).hexdigest()!=sha:raise ValueError(p)
def subsets(items):
    assert sorted(q['id'] for q in items)==[2**n for n in range(len(items))]
    return {mask:[q for q in items if q['id']&mask] for mask in range(2**len(items))}
def service(path,budget,metric,limit,charge):
    if metric not in ['hours','points'] or charge not in (0,.5,1) or limit<1 or budget<0:raise ValueError('service parameters')
    ceilings=fixture('EX-02','capacity')
    sets=subsets(fixture('EX-02','services'))
    info={code:(len(g),sum(j['points'] for j in g),sum(j['kW'] for j in g)) for code,g in sets.items()}
    def step(previous,mask):
        starts=bin(mask&~previous).count('1')
        return starts,2*info[mask][2]+int(2*charge)*starts
    @lru_cache(None)
    def best(t,remaining,previous):
        if t==len(ceilings):return 0,0,()
        possible=[]
        for mask,v in info.items():
            n,units=step(previous,mask)
            if n>limit or units>min(remaining,2*ceilings[t][path]):continue
            neg,cost,seq=best(t+1,remaining-units,mask)
            possible.append((neg-v[metric=='points'],cost+units,(mask,)+seq))
        return min(possible)
    score,total,plan=best(0,2*budget,0)
    best.cache_clear()
    settings=dict(path=path,budget=budget,objective=metric,limit=limit,charge=charge)
    prev=0;log=[];seen=0
    for hour,mask in enumerate(plan,1):
        starts,units=step(prev,mask)
        count,points,power=info[mask]
        log.append(dict(**settings,hour=hour,ceiling=ceilings[hour-1][path],kW=power,mask=mask,
                        services=' '.join(v['job'] for v in sets[mask]),count=count,points=points,starts=starts,kWh=units/2))
        seen|=mask;prev=mask
    return dict(**settings,service_hours=sum(q['count'] for q in log),total_points=sum(q['points'] for q in log),
                kWh=total/2,starts=sum(q['starts'] for q in log),reached=bin(seen).count('1'),idle=plan.count(0)),log
def supply(opening,stress,mode,reserve):
    if min(opening,reserve)<0 or mode not in ('equal','gap','oldest') or stress not in ('usual','delay','half-B'):raise ValueError('supply')
    settings=dict(opening=opening,stress=stress,mode=mode,reserve=reserve)
    data=fixture('EX-05','shocks')
    stock=opening;pending=[deque(),deque()]
    log=[];cohorts=[];total=0
    for row in data:
        t=row['hour']
        slots=[row['a_limit'],row['b_limit']//(2 if stress=='half-B' else 1)]
        stock+=row['delivery']+(data[1]['delivery']*{2:-1,3:1}.get(t,0) if stress=='delay' else 0)
        for site in range(2):pending[site].extend([t]*row['ab'[site]])
        if t<4:total+=row['a']+row['b']
        sent=[0,0];floor=reserve if t<4 else 0
        while stock>floor:
            eligible=[i for i in range(2) if sent[i]<slots[i] and pending[i]]
            if not eligible:break
            i=min(eligible,key=lambda j:{'equal':sent[j],'gap':-len(pending[j]),'oldest':pending[j][0]}[mode])
            pending[i].popleft();sent[i]+=1;stock-=1
        for i,site in enumerate(pending):
            for born in range(1,t+1):
                cohorts.append(dict(**settings,hour=t,site='AB'[i],arrived=born,waiting=site.count(born)))
        log.append(dict(**settings,hour=t,to_A=sent[0],to_B=sent[1],gap_A=len(pending[0]),gap_B=len(pending[1]),stock=stock,
                        oldest_age=max([t-v[0] for v in pending if v] or [0]),second_miss=sum(v.count(t-1) for v in pending)))
    return dict(**settings,peak_gap=max(max(q['gap_A'],q['gap_B']) for q in log),kit_hours=sum(q['gap_A']+q['gap_B'] for q in log),
                final_A=len(pending[0]),final_B=len(pending[1]),unused=stock,second_miss=sum(q['second_miss'] for q in log),
                eligible=total,oldest_final=log[-1]['oldest_age'],worst_age=max(q['oldest_age'] for q in log)),log,cohorts
def active(row,t):return row['ordered']<=t and (row['canceled']=='' or row['canceled']>t)
def meals(rate,cut,setup,repeat):
    if rate<=0 or min(setup,repeat,cut)<0:raise ValueError('meals')
    label=dict(rate=rate,cut=cut,setup=setup,repeat=repeat)
    raw=fixture('FS-03','order_groups')
    logs=[];detail=[]
    for d in sorted(set(x['day'] for x in raw)):
        rows=[r for r in raw if r['day']==d]
        finished=0;issued=set();assigned=kept=late=waste=queue=0
        for t in [cut]+([cut+repeat] if repeat else []):
            batch=[r for r in rows if r['group'] not in issued and active(r,t)]
            issued.update(r['group'] for r in batch)
            qty=sum(r['count'] for r in batch)
            due=sum(r['count'] for r in batch if active(r,180))
            start=max(t,finished)
            wait=(start-t) if qty else 0
            if qty:finished=start+setup+(qty+rate-1)//rate
            queue+=wait;assigned+=qty;kept+=due;waste+=qty-due
            if finished>180:late+=due
            detail.append(dict(**label,day=d,lock=t,groups=' '.join(q['group'] for q in batch),qty=qty,wait=wait,
                             start=start if qty else '',finish=finished if qty else '',retained=due))
        final=sum(r['count'] for r in rows if active(r,180))
        logs.append(dict(**label,day=d,batch=assigned,finish=finished,final=final,discarded=waste,
                         late=late+final-kept,unassigned=final-kept,queue_min=queue))
    counts={k:sum(v[k] for v in logs) for k in ('batch','discarded','late','unassigned','queue_min','final')}
    return dict(**label,**counts,prepared=counts['final']+counts['discarded']),logs,detail
def lighting(cap,fee):
    if min(cap,fee)<0:raise ValueError('lighting')
    jobs=subsets(fixture('FS-04','lighting'))
    outcomes={};costs={};trace=[]
    for mask,group in jobs.items():
        costs[mask]=sum(q['capital'] for q in group)+fee*(len(group)>=2)
        for g,e in product([1,2],repeat=2):
            kwh=sum(q['lamps']*(q['old_W']-q['new_W'])*q['hours']//{'entry':e,'garage':g}.get(q['area'],1) for q in group)/1000
            outcomes.setdefault(mask,{})[g,e]=kwh
            trace.append(dict(cap=cap,fee=fee,garage=g,entry=e,mask=mask,areas=' '.join(q['area'] for q in group),
                              capital=costs[mask],kWh=kwh,feasible=int(costs[mask]<=cap)))
    eligible=[mask for mask in jobs if costs[mask]<=cap]
    optimum={key:min(eligible,key=lambda m:(-outcomes[m][key],costs[m],m)) for key in outcomes[0]}
    rows=[];details=[]
    for rule in ('nominal','floor','regret'):
        def rank(code):
            profile=outcomes[code]
            loss=max(outcomes[optimum[k]][k]-v for k,v in profile.items())
            return {'nominal':-profile[1,1],'floor':-min(profile.values()),'regret':loss}[rule]
        mask=min(eligible,key=lambda m:(rank(m),costs[m],m))
        setting=dict(cap=cap,fee=fee,rule=rule)
        values=outcomes[mask];regrets=[]
        for (g,e),v in values.items():
            best=optimum[g,e]
            gap=outcomes[best][g,e]-v;regrets.append(gap)
            details.append(dict(**setting,garage=g,entry=e,mask=mask,kWh=v,avoided_cents=int(15*v),
                                path_best=best,regret=gap))
        rows.append(dict(**setting,mask=mask,capital=costs[mask],nominal_kWh=values[1,1],min_kWh=min(values.values()),
                         worst_regret=max(regrets),min_cents=int(15*min(values.values())),ties=sum(rank(m)==rank(mask) for m in eligible)))
    return rows,details,trace
def build(out):
    verify()
    tables=defaultdict(list);old=defaultdict(list)
    def control(code,name,row,trace):
        old[code].append(dict(row,setting=name))
        old[code+'-trace']+=[dict(x,setting=name) for x in trace]
    for p,b,m,l,c in product(['regular','heat'],[12,20,40],['hours','points'],[1,2,4],[0,.5,1]):
        r,t=service(p,b,m,l,c);tables['EX-02'].append(r);tables['continuity']+=t
        if l==4 and c==0:control('EX-02',f'{p} {b}kWh {m}',r,t)
    for m,o,s,z in product(['equal','gap','oldest'],[0,12],['usual','delay','half-B'],[0,4,8]):
        r,t,q=supply(o,s,m,z);tables['EX-05'].append(r);tables['issues']+=t;tables['cohorts']+=q
        if m!='oldest' and not z:control('EX-05',f'{m} {o} {s}',r,t)
    for a,t,k,f in product([1,2,3],[30,60,90],[12,24],[0,15,30,45]):
        r,days,line=meals(a,t,k,f);tables['FS-03'].append(r);tables['days']+=days;tables['batches']+=line
        if k==24 and not f:
            if t==30:baseline=r['late']
            control('FS-03',f'{a} per min at {t}',dict(r,passes=int(r['late']<=baseline)),days)
    for cap,fee in product([3500,6500,9500],[0,500,1000]):
        rows,saving,trace=lighting(cap,fee)
        tables['FS-04']+=rows;tables['paths']+=saving;tables['projects']+=trace
        if not fee:
            for q in saving[:4]:
                g,e=q['garage'],q['entry']
                group=[r for r in trace if r['garage']==g and r['entry']==e]
                winner=group[q['path_best']]
                control('FS-04',f'{cap} garage/{g} entry/{e}',dict(winner,kWh_saved=winner['kWh'],avoided_cents=15*winner['kWh']),sorted(group,key=lambda r:format(r['mask'],'05b')[::-1]))
    for key,new in old.items():
        for file in [P/'results'/(key+'.csv')]+([] if key.endswith('trace') else [C/'labs'/key/'comparison.csv']):
            ref=read(file)
            assert len(ref)==len(new),(file,len(new))
            for x,y in zip(ref,new):
                for k,v in x.items():
                    assert (str(y[k])==v if isinstance(y[k],str) else Fraction(v)==y[k]),(key,k,v,y[k])
        tables['controls'].append(dict(table=key,matched=len(new)))
    out.mkdir()
    for name,rows in tables.items():save(out/(name+'.csv'),rows)
if __name__=='__main__':build(Path(sys.argv[1]))
