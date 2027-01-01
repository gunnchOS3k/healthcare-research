"""Independent sensitivity exercises. Python 3.9+ stdlib. No network."""
import argparse
import csv
import hashlib
import math
from itertools import combinations,product
from pathlib import Path

HERE=Path(__file__).resolve().parent
PROJECTS=HERE.parents[2]/'projects'


def read(filename):
    with filename.open() as f:
        return list(csv.DictReader(f))


def put(out,key,header,rows):
    with (out/(key+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def screen(trips,end,walk,delay,minutes):
    compatible=[]
    for t in trips:
        stop=int(t['stop_out'])+delay
        departure=int(t['mall_depart'])
        if departure>stop or walk<0 or minutes<=0:
            raise ValueError('Impossible timetable')
        finish=max(stop+walk,540)+minutes
        if finish<=end and any(int(r['stop_back'])>=finish+walk for r in trips):
            compatible.append(int(t['trip']))
    return compatible


def access(out):
    trips=read(HERE/'itinerary.csv')
    rates=[]
    for row in read(PROJECTS/'PH-01/households.csv'):
        n,m,x,y=[int(row['B08201_'+k]) for k in ('E001','M001','E002','M002')]
        rates.append([row['NAME'],n,m,x,y,round(100*x/n,6)])
    put(out,'areas','geography households moe no_vehicle moe_no_vehicle no_vehicle_pct',rates)
    results=[]
    for (day,end),walk,lag,duration in product((('Tue',840),('Wed',1020)),(5,15,30),(0,30),(120,180)):
        windows=screen(trips,end,walk,lag,duration)
        label=f'{day} walk {walk} delay {lag} visit {duration}'
        results.append([label,len(windows),0,*[int(k in windows) for k in range(1,5)]])
    put(out,'PH-01','setting compatible_departures verified_routes trip1 trip2 trip3 trip4',results)


def investment(out):
    t={r['GEO_ID']:r for r in read(PROJECTS/'CP-02/tracts.csv') if int(r['B08201_E001'])}
    def minutes(p,s):
        return 10+3.125*math.hypot(83*(float(p['lon'])-float(s['lon'])),111*(float(p['lat'])-float(s['lat'])))
    def tally(k):
        return sum(int(t[x]['B08201_E002']) for x in k)
    sites=read(PROJECTS/'CP-02/partners.csv')
    rows=[]
    best=[]
    for win,lim in product(('day','evening'),(20,30,45)):
        opened=[r for r in sites if r[win]=='1']
        catch={s['id']:{k for k,p in t.items() if minutes(p,s)<=lim} for s in opened}
        base=set().union(*(catch[s['id']] for s in opened if s['role']=='existing'))
        cost={s['id']:int(s['cost_usd']) for s in opened if s['role']=='option'}
        def net(keys):
            return tally(set().union(*(catch[k] for k in keys))-base)
        offers=[]
        for n in range(len(cost)+1):
            for keys in combinations(sorted(cost),n):
                paid=sum(cost[k] for k in keys)
                if paid>90000:
                    continue
                expected=net(keys)
                worst=min((net(set(keys)-{k}) for k in keys),default=0)
                redundant=sum(net([k]) for k in keys)-expected
                label='+'.join(keys) or 'none'
                offers.append((expected,worst,paid,label,redundant))
                rows.append([f'{win} {lim} {label}',expected,worst,paid,redundant])
        for objective in ('nominal','outage'):
            def score(o):
                return (-o[int(objective=='outage')],-o[0],o[2],o[3])
            x,y,c,plan,d=min(offers,key=score)
            best.append([f'{win} {lim} {objective} {plan}',x,y,c,d])
    for key,records in [('CP-02',best),('offers',rows)]:
        put(out,key,'setting incremental worst_retained cost_usd redundant',records)


def staff(out):
    src=read(PROJECTS/'HW-01/cohorts.csv')
    rows=[]
    for low,high,bias in product((1,0.5,2),(1,0.5,2),(0,-5,5)):
        exits=[0,0]
        adjusted=[0,0]
        for r in src:
            i=int(r['weekly_overtime']=='5+')
            n=int(r['staff'])
            respondents=int(r['respondents'])
            p=max(0,min(1,int(r['reported_exhaustion'])/respondents+i*bias/100))
            odds_factor=(low,high)[i]
            q=p*odds_factor/(1-p+p*odds_factor)
            adjusted[i]+=50*(p*respondents+q*(n-respondents))/n
            exits[i]+=50*int(r['voluntary_exits_90d'])/n
        rows.append([f'low odds x{low} high x{high} shift {bias} pp',
                     *[round(x,6) for x in (adjusted[1]-adjusted[0],*adjusted,exits[1]-exits[0],*exits)]])
    put(out,'HW-01','setting exhaustion_gap_pp low_pct high_pct exit_gap_pp low_exit_pct high_exit_pct',rows)


def cycle(out):
    base=[r for r in read(PROJECTS/'HQ-05/weeks.csv') if r['phase']=='baseline']
    audit=read(PROJECTS/'HQ-05/audit.csv')
    def total(rows,f):
        return sum(int(r[f]) for r in rows)
    limit=total(base,'total_minutes')/total(base,'eligible')+1
    old=100*(total(audit,'complete')-total(audit,'invalid_complete'))/total(audit,'eligible')
    rows=[]
    truth=[]
    for miss in (0,2,4):
        cases=[]
        for i in range(1,121):
            complete=i%30!=0
            error=complete and i%13==0
            alarm=(error and (not miss or (i//13)%miss!=0)) or (complete and not error and i%10==0)
            valid=complete and (not error or alarm)
            cases.append((complete,error,alarm,valid))
            truth.append([miss,17+(i-1)//30,i,*[int(x) for x in cases[-1]]])
        for penalty in (2,6,12):
            n,e,f,v=map(sum,zip(*cases))
            false=sum(not b and c for _,b,c,_ in cases)
            time=13+f*penalty/120
            rows.append([("Detect all" if not miss else f"Miss every {miss}")+f", {penalty} min per alert",round(v*100/120,6),
                         round(v*100/120-old,6),f,false,n-v,round(time,6),int(time<=limit and v>=114)])
    put(out,'HQ-05','setting verified_pct gain_pp alerts false_alerts missed_errors minutes_per_form passes',rows)
    put(out,'truth','miss_interval week record complete error flagged verified',truth)


def cash(src,delta,collection,lag,downside,scale):
    # All calculations in cents. Half-cent rounding only required for collections.
    charges=[0]*25
    receipts=[0]*25
    visit=[0]*25
    for month,r in enumerate(src,1):
        count=int(r['visits'])+delta
        if count<0:
            raise ValueError('Negative service use')
        charges[month]=600000+7500*count
        visit[month+1]=140*count*collection
        linked=14*int(r['members'])*(104 if int(r['process_pct'])>=90 else 96)
        receipts[month+3]=(linked*collection+50)//100
    diff=sum(int(r['members'])*1000-int(r['outside_dollars'])*scale for r in src)
    adj=diff*(50 if diff>0 else downside)//100
    receipts[12+lag]+=adj
    def path(flow):
        balance=3000000
        history=[]
        for m in range(1,25):
            balance+=flow[m]-charges[m]
            history.append(balance)
        if balance!=3000000+sum(flow)-sum(charges):
            raise ValueError('Ledger mismatch')
        return [(balance-3000000)/100,min(history)/100,history[15]/100]
    return [*path(receipts),*path(visit),adj/100]


def payment(out):
    src=read(PROJECTS/'VC-01/months.csv')
    rows=[]
    for args in product((0,-20,20),(100,90,0),(4,12),(50,0,100),(100,120,200)):
        key='visits {:+d} pay {}% lag {} downside {}% outside {}%'.format(*args)
        rows.append([key,*cash(src,*args)])
    put(out,'VC-01','setting linked_net_usd linked_low_usd linked_m16_usd visit_net_usd visit_low_usd visit_m16_usd settlement_usd',rows)


def run(out):
    for rec in (HERE/'freeze.txt').read_text().splitlines()[1:]:
        digest,relative=rec.split()
        if hashlib.sha256((HERE/relative).read_bytes()).hexdigest()!=digest:
            raise ValueError('Reconcile changed input '+relative)
    out.mkdir(parents=True,exist_ok=True)
    for study in (access,investment,staff,cycle,payment):
        study(out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'results')
    run(p.parse_args().output)
