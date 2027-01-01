"""Two automated numerical cross-checks against the original reference data.
Python 3.9+, no network, no write operations. Does not import either project's code.
Run from the kit with python3 checks/recheck.py /path/to/healthcare-research.
Output figures refer only to the original reference version.
"""
import csv, json, sys, math
from pathlib import Path
from collections import Counter
from decimal import Decimal as D
from itertools import product
from fractions import Fraction as F

def require(test, reason):
    if not test:
        raise ValueError(reason)

def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def budget(folder):
    m = json.loads((folder/'inputs.json').read_text(),parse_float=D,parse_int=D)
    data=read(folder/'results/grid.csv')
    hours=m['annual_coordination_tasks'] * m['minutes_released_per_task']/60
    factor=1/(1+m['discount_rate'])
    years2to5=sum(factor**i for i in range(2,6))
    def value(kind,first,later,conversion):
        c=m['options'][kind]
        def avoid(adopt):
            return min(m['annual_overtime_hours'],adopt*hours*conversion)*m['overtime_cost_per_hour']
        firstnet=avoid(first)-c['annual_fee']-c['training']
        steady=avoid(later)-c['annual_fee']
        return -c['capital']+factor*firstnet+years2to5*steady
    expected=set(product(['expected','slow'],[70000,88000,90000],[30000,35000],range(0,101,5)))
    wins=Counter()
    for row in data:
        mode=row['uptake']
        cap,op,rate=map(int,[row['capital_limit'],row['annual_operating_limit'],row['conversion_pct']])
        expected.remove((mode,cap,op,rate))
        y,z=(D('.5'),D('.8')) if mode=='expected' else (D('.25'),D('.65'))
        require((D(row['adoption_y1']),D(row['adoption_y2_to_y5']))==(y,z),'uptake')
        eligible={'manual':D('0')}
        for kind in ['subscribe','purchase']:
            terms=m['options'][kind]
            allowed=terms['capital']<=cap and terms['annual_fee']+terms['training']<=op
            require(str(allowed)==row[kind+'_feasible'],'budget flag')
            v=value(kind,y,z,D(rate)/100).quantize(D('.01'))
            require(v==D(row[kind+'_npv_usd']),'net present value')
            if allowed: eligible[kind]=v
        best=max(eligible,key=eligible.get)
        require((best,eligible[best])==(row['preferred'],D(row['winner_npv_usd'])),'choice')
        wins[best]+=1
    require(not expected and wins=={'manual':149,'purchase':84,'subscribe':19},'grid coverage')
    print('A05 | All 252 grid cells matched for feasibility, both NPVs and the winning decision.',dict(wins))
    # Additional illustrative sensitivity. Both contracts fit the capital-relief case.
    base=m['base']
    relief={**base,**m['overrides']['capital_relief']}
    require(all(c['capital']<=relief['capital_limit'] and c['training']+c['annual_fee']<=relief['annual_operating_limit'] for c in m['options'].values()),'choice set')
    z=base['adoption_y2_to_y5']
    y=base['adoption_y1']
    conversion=base['conversion']
    sub=value('subscribe',y,z,conversion)
    high=value('purchase',y,z,conversion)
    low=value('purchase',D('0'),z,conversion)
    require(high>sub>low and sub>0 and hours*y*conversion<=m['annual_overtime_hours'],'illustration')
    cutoff=(sub-low)/(high-low)*y
    print('A05 extension | capital relief only, keep all fees, subscription unchanged, vary only purchase year-one uptake.')
    print(f'Purchase year-one indifference before rounding: {cutoff:.4%}. Subscription NPV USD {sub:.2f}.')
    for r in ('0.20','0.30','0.50'):
        print(f'  Purchase adoption {D(r):.0%} -> purchase NPV USD {value("purchase",D(r),z,conversion):.2f}')
    print('Deterministic synthetic assumptions. No probabilities, empirical prices or estimated implementation effects.')

