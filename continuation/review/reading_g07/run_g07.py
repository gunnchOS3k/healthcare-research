"""Two independent fictional budgets with an explicit sharing assumption. No real route or patient inputs."""
from collections import Counter,defaultdict
from fractions import Fraction as F
import csv,hashlib,sys
from itertools import combinations,product
from pathlib import Path
from math import ceil
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[1]
HIST=ROOT.parent/'population_capacity/results'
SITES=('Central','North','West')
M_FLOORS=(F(1,4),F(1,3),F(1,2))
P_FLOORS=(F(2,3),F(7,10),F(3,4),F(4,5))
def read(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))
def require(x,desc):
    if not x:
        raise ValueError(desc)

def inputs():
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        digest,path=line.split('  ',1)
        require(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path)
    routes={row['zone']:{k:int(v) for k,v in row.items() if k!='zone'}
            for row in read(BASE/'populations/SP-01/inputs/routes.csv')}
    days=defaultdict(list)
    for row in read(BASE/'populations/SP-02/inputs/schedule.csv'):
        items=days[int(row['day'])]
        require(len(items)+1==int(row['request']),row)
        items.append(int(row['nights']))
    require(len(routes)==12 and set(days)==set(range(1,121)),'dimensions')
    return routes,days

def minutes(row,site,delay):
    return row[site]+delay*(row['y']==0) if row[site] else 0

def old_routes(data):
    for r in read(BASE/'labs/SP-01/comparison.csv'):
        site,a,b=r['setting'].split('-')
        def best(k,s):
            return min(t for t in [minutes(data[k],s,int(a)),minutes(data[k],'alternate',int(a))] if t)
        n={z:v['requests'] for z,v in data.items()}
        p=[z for z in data if not data[z]['alternate']]
        expected=(max(best(k,site) for k in p),sum(n[k] for k in p if best(k,site)<=int(b)),
            sum(n[k] for k in p),round(sum(n[k]*best(k,site) for k in data)/sum(n.values()),5),
            sum(n[k] for k in data if best(k,site)>best(k,'Central')))
        require(tuple(float(v) for v in list(r.values())[1:])==expected,r['setting'])
    ledger=read(HIST/'zones.csv')
    earlier={}
    j=0
    for r in read(HIST/'SP-01.csv'):
        site=r['site']
        delta,limit,slots=[int(r[k]) for k in ('north_delay','limit_min','slots')]
        key=site,delta,limit,slots
        travel={z:minutes(v,site,delta) for z,v in data.items()}
        alt={z:minutes(v,'alternate',delta) for z,v in data.items()}
        prio={z for z in data if not alt[z]}
        covered={z for z in data if 0<alt[z]<=limit}
        pool=sorted((z for z in data if z not in covered and travel[z]<=limit),
                    key=lambda z:(z not in prio,travel[z],z))
        reach=prio.intersection(pool)
        assigned={z:0 for z in data}
        if r['rule']=='floor' and reach:
            # Increase an exact common share until the next possible step fails.
            points=sorted({F(i,n[z]) for z in reach for i in range(n[z]+1)})
            for x in points:
                need={z:ceil(n[z]*x) for z in reach}
                if sum(need.values())>slots:
                    break
                assigned.update(need)
        for z in pool:
            assigned[z]+=min(n[z]-assigned[z],slots-sum(assigned.values()))
        dist=cap=total=0
        if r['rule']=='nearest':
            earlier[key]=assigned.copy()
        for z,v in data.items():
            cell=ledger[j]
            j+=1
            via=n[z]*int(z in covered)
            left=n[z]-via-assigned[z]
            gap=left*int(travel[z]>limit)
            t=via*alt[z]+assigned[z]*travel[z]
            total+=t
            dist+=gap
            cap+=left-gap
            vals=[v['x'],v['y'],n[z],int(z in prio),travel[z],alt[z],via,assigned[z],gap,left-gap,t,assigned[z]-earlier[key][z]]
            require(list(cell.values())[:6]==list(r.values())[:5]+[z] and
                    list(map(int,list(cell.values())[6:]))==vals,(key,z))
        def pct(group):
            return round(100*float(min(F(assigned[z],n[z]) for z in group)),6) if group else ''
        extra=sum((assigned[z]-earlier[key][z])*travel[z] for z in data)
        expected=[sum(n[z] for z in prio),sum(n[z] for z in reach),sum(assigned[z] for z in prio),
            sum(assigned[z]>0 for z in prio),pct(reach),pct(prio),sum(assigned[z]*travel[z] for z in prio),
            sum(n.values()),sum(n[z] for z in covered),sum(assigned.values()),slots-sum(assigned.values()),
            dist,cap,total,extra,sum(max(0,assigned[z]-earlier[key][z]) for z in data)]
        require([float(v) if v else '' for v in list(r.values())[5:]]==expected,(key,r['rule']))
    require(j==len(ledger),'zones')
    return [('SP-01 route summaries',12),('one-site decisions',len(earlier)*2),('prior zones',j)]

