"""Cash threshold under three expiration rules. Uses only fictional HF-02 terms."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product,combinations
from collections import Counter
from functools import lru_cache
from decimal import Decimal,localcontext
import csv,json,sys
D=Path(__file__).resolve().parent
FOLDER=D.parents[1]/'finance'
A=json.loads((FOLDER/'HF-02/terms.json').read_text(),parse_float=F)
R=1+A['rate'];WEIGHT=(1/R,1/R**2+1/R**3)
COST=A['startup_usd']+A['training_usd']/R+sum(WEIGHT)*A['annual_fee_usd']
MONTHS=tuple(combinations(range(1,13),4))
RULES={'annual':12,'quarter':3,'month':1}
def fixed(v,digits=2):
    if v is None:return 'unreachable'
    with localcontext() as c:
        c.prec=45
        return format(Decimal(v.numerator)/Decimal(v.denominator),'.'+str(digits)+'f')
def permitted(terms):
    return (terms['startup_usd']<=terms['capital_limit_usd'] and
        terms['annual_fee_usd']+terms['training_usd']<=terms['operating_limit_usd'])
def signature(rule,lag,high):
    if lag not in (0,6,12) or rule not in RULES or tuple(high)!=tuple(sorted(set(high))) or len(high)!=4 or not 1<=min(high)<=max(high)<=12:
        raise ValueError('calendar')
    width=RULES[rule]
    def year(start):
        return tuple(sorted((max(0,end-max(start,end-width)),width+3*sum(end-width<m<=end for m in high))
                   for end in range(width,13,width)))
    return year(lag),year(0)
@lru_cache(None)
def groups(rule,lag):
    sets={}
    for months in MONTHS:
        sets.setdefault(signature(rule,lag,months),[]).append(months)
    return sets
def segments(sig,uptake,down,pool):
    # For each block the gross discounted cash contribution is min(slope * x, cap).
    horizon=[]
    for weight,entries in zip(WEIGHT,sig):
        for (n,units),count in sorted(Counter(entries).items()):
            if n:
                scale=count*A['wage_usd']*weight
                horizon.append((scale*uptake*(1-down)*A['yearly_released_hours']*n/12,scale*pool*units/24))
    return tuple(horizon)
def value(path,x):
    if not 0<=x<=1:raise ValueError('conversion')
    return sum(min(s*x,c) for s,c in path)-COST
def crossing(path):
    # Each cap removes that window's slope at its own exact saturation point.
    stops=Counter()
    for slope,cap in path:
        if slope>0:stops[min(F(1),F(cap,slope))]+=slope
    a=sum(stops.values());left=F(0);needed=COST
    for right,loss in sorted(stops.items()):
        if a>0 and a*(right-left)>=needed:
            return left+needed/a
        needed-=a*(right-left);left=right;a-=loss
    return None
def annual_payback(u,lag,d,x,pool):
    pv=-A['startup_usd'];paid='none';gross=used=0
    for y in range(1,4):
        hours=A['yearly_released_hours']*u*(1-d)*(1-F(lag if y==1 else 0,12))
        offset=min(hours*x,pool)
        gross+=hours;used+=offset
        pv+=(A['wage_usd']*offset-A['annual_fee_usd']-A['training_usd']*(y==1))/R**y
        if pv>=0 and paid=='none':paid=str(y)
    return pv,paid,gross,used
def write(out,stem,headers,rows):
    with (out/(stem+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(headers.split());w.writerows(rows)
def fraction(x):return 'unreachable' if x is None else str(x)
def label(months):return 'M'+'-'.join(map(str,months))
def experiment(out):
    out.mkdir(exist_ok=True)
    with (FOLDER/'results/HF-02.csv').open() as f:
        source=list(csv.DictReader(f))
    refs={(F(v['uptake']),int(v['months']),F(v['downtime']),F(v['conversion']),int(v['overtime_h'])):v for v in source}
    assert len(source)==len(refs)==144 and A['years']==3
    decisions=[];controls=[];areas=[];bounds=[]
    for u,lag,d,pool in product(map(F,('0.25','0.50','0.80')),(0,6,12),(F(0),F('0.1')),(250,1000)):
        key=(fixed(u),lag,fixed(d),pool)
        for rule in RULES:
            paths=[]
            for sig,calendar in groups(rule,lag).items():
                path=segments(sig,u,d,pool)
                cut=crossing(path)
                if cut is not None:assert value(path,cut)==0
                paths.append((calendar,path,cut))
                areas.append([*key,rule,len(calendar),label(calendar[0]),fraction(cut),fixed(cut,10),fixed(value(path,F(1)))])
            reachable=[c for _,_,c in paths if c is not None]
            lo=min(reachable,default=None);hi=max(reachable) if len(reachable)==len(paths) else None
            bounds.append([*key,rule,fraction(lo),fraction(hi),fixed(lo,10),fixed(hi,10),sum(len(m) for m,_,c in paths if c is not None)])
            for x in (F(0),F('.25'),F('.55'),F(1)):
                values=[(value(path,x),ms) for ms,path,_ in paths]
                worst=min(y[0] for y in values);best=max(y[0] for y in values)
                witness=lambda n:label(min(ms[0] for v,ms in values if v==n))
                eligible=permitted(A)
                n=sum(len(ms) for v,ms in values if v>0 and eligible)
                status='all' if n==len(MONTHS) else 'some' if n else 'none'
                decisions.append([*key,fixed(x),rule,fixed(worst),fixed(best),n,status,witness(worst),witness(best),fixed(lo,10),fixed(hi,10),int(eligible)])
                if rule=='annual':
                    reference=refs[u,lag,d,x,pool]
                    v,paid,h,t=annual_payback(u,lag,d,x,pool)
                    assert v==worst==best and abs(v-F(reference['npv_usd']))<=F(1,200)
                    assert paid==reference['payback_year'] and h==F(reference['released_h']) and t==F(reference['avoided_h'])
                    assert int(eligible)==int(reference['permitted']) and reference['decision']==('invest' if n else 'retain')
                    assert lo==hi and ((lo is None and reference['threshold']=='unreachable') or
                        (lo is not None and abs(lo-F(reference['threshold']))<=F(1,10**10)))
                    controls.append([*key,fixed(x),fixed(v),fixed(lo,10),paid,int(eligible),reference['decision']])
    fields='uptake delay_months downtime paid_pool_h'
    write(out,'comparisons',fields+' conversion window lowest_usd highest_usd positive_calendars decision_coverage low_witness high_witness any_threshold every_threshold permitted',decisions)
    write(out,'thresholds',fields+' window any_exact every_exact any_rate every_rate attainable_calendars',bounds)
    write(out,'classes',fields+' window multiplicity first_calendar threshold_exact threshold_rate value_at_full_usd',areas)
    write(out,'controls',fields+' conversion value_usd break_even paid_year permitted decision',controls)
if __name__=='__main__':experiment(Path(sys.argv[1]))
