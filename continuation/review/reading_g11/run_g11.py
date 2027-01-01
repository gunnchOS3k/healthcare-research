"""Offline comparison of two frozen fictional ledgers. No empirical estimates."""
from decimal import Decimal as D
from itertools import product, combinations, groupby
from pathlib import Path
from collections import namedtuple
from functools import lru_cache
import csv, hashlib, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REVIEW = HERE.parent
def rows(path):
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))

def verify(ok, label):
    if not ok:
        raise ValueError(label)

def freeze():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, path = line.split('  ', 1)
        verify(hashlib.sha256((HERE/path).read_bytes()).hexdigest() == digest, path)

def inputs():
    records = rows(ROOT/'supplies/SC-05/inputs/packages.csv')
    verify(''.join(r['item'] for r in records)=='ABCDE','package order')
    goods = tuple(tuple(map(int,list(r.values())[1:])) for r in records)
    lamps = rows(ROOT/'energy/FS-04/inputs/lighting.csv')
    return goods, lamps

def mixset(goods, half=0, extra=0):
    for x in product(*(range(1+g[-1]//(1+half)) for g in goods)):
        dollars = sum((n+extra-i)*p+i*q for i,(n,p,q,*_) in zip(x,goods))
        grams = sum((n+extra-i)*g+i*h for i,(n,p,q,g,h,_) in zip(x,goods))
        yield grams, dollars, x

def losssets(limit):
    return [v for n in range(limit+1) for v in combinations(range(5),n)]

def loss_tag(indices):
    return ''.join('ABCDE'[j] for j in indices) or 'none'

def effect(goods, x, lost, fee):
    # Marginal loss relative to the planned order, including full cancellation credit.
    count = sum(x[j] for j in lost)
    cost = sum(x[j]*(goods[j][1]+fee-goods[j][2]) for j in lost)
    mass = sum(x[j]*(goods[j][3]-goods[j][4]) for j in lost)
    return count, cost, mass

def package_controls(goods):
    original = rows(ROOT/'supplies/results/SC-05.csv')
    verify(original == rows(ROOT/'labs/SC-05/comparison.csv'),'SC-05 teaching copy')
    for row in original:
        setting,*values = row.values()
        cap,half,extra=map(int,setting.split('-'))
        choices=list(mixset(goods,half,extra))
        fund=[p for p in choices if p[1]<=cap]
        g,c,x=min(fund,default=(-1,-1,(-1,)*5))
        verify(list(map(int,values))==[g,c,max(0,choices[0][1]-cap),len(fund),*x],setting)
    prev=REVIEW/'facility_plans/results'
    saved = rows(prev/'SC-05.csv')
    detail = {tuple(r.values())[:5]:list(map(int,list(r.values())[5:])) for r in rows(prev/'substitutions.csv')}
    count=len(detail)
    for row in saved:
        cap,half,fee,rule,*numbers=row.values()
        options=list(mixset(goods,int(half)))
        possible=[]
        for g,c,x in options:
            test=[]
            for loss in losssets(1):
                affected,dc,dg = effect(goods,x,loss,int(fee))
                gap=max(0,c+dc-int(cap))
                test.append((affected,c+dc,g+dg,gap,int(not gap)))
            worst=max(i[2] for i in test)
            if c<=int(cap) and (rule=='normal' or all(i[4] for i in test)):
                possible.append((worst if rule=='protected' else g,g,c,x,test))
        _,g,c,x,test=min(possible)
        vals=[len(possible),options[0][1],options[0][0],*x,c,g,max(i[1] for i in test),
              max(i[2] for i in test),sum(i[3]>0 for i in test),max(i[3] for i in test),
              max(i[0] if i[3] else 0 for i in test)]
        verify(list(map(int,numbers))==vals,'single loss')
        for loss,state in zip(losssets(1),test):
            verify(detail.pop((cap,half,fee,rule,loss_tag(loss)))==list(state),'single bill')
    verify(not detail,'extra cases')
    return [('original SC-05 with copy',len(original)),('prior single-loss decisions',len(saved)),
            ('prior single-loss bills',count)]

Light = namedtuple('Light','mask cost name kwh')
def lighting(lamps):
    for mask in range(32):
        selected=[r for r in lamps if int(r['id'])&mask]
        cost=sum(int(r['capital']) for r in selected)
        kwh=[]
        for g,e in product((1,2),repeat=2):
            wh=0
            for r in selected:
                divisor={'entry':e,'garage':g}.get(r['area'],1)
                wh+=int(r['lamps'])*(int(r['old_W'])-int(r['new_W']))*int(r['hours'])//divisor
            verify(wh%1000==0,'kWh precision')
            kwh.append(wh//1000)
        yield Light(mask,cost,' '.join(r['area'] for r in selected),tuple(kwh))

def lighting_controls(items):
    original=rows(ROOT/'energy/results/FS-04.csv')
    verify(original==rows(ROOT/'labs/FS-04/comparison.csv'),'FS-04 teaching copy')
    src=rows(ROOT/'energy/results/FS-04-trace.csv')
    trace={(r['setting'],int(r['mask'])):r for r in src}
    for row in original:
        setting,*vals=row.values()
        cap,g,e=setting.split()
        cap=int(cap)
        i=(int(g[-1])-1)*2+int(e[-1])-1
        for l in items:
            old=trace.pop((setting,l.mask))
            verify((old['areas'],int(old['capital']),D(old['kWh']),int(old['feasible']))==
                   (l.name,l.cost,l.kwh[i],int(l.cost<=cap)),setting)
        winner=min((x for x in items if x.cost<=cap),key=lambda x:(-x.kwh[i],x.cost,x.mask))
        k=winner.kwh[i]
        verify(list(map(D,vals))==[k,winner.cost,winner.mask,15*k],setting)
    verify(not trace,'lighting trace')
    old=rows(REVIEW/'continuity_costs/results/FS-04.csv')
    later={(r['cap'],r['fee'],r['rule']):r for r in rows(REVIEW/'energy_rank/results/decisions.csv')
           if r['spacing']=='0'}
    for row in old:
        key=tuple(row.values())[:3]
        cap,fee,rule=key
        pool=[]
        for l in items:
            price=l.cost+int(fee)*(len(l.name.split())>=2)
            if price<=int(cap):
                pool.append(l._replace(cost=price))
        best=[max(l.kwh[i] for l in pool) for i in range(4)]
        def regret(l):
            return max(a-b for a,b in zip(best,l.kwh))
        def rank(l):
            return {'nominal':-l.kwh[0],'floor':-min(l.kwh),'regret':regret(l)}[rule]
        w=min(pool,key=lambda l:(rank(l),l.cost,l.mask))
        values=[w.mask,w.cost,w.kwh[0],min(w.kwh),regret(w),15*min(w.kwh),sum(rank(z)==rank(w) for z in pool)]
        check=later.pop(key)
        for prior in (row,check):
            verify([D(prior[j]) for j in list(row)[3:]]==values,key)
    verify(not later,'unmatched lighting')
    return [('original FS-04 with copy',len(original)),('lighting option rows',len(src)),
            ('prior fixed lighting plans',len(old)),('immediate commissioning overlap',len(old))]

Pack=namedtuple('Pack','x cost worst lost local states')
def orders(goods):
    for g,c,x in mixset(goods):
        states=[]
        for loss in losssets(2):
            count,dc,dg=effect(goods,x,loss,35)
            states.append((loss_tag(loss),count,4*c+dc,4*g+dg,4*sum(x)-count))
        yield Pack(x,4*c,max(r[2] for r in states),max(r[1] for r in states),4*g,states)

def combined(pack,h):
    return max(s[3]+h*s[4] for s in pack.states)

def portfolio(items,packs,extras):
    dc,dg=extras
    comparison=[]
    selected={}
    # Only the most energy-efficient light bundle at each residual budget can win.
    @lru_cache(None)
    def lights(cap,floor):
        possible=[z for z in items if z.cost<=cap and min(z.kwh)>=floor]
        return len(possible),min(possible,key=lambda z:(-min(z.kwh),z.cost,z.mask),default=None)
    for cap,floor,extra,k,late in product((11000,11500,12500,13500),(0,14100,15000,20100),(0,1),(4,9),(0,2)):
        options=[]
        feasible=0
        for p in packs:
            if p.lost>k+late:
                continue
            count,l=lights(cap-p.worst-dc*extra,floor)
            feasible+=count
            if l is not None:
                options.append(((-min(l.kwh),l.cost+p.worst+dc*extra,p.local+dg*extra,l.mask,p.x),p,l))
        minimum=min(z.cost for z in items if min(z.kwh)>=floor)+min(p.worst for p in packs if p.lost<=k+late)+dc*extra
        verify(bool(feasible)==(minimum<=cap),'funding certificate')
        for h in (0,300,800):
            controls=cap,floor,extra,k,late,h
            core=dict(zip('cap_usd floor_kwh extra_per_item rush_capacity late_limit supplier_g'.split(),controls))
            core.update(feasible_pairs=feasible,min_funding=minimum,shortfall=max(0,minimum-cap),
                        annual_lots=92+5*extra)
            fields=('mask areas A B C D E capital min_kwh full_kwh base_orders_usd peak_orders_usd '
                    'peak_total_usd normal_local_g peak_local_g local_at_peak_g supplier_at_peak_g '
                    'combined_peak_g max_replacements max_late min_q4_on_time cash_loss mass_loss').split()
            values=['']*len(fields)
            if options:
                tie,p,l=min(options,key=lambda o:(combined(o[1],h),o[0]))
                expensive=max(p.states,key=lambda s:s[2])
                heavy=max(p.states,key=lambda s:s[3]+h*s[4])
                local=heavy[3]+dg*extra
                delay=max(p.lost-k,0)
                values=[l.mask,l.name,*p.x,l.cost,-tie[0],l.kwh[0],p.cost+dc*extra,p.worst+dc*extra,
                        tie[1],tie[2],max(s[3] for s in p.states)+dg*extra,local,heavy[4]*h,
                        local+heavy[4]*h,p.lost,delay,23+5*extra-delay,expensive[0],heavy[0]]
                if (extra,k,late,h)==(1,4,0,0) and cap==11500 and floor in (14100,15000):
                    selected[floor]=(l,p,local,options)
            verify(len(fields)==len(values),'schema')
            comparison.append({**core,**dict(zip(fields,values))})
    return comparison,selected

def primary(selected,items,packs,extras):
    dc,dg=extras
    detail=[]
    caps=[]
    intervals=[]
    for floor,(l,p,_,pool) in selected.items():
        for state,n,w,g,count in p.states:
            detail.append(dict(floor_kwh=floor,loss=state,mask=l.mask,replacements=n,
                 q4_on_time=28-max(0,n-4),annual_light=count,purchase_usd=w+dc,
                 capital=l.cost,total_usd=w+dc+l.cost,local_g=g+dg))
        cost=min(j.cost for j in items if min(j.kwh)>=floor)
        available=[j for j in packs if j.lost<=4]
        bound=selected[14100][2]
        keep=min(j.worst for j in available if combined(j,0)+dg<=bound)
        caps.append(dict(floor_kwh=floor,minimum=cost+dc+min(j.worst for j in available),
                         mass_limit_g=bound,minimum_holding_mass=cost+dc+keep))
        def winner(h):
            data=[(combined(plan,h),tie) for tie,plan,_ in pool]
            key,tie=min(data)
            return tie,count_ties(data,key)
        for (tie,ties),values in groupby(range(2001),winner):
            band=list(values)
            _,p1,l1=next(o for o in pool if o[0]==tie)
            intervals.append(dict(floor_kwh=floor,from_g=band[0],through_g=band[-1],mask=l1.mask,
                 **dict(zip('ABCDE',p1.x)),total_usd=tie[1],min_kwh=-tie[0],
                 first_g=combined(p1,band[0])+dg,last_g=combined(p1,band[-1])+dg,
                 tied_pack_vectors=ties))
    return detail,caps,intervals

def count_ties(data,best):
    return sum(x==best for x,_ in data)

def sources():
    a={r['quantity']:D(r['value']) for r in rows(HERE/'public_numbers.csv')}
    data=[]
    for label in ('set','single'):
        result=a[label+'_wash']+a[label+'_steam']
        verify(result==a[label+'_sum'],label)
        data.append((label,'gCO2e_per_instrument',a[label+'_sum'],result,'sum reproduced'))
    for label in ('same','reduced'):
        change=100*(a['tunable']-a[label])/a[label]
        verify(round(change)==a[label+'_pct'],label)
        data.append((label+'_change','percent',a[label+'_pct'],round(change,4),'rounding reproduced'))
        nominal=a[label+'_count']*a['fixed_watts']*a['hours']*365/1000
        data.append((label+'_baseline','kWh_per_year',a[label],nominal,'scale unresolved'))
    for label in ('same','reduced','tunable'):
        units=a[('same' if label=='tunable' else label)+'_count']
        watts=a[('tunable' if label=='tunable' else 'fixed')+'_watts']
        bound=units*watts*8760/1000
        data.append((label+'_continuous','kWh_per_year',a[label],bound,'above modeled 24-hour nameplate' if a[label]>bound else 'within'))
    return [dict(check=k,unit=u,published=v,recalculated=r,assessment=s) for k,u,v,r,s in data]

def save(target):
    freeze()
    goods,lamps=inputs()
    lights=list(lighting(lamps))
    checks=package_controls(goods)+lighting_controls(lights)
    packs=list(orders(goods))
    extras=sum(g[1] for g in goods),sum(g[3] for g in goods)
    result,selected=portfolio(lights,packs,extras)
    detail,caps,bands=primary(selected,lights,packs,extras)
    output=dict(controls=[dict(control=k,rows=n,differences=0) for k,n in checks],
          comparison=result,states=detail,thresholds=caps,bands=bands,published=sources())
    target.mkdir(parents=True,exist_ok=True)
    for name,values in output.items():
        with (target/(name+'.csv')).open('w',newline='') as fp:
            writer=csv.DictWriter(fp,fieldnames=list(values[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(values)
    return {k:len(v) for k,v in output.items()}

if __name__=='__main__':
    print(save(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'))
