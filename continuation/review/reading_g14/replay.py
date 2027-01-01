"""G14 and A04. Reconcile historical calendars before challenging the contract."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
DESIGN = ('source','destination','second','weeks','relief_h','transfer_train_h')
PRICE = ('price_usd','through_week','policy')
MONEY = ('hires','moves','recruitment_usd','training_usd','internal_h','agency_h','spend_usd')


def read(name):
    with (HERE/name).open(newline='') as f:
        return list(csv.DictReader(f))


def require(test, issue):
    if not test:
        raise ValueError(issue)


def fmt(x):
    return f'{float(x):.6f}'


def overlaps(x, dx, y, dy, obs, tolerance, scale=1):
    low, high = scale*(x-dx)/(y+dy), scale*(x+dx)/(y-dy)
    return fmt(low), fmt(high), int(max(low,obs-tolerance)<=min(high,obs+tolerance))


def lead():
    tables = []
    data = read('lead.csv')
    for r in data:
        cost, years, report = F(r['total_usd']), F(r['employment_years']), F(r['per_year_usd'])
        state = F(r['state_years'])
        left,right,ok = overlaps(cost,F(1,2),years,F(1,200),report,F(1,2))
        lower,upper,agrees = overlaps(state,F(1,200),years,F(1,200),F(r['text_state_pct']),F(1,2),100)
        tables.append(dict(arm=r['arm'], per_year=fmt(cost/years), reported=int(report),
            rounding_low=left, rounding_high=right, compatible=ok, state_pct=fmt(100*state/years),
            reported_pct=r['text_state_pct'], low_pct=lower, high_pct=upper, compatible_pct=agrees))
    c0,c1 = [F(r['total_usd']) for r in data]
    y0,y1 = [F(r['employment_years']) for r in data]
    p0,p1 = [F(r['turnover_input_usd']) for r in data]
    rate = c0/y0 - c1/y1
    order = [(c0-c1)/y for y in (y0,y1)]
    mean = sum(order)/2
    parts = [dict(order=label, total_cost_component=fmt(c), time_component=fmt(rate-c),
                  gap_per_year=fmt(rate), total_gap_usd=int(c0-c1), turnover_input_gap_usd=int(p0-p1))
             for label,c in zip(('cost_first','time_first','mean'), (*order,mean))]
    return dict(lead_rates=tables,decomposition=parts)


def exposure():
    data = read('../../../projects/HW-01/cohorts.csv')
    originals = read('../../../projects/HW-01/results.csv')
    cells = {(r['unit'],r['weekly_overtime']):(int(r['staff']),int(r['voluntary_exits_90d'])) for r in data}
    for band in ('0-4','5+'):
        cells['Pooled',band] = tuple(map(sum,zip(cells['North',band],cells['South',band])))
    require((len(cells),len(originals)) == (6,6),'cohort dimensions')
    def risk(rows,band):
        return sum(F(100*cells[u,band][1],cells[u,band][0]) for u in rows)/len(rows)
    for r in originals:
        unit,band=r['unit'], r['weekly_overtime']
        require(int(r['staff']) == cells[unit,band][0] and risk([unit],band)==F(r['exit_pct']),'unit exit risks')
        if unit=='Pooled':
            require(risk(['North','South'],band)==F(r['equal_mix_exit_pct']),'mix')
    def per_day(rows,band,day):
        rates = []
        for unit in rows:
            n,e = cells[unit,band]
            rates.append(F(e*1000,(n-e)*90+e*day))
        return sum(rates)/len(rates)
    rates = []
    for scope in ('North','South','Pooled','50:50'):
        rows = ['North','South'] if scope=='50:50' else [scope]
        low,high = [risk(rows,b) for b in ('0-4','5+')]
        smallest=per_day(rows,'5+',90)-per_day(rows,'0-4',1)
        largest=per_day(rows,'5+',1)-per_day(rows,'0-4',90)
        sign = 'positive' if smallest>0 else 'negative' if largest<0 else 'touches_or_spans_zero'
        rates.append(dict(population=scope,low_risk_pct=fmt(low),high_risk_pct=fmt(high),
            risk_gap_pp=fmt(high-low), minimum_per_1000_days=fmt(smallest),
            maximum_per_1000_days=fmt(largest),direction=sign))
    return rates


def date_book(key, posts, mode):
    """Sweep starts and completions, dropping filled positions before each week's demand."""
    source,dest,second,weeks,pool,train = key
    require(mode in ('baseline','stay','reuse','restart'),'policy')
    open_at=defaultdict(list)
    close_at=defaultdict(list)
    fees=Counter()
    for post,(first,reason,cost) in posts.items():
        if (mode!='baseline' and post==second) or (mode=='stay' and post==source):
            continue
        open_at[first].append(post)
        hire = first + weeks
        if post==dest and mode in ('reuse','restart'):
            hire=posts[source][0]
        if post==source and mode=='reuse':
            hire=posts[dest][0]+weeks
            cost=0
        fees[first]+=cost
        close_at[hire].append(post)
    active=[]
    events=[]
    for w in range(1, max(row[0] for row in posts.values())+weeks+1):
        for post in close_at[w]:
            active.remove(post)
        active.extend(open_at[w])
        moves=int(mode in ('reuse','restart') and w==posts[source][0])
        hires=len(close_at[w])-moves
        agency=''.join(active[pool//40:])
        relief=''.join(active[:pool//40])
        training=45*(40*hires + train*moves)
        pay=training+fees[w]+500*len(relief)+1200*len(agency)
        events.append(dict(policy=mode,week=w,internal_posts=relief,agency_posts=agency,
                           hires=hires,moves=moves,recruitment_usd=fees[w],training_usd=training,
                           internal_h=40*len(relief),agency_h=40*len(agency),spend_usd=pay))
    require(not active,'unfinished vacancies')
    return events


def reconcile():
    posts = {r['post']:(int(r['exit_week']),r['reason'],int(r['recruit_usd']))
             for r in read('../../growth/HW-03/inputs/openings.csv')}
    book={}
    for s,t,u,d,h,tr in product(posts,posts,posts,(6,12),(40,120),(0,40)):
        if (len({s,t,u})==3 and posts[s][1]==posts[u][1]=='voluntary'
                and posts[t][0]<posts[s][0]<posts[t][0]+d):
            key=(s,t,u,d,h,tr)
            for mode in ('baseline','stay','reuse','restart'):
                book[key,mode] = date_book(key,posts,mode)
    def identity(r):
        return tuple(r[k] if k in DESIGN[:3] else int(r[k]) for k in DESIGN)
    historical=read('../retention_overlap/results/calendar.csv')
    seen=set()
    for r in historical:
        k,mode,w=identity(r),r['policy'],int(r['week'])
        expected=book[k,mode][w-1]
        require(all(str(value)==r[name] for name,value in expected.items()),(k,mode,w))
        seen.add((k,mode,w))
    require(len(seen)==len(historical)==sum(map(len,book.values())),'weekly row count')
    previous=read('../retention_overlap/results/G14.csv')
    seen=set()
    for r in previous:
        k,mode,w,price=identity(r),r['policy'],int(r['through_week']),int(r['price_usd'])
        require(mode!='baseline' and w in (52,len(book[k,mode])) and price in (16000,24000),'pair')
        base=sum(x['spend_usd'] for x in book[k,'baseline'][:w])
        amounts={name:sum(x[name] for x in book[k,mode][:w]) for name in MONEY}
        gross=base-amounts['spend_usd']
        amounts.update(baseline_usd=base,gross_usd=gross,net_usd=gross-price,
                       covered=int(gross>=price),employer_exits_avoided=2,job_exits_avoided=1+int(mode=='stay'))
        require(all(int(r[field])==v for field,v in amounts.items()),(k,mode,w,price))
        seen.add((k,mode,w,price))
    require(len(seen)==len(previous)==3*len(book),'policy count')
    return book,previous


def exposure_summary(weeks, cap):
    agency = Counter(x['agency_h'] for x in weeks[:52])
    used=sum(h*c for h,c in agency.items())
    missing=sum(max(0,h-cap)*c for h,c in agency.items())
    return dict(peak_h=max(agency), relief_h=sum(r['internal_h'] for r in weeks[:52]),
                needed_h=used, served_h=used-missing, short_h=missing),agency


def idle(demand, floor):
    return sum(max(0,floor-h)*count for h,count in demand.items())


def contracts(book, previous):
    selected,limits,example = [],[],[]
    for r in previous:
        if r['through_week']!='52':
            continue
        key = tuple(r[k] if k in DESIGN[:3] else int(r[k]) for k in DESIGN)
        plan = r['policy']
        for cap in (40,80):
            pair={k:r[k] for k in DESIGN+PRICE}
            pair['cap_h']=cap
            b,baseline=exposure_summary(book[key,'baseline'],cap)
            p,policy=exposure_summary(book[key,plan],cap)
            hours={prefix+k:v for prefix,vals in (('base_',b),('plan_',p)) for k,v in vals.items()}
            eligible=b['short_h']==p['short_h']==0
            decisions=[]
            for floor in range(cap+1):
                values=dict(base_idle_h='',plan_idle_h='',base_paid_h='',plan_paid_h='',
                            base_usd='',plan_usd='',net_usd='',covers_price='')
                if eligible:
                    i,j=idle(baseline,floor),idle(policy,floor)
                    ref=int(r['baseline_usd']) + 30*i
                    out=int(r['spend_usd']) + 30*j
                    net=ref-out-int(r['price_usd'])
                    decisions.append(net>=0)
                    values=dict(base_idle_h=i,plan_idle_h=j,base_paid_h=i+b['served_h'],
                                plan_paid_h=j+p['served_h'],base_usd=ref,plan_usd=out,
                                net_usd=net,covers_price=int(net>=0))
                row=dict(**pair,minimum_h=floor,comparable=int(eligible),**hours,**values)
                if floor in (0,20,40,80):
                    selected.append(row)
                if key==('B','A','D',6,40,40) and r['price_usd']=='16000':
                    example.append(row)
            yes=[i for i,v in enumerate(decisions) if v]
            no=[i for i,v in enumerate(decisions) if not v]
            limits.append(dict(**pair,comparable=int(eligible),base_short_h=b['short_h'],
                plan_short_h=p['short_h'],floors_tested=len(decisions),
                first_shortfall_h=min(no,default=''),last_sufficient_h=max(yes,default=''),
                regained=int(bool(no and yes and min(no)<max(yes))) if eligible else ''))
    return dict(terms=selected,thresholds=limits,main=example)


def run(out):
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,path=line.split(maxsplit=1)
        require(sha256((HERE/path).read_bytes()).hexdigest()==digest,path)
    book,old = reconcile()
    tables = {**lead(),'exposure':exposure(),**contracts(book,old)}
    out.mkdir()
    print('Verified weeks',sum(map(len,book.values())),'policies',len(old))
    for name,rows in tables.items():
        with (out/(name+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
        print(name,len(rows))


if __name__=='__main__':
    run(HERE/(sys.argv[1] if len(sys.argv)==2 else 'fresh'))
