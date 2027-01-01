"""VC-05. Paired renewal budgets and cash requirements under fixed fictional terms."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path

ROOT=Path(__file__).resolve().parent
CONTRACT=ROOT/'../../contracts'
EARLY=ROOT/'../contract_cases/results'
INPUT=CONTRACT/'VC-05/inputs'
COST=2000
CAPITAL=2000
LIMITS=(1000,2000)
COUNTS=(40,80)
STOPS=(0,20,40,60,80)
CONVERT=(0,50,100)
LAGS=(0,1)
OWNERS=('parent','available')
ORDERS=('receipt_first','fee_first')
KEYS='profile discount_pct conversion_pct annual_cost_usd lag_years'.split()


def require(value,message):
    if not value:
        raise ValueError(message)


def freeze():
    manifest=ROOT/'inputs.sha256'
    require(sha256(manifest.read_bytes()).hexdigest()==
            '01d48cd8893bf2739c9d59a6f0bac8a49ac1bb64c6760a738179089249fdf634','manifest')
    for line in manifest.read_text().splitlines():
        h,f=line.split('  ',1)
        require(sha256((ROOT/f).read_bytes()).hexdigest()==h,f)


def read(path):
    with path.open(encoding='utf8',newline='') as f:
        reader=csv.DictReader(f)
        require(reader.fieldnames and len(reader.fieldnames)==len(set(reader.fieldnames)),'bad column names')
        rows=list(reader)
    require(rows and all(None not in r and all(r.values()) for r in rows),'incomplete row')
    return rows


def index(rows,keys):
    out={tuple(r[k] for k in keys):r for r in rows}
    require(len(rows)==len(out),'duplicate key')
    return out


def money(q):
    c=round(100*F(q))
    return ('-' if c<0 else '')+f'{abs(c)//100}.{abs(c)%100:02}'


def compare_number(row,k,value,decimals=0):
    tol=F(1,2*10**decimals) if decimals else 0
    require(abs(F(row[k])-value)<=tol,f'{k} published {row[k]}, calculated {value}')


def present(flows,rate):
    # Horner evaluation, with the first element taken at the valuation date.
    value=F(0)
    for flow in reversed(flows):
        value=flow+value*F(100,100+rate)
    return value


def inputs():
    a,=read(INPUT/'assumptions.csv')
    source=tuple(int(a[k]) for k in 'outlay_usd horizon_years visit_usd capacity_per_year'.split())
    require(source==(20000,5,100,80),'unregistered course inputs')
    profiles={name:tuple(int(r['y'+str(y)]) for y in range(1,6))
              for (name,),r in index(read(INPUT/'profiles.csv'),['profile']).items()}
    require(profiles=={'full':(1,1,1,1,1),'short':(1,1,1,0,0),
                       'delayed':(0,0,1,1,1),'none':(0,0,0,0,0)},'profile definitions')
    return source,profiles


def verify_history(source,profiles,prior,ledger,pilot):
    launch,horizon,unit,cap=source
    old=index(prior,KEYS)
    books=index(ledger,KEYS+['time'])
    small=index(pilot,['setting'])
    require((len(old),len(books),len(small))==(216,1512,36),'incomplete controls')
    checks=[]
    for name,d,p,c,lag in product(profiles,(0,5,10),CONVERT,(0,1000,2000),LAGS):
        key=tuple(map(str,(name,d,p,c,lag)))
        require(key in old,'missing historical key')
        years=profiles[name]
        outlay=[launch]+[0]*6
        credit=[0]*7
        for year,active in enumerate(years,1):
            if active:
                outlay[year-1]+=c
                credit[year+lag]+=F(unit*p,100)
        for t in range(7):
            r=books[key+(str(t),)]
            multiplier=F(100,100+d)**t
            compare_number(r,'expense_usd',outlay[t])
            compare_number(r,'receipt_unit',credit[t],8)
            compare_number(r,'expense_pv',outlay[t]*multiplier,8)
            compare_number(r,'receipt_pv_unit',credit[t]*multiplier,8)
            compare_number(r,'receipt_at_cap_usd',credit[t]*cap,8)
        cost=present(outlay,d)
        five=present(credit[:horizon+1],d)
        all_pv=present(credit,d)
        a,b=[-1 if not per else -(-cost//per) for per in [five,all_pv]]
        summary=dict(annual_needed=a,total_needed=-1 if a<0 else a*sum(years),
                     within_limit=int(0<=a<=cap),net_at_40_usd=40*five-cost,net_at_cap_usd=cap*five-cost)
        ref=old[key]
        for field,v in summary.items():
            compare_number(ref,field,v,2 if field.endswith('usd') else 0)
        compare_number(ref,'expense_pv_usd',cost,2)
        compare_number(ref,'receipt_per_annual_count_usd',five,6)
        compare_number(ref,'after_cutoff_pv_at_cap_usd',(all_pv-five)*cap,2)
        compare_number(ref,'all_receipts_needed',b)
        compare_number(ref,'all_receipts_feasible',int(0<=b<=cap))
        if c==lag==0:
            row=small[f'{name} rate {d}% cash {p}%',]
            for field,v in summary.items():
                compare_number(row,field,v,2 if field.endswith('usd') else 0)
        checks.append(dict(zip(KEYS,key),threshold_y5=a,threshold_all=b,
                           cap_pv_y5_usd=money(cap*five-cost),ledger_times=7,
                           pilot_compared=int(c==lag==0)))
    return checks


def assumptions(n,b,p,lag):
    require(all(type(k) is int for k in (n,b,p,lag)) and n in COUNTS and
            0<=b<=80 and p in CONVERT and lag in LAGS,'outside registered domain')


def increments(source,n,b,p,lag):
    assumptions(n,b,p,lag)
    launch,horizon,unit,cap=source
    price=unit*p//100
    require(cap==80 and horizon==5 and unit*p%100==0,'unsupported unit')
    # Parallel branch ledgers. Budget year y includes fee at y−1 and credit at y.
    annual=[]
    start=[-launch]+[0]*6
    stop=start[:]
    today=[0]*4
    alternative=[0]*4
    for year in range(1,7):
        earned=year-lag
        fixed_price=price if 1<=earned<=5 else 0
        extend_in=fixed_price*n
        stop_in=fixed_price*(n if earned<=3 else b)
        extend_fee=COST if year<=5 else 0
        stop_fee=COST if year<=3 else 0
        start[year-1]-=extend_fee
        stop[year-1]-=stop_fee
        start[year]+=extend_in
        stop[year]+=stop_in
        if year<=3:
            continue
        today[year-4]-=extend_fee
        today[year-3]+=extend_in
        alternative[year-3]+=stop_in
        prior_credit=extend_in if earned==3 else 0
        require(prior_credit==0 or prior_credit==stop_in,'common receivable')
        annual.append(dict(report_year=year,fee_time=year-1 if extend_fee else '',
                           service_year=earned if 1<=earned<=5 else '',
                           common_credit_usd=prior_credit,renew_fee_usd=extend_fee,stop_fee_usd=stop_fee,
                           renew_credit_usd=extend_in,stop_credit_usd=stop_in,
                           renew_net_spend_usd=extend_fee-extend_in,stop_net_spend_usd=stop_fee-stop_in,
                           budget_delta_usd=extend_fee-extend_in-stop_fee+stop_in))
    value=present(today,5)-present(alternative,5)
    five=present(today[:-1],5)-present(alternative[:-1],5)
    for cutoff,q in [(6,value),(5,five)]:
        require(q==(present(start[:cutoff+1],5)-present(stop[:cutoff+1],5))*F(105,100)**3,'inception bridge')
    require(sum(r['budget_delta_usd'] for r in annual)==sum(alternative)-sum(today),'undiscounted balance')
    return annual,value,dict(added_units=2*(n-b),
             inception_five_renew_usd=money(present(start[:6],5)),
             inception_five_stop_usd=money(present(stop[:6],5)),
             renew_remaining_pv_usd=money(present(today,5)),stop_remaining_pv_usd=money(present(alternative,5)),
             net_to_y5_usd=money(five),net_to_y6_usd=money(value),
             value_num=value.numerator,value_den=value.denominator,
             budget_y4_usd=annual[0]['budget_delta_usd'],budget_y5_usd=annual[1]['budget_delta_usd'],
             budget_y6_usd=annual[2]['budget_delta_usd'],
             budget_total_usd=sum(r['budget_delta_usd'] for r in annual))


def account(annual,prior,order):
    require(prior in OWNERS and order in ORDERS,'account terms')
    require([r['report_year'] for r in annual]==[4,5,6],'incomplete budget')
    entries=[]
    for r in annual:
        y=r['report_year']
        if y<=5:
            entries.append((y-1,'fee',y,-r['renew_fee_usd'],0))
        held=r['common_credit_usd'] if prior=='parent' else 0
        entries.append((y,'credit',r['service_year'],r['renew_credit_usd']-held,held))
    first='credit' if order=='receipt_first' else 'fee'
    entries.sort(key=lambda x:(x[0],x[1]!=first))
    net=required=0
    transactions=[]
    for j,(t,kind,y,amount,other) in enumerate(entries,1):
        net+=amount
        required=max(required,-net)
        transactions.append(dict(sequence=j,time=t,kind=kind,service_year=y,
                                 account_change_usd=amount,parent_retained_usd=other,
                                 balance_at_2000_usd=CAPITAL+net,opening_required_so_far_usd=required))
    require(net+sum(r['parent_retained_usd'] for r in transactions)==
            -sum(r['renew_net_spend_usd'] for r in annual),'unbalanced receipt')
    return required,transactions


def frontier(flags,cap):
    admissible=[i for i,v in enumerate(flags) if v]
    bound=max(admissible,default=-1)
    require(len(flags)==cap+1 and admissible==list(range(bound+1)),'nonmonotone screen')
    return bound


def evaluate():
    freeze()
    source,profiles=inputs()
    history=verify_history(source,profiles,read(EARLY/'VC-05.csv'),read(EARLY/'discounted_ledger.csv'),
                           read(CONTRACT/'results/VC-05.csv'))
    decisions=[]
    budgets=[]
    transactions=[]
    bounds=[]
    for n,p,lag in product(COUNTS,CONVERT,LAGS):
        pool=[increments(source,n,b,p,lag) for b in range(source[3]+1)]
        params=dict(renew_units=n,conversion_pct=p,lag_years=lag)
        for b in STOPS:
            budgets.extend(dict(**params,stop_units=b,**r) for r in pool[b][0])
        for prior,order in product(OWNERS,ORDERS):
            key=dict(**params,prior=prior,order=order)
            opening,events=account(pool[0][0],prior,order)
            transactions.extend(dict(**key,**e) for e in events)
            funded=opening<=CAPITAL
            for b in STOPS:
                annual,q,ledger=pool[b]
                require(account(annual,prior,order)==(opening,events),'stop outcome entered actual wallet')
                peak=max(r['budget_delta_usd'] for r in annual)
                flags={}
                for limit in LIMITS:
                    flags['within_'+str(limit)]=int(peak<=limit)
                    flags['screen_'+str(limit)]=int(funded and q>0 and peak<=limit)
                decisions.append(dict(**key,stop_units=b,**ledger,opening_required_usd=opening,
                                      extra_funding_usd=max(0,opening-CAPITAL),cash_ready=int(funded),
                                      positive_value=int(q>0),**flags))
            for limit in LIMITS:
                passes=[max(r['budget_delta_usd'] for r in a)<=limit for a,_,_ in pool]
                values=[q>0 for _,q,_ in pool]
                both=[funded and i and j for i,j in zip(passes,values)]
                v,b,k=[frontier(flags,source[3]) for flags in (values,passes,both)]
                bounds.append(dict(**key,annual_limit_usd=limit,opening_required_usd=opening,
                                cash_ready=int(funded),max_stop_value=v,max_stop_budget=b,max_stop_joint=k,
                                first_failed_stop=k+1 if k<source[3] else '',
                                pv_last_pass_usd=money(pool[k][1]) if k>=0 else '',
                                pv_first_fail_usd=money(pool[k+1][1]) if k<source[3] else ''))
    return dict(decisions=decisions,budgets=budgets,transactions=transactions,bounds=bounds,controls=history)


def build(dest):
    outputs=evaluate()
    dest.mkdir(exist_ok=True)
    for name,table in outputs.items():
        with (dest/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=table[0].keys(),lineterminator='\n')
            writer.writeheader()
            writer.writerows(table)
    return {k:len(t) for k,t in outputs.items()}


if __name__=='__main__':
    print(build(ROOT/'results'))