def ledger(days,roster,closed):
    departures=[i for i in range(2,6) for _ in (1,2)]
    rows=[]
    for day in range(1,125):
        physical=16-closed*int(51<=day<=60)
        staffing=roster[min(day,120)-1]
        cap=min(physical,staffing)
        before=len(departures)
        departures=[d for d in departures if d>day]
        retained=len(departures)
        free=max(0,cap-retained)
        waiting=days.get(day,[])
        served=waiting[:free]
        departures.extend(day+s for s in served)
        rows.append([day,before-retained,retained,cap,16-cap,max(0,retained-cap),free,len(waiting),
                     len(served),len(waiting)-len(served),len(departures),staffing,physical,
                     max(0,staffing-max(12,physical))])
    require(not departures,'drain')
    return rows

def score(book,baseline):
    peak=book[40:80]
    s=lambda col:sum(row[col] for row in peak)
    change=[r[8]-b[8] for r,b in zip(book,baseline)]
    return dict(added_days=s(11)-480,blocked_extra=s(13),unavailable=s(4),above_peak=s(5),peak_free=s(6),
        peak_requests=s(7),peak_admitted=s(8),peak_unplaced=s(9),peak_gap_days=sum(r[9]>0 for r in peak),
        later_unplaced=sum(r[9] for r in book[80:120]),all_unplaced=sum(r[9] for r in book),
        above_all=sum(r[5] for r in book),regained=sum(max(v,0) for v in change),
        displaced=sum(max(-v,0) for v in change))

def rosters():
    plans={'base':[12]*120,'spread1':[12]*40+[13,14]*20+[12]*40,'spread2':[12]*40+[14,13]*20+[12]*40}
    for duration,added in product((10,20,30,40),(1,2,3)):
        for start in range(41,82-duration):
            label='start'+str(start) if (added,duration)==(3,20) else f'plus{added}_{duration}_{start}'
            plans[label]=[12+added*int(start<=day<start+duration) for day in range(1,121)]
    return plans

def season(days):
    old=read(BASE/'labs/SP-02/comparison.csv')
    for r in old:
        staffed,closed=map(int,r['setting'].split('-'))
        table=ledger(days,[staffed]*120,closed)
        v=score(table,table)
        require([v[k] for k in ('unavailable','above_peak','peak_free','peak_requests','peak_admitted',
                       'peak_unplaced','peak_gap_days','all_unplaced')]==[int(n) for n in list(r.values())[1:]],r)
    plans=rosters()
    prior=read(HIST/'SP-02.csv')
    day_rows=read(HIST/'inventory.csv')
    seen={(int(r['closed']),r['plan']) for r in prior}
    by_plan={}
    raw={}
    for closed in [0,6]:
        base=ledger(days,plans['base'],closed)
        for p,roster in plans.items():
            table=ledger(days,roster,closed)
            by_plan[closed,p]=score(table,base)
            if (closed,p) in seen:
                for row,b in zip(table,base):
                    raw[closed,p,row[0]]=row+[b[8],max(row[8]-b[8],0),max(b[8]-row[8],0)]
    for r in day_rows:
        key=int(r['closed']),r['plan'],int(r['day'])
        require(list(map(int,list(r.values())[2:]))==raw.pop(key),key)
    require(not raw,'day rows')
    rank=lambda v:(v['all_unplaced'],v['peak_unplaced'],v['above_all'])
    for r in prior:
        c,p=int(r['closed']),r['plan']
        v=by_plan[c,p]
        best=min(rank(by_plan[k]) for k in seen if k[0]==c and k[1]!='base')
        require(all(int(r[k])==v[k] for k in v) and int(r['preferred'])==int(p!='base' and rank(v)==best),r)
    return by_plan,[('SP-02 original calendars',len(old)),('prior peak plans',len(prior)),('prior days',len(day_rows))]