def access(folder):
    rows=read(folder/'tracts.csv')
    indexed={}
    seen=set()
    for r in rows:
        key=r['GEO_ID']
        require(key not in seen,'duplicate tract')
        seen.add(key)
        n=int(r['B28001_E001'])
        require(n==int(r['B28002_E001']) and n>=0,'denominator mismatch')
        b=n-int(r['B28002_E004'])
        d=int(r['B28001_E011'])
        require(0<=b<=n and 0<=d<=n,'invalid margin')
        if n: indexed[key]=(n,b,d,r)
    N,B,Dv=[sum(x[k] for x in indexed.values()) for k in range(3)]
    require((len(rows),len(indexed),N,B,Dv)==(206,201,307402,29304,16438),'denominators')
    def delta(x,n,mx,mn):
        require(0<=x<n,'review 100% subset per ACS guidance')
        t=F(mx*mx)-F(x*mn,n)**2
        if t<0: t=F(mx*mx)+F(x*mn,n)**2
        return math.sqrt(t)/n
    vals={}
    for view,s in [('point',0),('lower',-1),('upper',1)]:
        scores={x:{} for x in ['broadband','device','joint']}
        for key,(n,b,d,r) in indexed.items():
            mn=int(r['B28001_M001'])
            bb=max(0,min(1,F(b,n)+s*delta(n-b,n,int(r['B28002_M004']),mn)))
            dd=max(0,min(1,F(d,n)+s*delta(d,n,int(r['B28001_M011']),mn)))
            scores['broadband'][key]=bb
            scores['device'][key]=dd
            scores['joint'][key]=min(bb*N/B,dd*N/Dv)
        for rule,score in scores.items():
            vals[view,rule]=sorted(score,key=lambda x:(-score[x],x))
    above=sum(b*N>B*n and d*N>Dv*n for n,b,d,_ in indexed.values())
    allthree=set.intersection(*[set(vals[v,'joint'][:10]) for v in ['point','lower','upper']])
    require(above==65 and len(allthree)==4,'D01 headline')
    tests=set(product(['lower','point','upper'],['joint','device','broadband'],[5,10,20]))
    for row in read(folder/'results/sensitivity.csv'):
        v,k,size=row['view'],row['rule'],int(row['size'])
        tests.remove((v,k,size))
        ls=vals[v,k][:size]
        total=sum(indexed[g][0] for g in ls)
        require(ls[0]==row['first'] and total==int(row['households']),'first/household sum')
        for name,pair in [('joint_point',('point','joint')),('same_rule_point',('point',k)),('same_view_joint',(v,'joint'))]:
            require(len(set(ls).intersection(vals[pair][:size]))==int(row[name]),'list agreement')
    require(not tests,'incomplete ranking table')
    print(f'D01 | {len(rows)} tracts, {len(indexed)} positive denominators, {N} households. Above both regional rates: {above}.')
    print(f'D01 | First tract, household sums and three overlap counts matched across 27 comparisons. {len(allthree)} common tracts across three joint top tens.')
    print('D01 extension | Vary the minimum household denominator, retaining the original regional benchmarks. Exploratory only.')
    for floor in (1,100,250,500):
        eligible=[g for g in vals['point','joint'] if indexed[g][0]>=floor]
        print(f'  Minimum {floor}: {len(eligible)} eligible, {len(set(eligible[:10]) & set(vals["point","joint"][:10]))} retained, {sum(indexed[g][0] for g in eligible[:10])} households in selected areas.')
    print('No household-level overlap or healthcare use inferred. Input extract not independently reacquired. No human signoff.')
if __name__=='__main__':
    if len(sys.argv)!=2: sys.exit('Usage: python3 checks/recheck.py /path/to/healthcare-research')
    p=Path(sys.argv[1])/'projects'
    budget(p/'HF-01')
    access(p/'PH-02')