def maternal(data,limit,delay,count,setup,target,rule):
    n={z:v['requests'] for z,v in data.items() if v['alternate']==0}
    selections=[]
    for size in range(1,count+1):
        for sites in combinations(SITES,size):
            routes={z:min((minutes(data[z],s,delay),s) for s in sites) for z in n}
            reachable={z for z in n if routes[z][0]<=limit}
            ordered=sorted(reachable,key=lambda z:(routes[z][0],z))
            quota={z:0 for z in n}
            if rule=='each':
                if len(reachable)<len(n):
                    continue
                quota={z:ceil(target*k) for z,k in n.items()}
            else:
                left=ceil(target*sum(n.values()))
                for z in ordered:
                    quota[z]=min(left,n[z])
                    left-=quota[z]
                if left:
                    continue
            bought=Counter()
            for z in n:
                if quota[z]:
                    bought[routes[z][1]]+=quota[z]
            if len(bought)!=size:
                continue
            travel=sum(quota[z]*routes[z][0] for z in n)
            cost=sum(quota.values())+setup*(size-1)
            result=dict(sites='+'.join(sites),maternal_slots=sum(quota.values()),maternal_cost=cost,
                    priority_gap=sum(n.values())-sum(quota.values()),minimum_share=str(min(F(quota[z],n[z]) for z in n)),
                    travel=travel,allocation=' '.join(z+str(quota[z]) for z in n),
                    purchased=' '.join(k+str(bought[k]) for k in sites))
            selections.append(((cost,size,travel,sites),result))
    return min(selections,key=lambda x:x[0])[1] if selections else None

def choose_ped(peds,stress,target):
    candidates=[]
    for p in rosters():
        a,b=(peds[c,p] for c in [0,6])
        group=[a,b] if stress else [a]
        placed=min(g['peak_admitted'] for g in group)
        if placed<ceil(225*target):
            continue
        rank=(a['added_days'],-placed,max(g['all_unplaced'] for g in group),
              max(g['above_all'] for g in group),p)
        result=dict(roster=p,staffed_days=rank[0],normal_peak=a['peak_admitted'],closure_peak=b['peak_admitted'],
            closure_blocked=b['blocked_extra'],normal_later_missed=a['later_unplaced'],closure_later_missed=b['later_unplaced'],
            worst_all_missed=rank[2])
        candidates.append((rank,result))
    return min(candidates,key=lambda v:v[0])[1] if candidates else None

def build():
    routes,days=inputs()
    controls=old_routes(routes)
    peds,checks=season(days)
    controls=[dict(test=name,rows=n,differences=0) for name,n in controls+checks]
    selected={(stress,t):choose_ped(peds,stress,t) for stress,t in product([0,1],P_FLOORS)}
    menu=[dict(closed=c,roster=p,**vals) for (c,p),vals in peds.items()]
    central=[]
    stress_rows=[]
    mkeys='sites maternal_slots maternal_cost priority_gap minimum_share travel allocation purchased'.split()
    pkeys='roster staffed_days normal_peak closure_peak closure_blocked normal_later_missed closure_later_missed worst_all_missed'.split()
    for limit,delay,count,setup,m,policy in product([30,45,60],[0,20,21],[1,2],[0,4,8],M_FLOORS,['pooled','each']):
        mat=maternal(routes,limit,delay,count,setup,m,policy)
        for (stress,t),ped in selected.items():
            key=dict(limit=limit,delay=delay,max_sites=count,unit_floor=str(m),policy=policy,
                     require_closure=stress,peak_floor=str(t))
            for price in (F(1,2),F(1),F(2)):
                reason='+'.join(x for x,v in [('travel',mat),('roster',ped)] if not v)
                cost=margin=ceiling=''
                if not reason:
                    cost=F(mat['maternal_cost'])+price*ped['staffed_days']
                    margin=96-cost
                    ceiling=F(96-mat['maternal_cost'],ped['staffed_days']) if ped['staffed_days'] else 'unbounded'
                    reason='fits' if margin>=0 else 'budget'
                body=dict(status=reason,min_credits=str(cost),margin=str(margin),max_price=str(ceiling),
                     **(mat or dict.fromkeys(mkeys,'')),**(ped or dict.fromkeys(pkeys,'')))
                stress_rows.append(dict(**key,setup=setup,price=str(price),**body))
                if price==1 and setup==4:
                    central.append(dict(**key,**body))
    return dict(controls=controls,comparison=central,prices=stress_rows,calendars=menu)

def save(dest):
    data=build()
    dest.mkdir(parents=True,exist_ok=True)
    for name,rows in data.items():
        with (dest/(name+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    return {k:len(v) for k,v in data.items()}

if __name__=='__main__':
    print(save(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results'))
