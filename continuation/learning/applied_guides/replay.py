"""Instructor checks using only the extracted packet inputs and independent arithmetic."""
from fractions import Fraction as F
from itertools import product,permutations
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from hashlib import sha256
from math import ceil
import csv

ROOT=Path(__file__).resolve().parent


def read(path):
    with path.open(newline='',encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))


def outreach(base):
    areas=read(base/'PH-04/areas.csv')
    levels=range(5)
    values=[]
    for profile in product(levels,repeat=3):
        needs=[4*int(a['documented_need'])+k*int(a['unresolved']) for a,k in zip(areas,profile)]
        total=sum(int(a['residents']) for a in areas)
        q=[10*(F(int(a['residents']),total)+F(v,sum(needs))) for a,v in zip(areas,needs)]
        blocks=list(map(int,q))
        for i in sorted(range(3),key=lambda i:blocks[i]-q[i])[:20-sum(blocks)]:
            blocks[i]+=1
        values.append((len(set(profile))==1,2*blocks[1]))
    accepted=[]
    for recycle in (False,True):
        days={r['ticket']:int(r['reply_day'] or 999) for r in read(base/'CP-03/referrals.csv')}
        reservations=[k for k,v in days.items() if v>2][:4]
        free=4
        for key in reservations:
            if days[key]>3:
                days[key]=3
                free-=1
        if recycle:
            for key in [k for k,v in days.items() if v>3][:free]:
                days[key]=3
        accepted.append(sum(t<=5 for t in days.values()))
    tasks=read(base/'HE-05/tasks.csv')
    feasible=[]
    for flags in product([0,1],repeat=3):
        volume=sum(F(3,2)*int(row['compact_kB'])*k for k,row in zip(flags,tasks))
        if volume<=350 and 7*sum(flags)+8*volume/100<=35:
            feasible.append((flags[2],sum(flags)))
    return {'PH-04':(min(y for same,y in values if same),min(y for same,y in values)),
            'CP-03':tuple(accepted),'HE-05':(max(n for p,n in feasible),max(feasible)[1])}


def navigation(base):
    steps=read(base/'PH-05/steps.csv')
    def cost(order):
        left=set(range(4))
        value=0
        for i in order:
            modes=(('keyboard',),('reader',),('zoom',),('keyboard','zoom'))
            blocked=sum(any(steps[j][m]=='1' for j in left for m in mode) for mode in modes)
            value+=int(steps[i]['repair_h'])*blocked
            left.remove(i)
        return value
    labels=read(base/'PE-03/labels.csv')
    gaps=''.join(r['missing_arabic'] for r in labels)
    sessions=lambda ids:('0'+ids).count('01')
    controls=read(base/'PE-05/controls.csv')
    valid=set(int(t['step']) for t in controls if t['defect']=='None')
    available={'Thursday','Friday'}-{'Thursday'}
    choices=['Thursday','Friday']
    completion=[int(valid=={1,2,3} and any(x in available for x in choices[:1+retries])) for retries in (0,1)]
    return {'PH-05':(cost(range(4)),min(map(cost,permutations(range(4))))),
            'PE-03':(sessions(gaps),sessions(gaps[:1]+'0'+gaps[2:])),'PE-05':tuple(completion)}


def coordination(base):
    tasks=read(base/'SP-03/tasks.csv')
    def gaps(staff):
        missed=0
        for leg in set(t['transition'] for t in tasks):
            group=[r for r in tasks if r['transition']==leg]
            pending={}
            times={}
            for t in group:
                delay=int(t['delay'] or 999)
                ok=t['reply']=='yes' and bool(t['owner']) and '+' not in t['owner']
                key=int(t['task'][1:])
                times[key]=delay if ok else 999
                if t['backup_owner'] and times[key]>30:
                    pending[key]=(min(delay,30),int(t['backup_delay']))
            active=[]
            for minute in range(261):
                active=[v for v in active if v>minute]
                ready=sorted((release,key) for key,(release,_) in pending.items() if release<=minute<times[key])
                for _,key in ready[:staff-len(active)]:
                    end=minute+pending.pop(key)[1]
                    active.append(end)
                    times[key]=min(times[key],end)
            missed+=sum(times[int(t['task'][1:])]>int(t['due']) for t in group)
        return missed
    people=read(base/'SP-05/families.csv')
    windows=read(base/'SP-05/windows.csv')[1:]
    def works(r,slot,d):
        s=int(windows[slot]['start'])
        return int(r['first_arrival'])+d*(r['mode']=='bus')<=s<=int(r['caregiver_home_by'])-45-int(r['return_minutes'])
    plans=[]
    for seq in product(range(3),repeat=len(people)):
        if any(seq.count(i)>int(w['capacity']) for i,w in enumerate(windows)):
            continue
        chosen=[(r,i) for r,i in zip(people,seq) if i!=2]
        if all(works(r,i,0) for r,i in chosen):
            retain=[sum(works(r,i,d) for r,i in chosen) for d in (0,20,45)]
            plans.append((-len(chosen),-sum(r['mode']=='bus' for r,i in chosen),-min(retain),-sum(retain),seq,retain[-1]))
    gates=read(base/'EX-04/rubric.csv')
    files=read(base/'EX-04/files.csv')
    usable=[f for f in files if f['verified']=='yes' and any(g['gate']==f['gate'] and
            g['required_role']==f['role'] and (f['version']=='v2' or g['version_bound']=='no') for g in gates)]
    adverse=tuple(min(len({f['gate'] for f in usable if f[key]!=d}) for d in set(f[key] for f in files))
                  for key in ('record','stage'))
    return {'SP-03':(gaps(1),gaps(2)),'SP-05':(min(plans,key=lambda t:(t[:2],t[4]))[-1],min(plans)[-1]),'EX-04':adverse}


def policy(base):
    v=next(r for r in read(base/'GH-04/itineraries.csv') if r['id']=='v2')
    km=2*int(v['km_one_way'])
    lengths=tuple(max(sum(km for a in (0,d) if start<=a<=start+6) for start in range(d+1)) for d in (6,7))
    reviews=read(base/'HP-01/reviews.csv')
    counts=[]
    for version in (False,True):
        missing=0
        for r in reviews:
            fields=['channel_checked','treatment_checked']+(['promotion_reviewed'] if r['notice']=='offer' else [])
            missing+=sum(r[f]=='0' or (version and r['notice']=='offer' and f!='channel_checked') for f in fields)
        counts.append(missing)
    demand=[int(t['visits']) for t in read(base/'HP-04/demand.csv')]
    def fee(width):
        intervals=[demand[i:i+width] for i in range(0,6,width)]
        return F(max(ceil(F(100*(width*2400+12*sum(d)),sum(4*x//5 for x in d))) for d in intervals),100)
    return {'GH-04':lengths,'HP-01':tuple(counts),'HP-04':(fee(6),fee(3))}


def procurement(base):
    rows=read(base/'SC-02/orders.csv')
    def shortages(mobilization):
        receipts=Counter()
        stock=20
        misses=0
        for t in rows:
            day,n,due,shock=[int(v) for v in t.values()]
            if due:
                if shock:
                    receipts[day+7]+=due-35
                    receipts[day+mobilization]+=35
                else:
                    receipts[day]+=due
            stock+=receipts[day]-n
            misses+=stock<0
            stock=max(stock,0)
        return misses
    fleet=read(base/'SC-03/fleet.csv')
    price=sum(map(int,read(base/'SC-03/terms.csv')[0].values()))
    age_cost={int(t['age']):t for t in read(base/'SC-03/costs.csv')}
    def selected(extra):
        # Exact integer cost in units of 1/(21**5), tracked by yearly installation count.
        dp={(0,)*5:(0,())}
        for cart in fleet:
            costs=[]
            for at in range(6):
                age=int(cart['age'])
                value=0
                for year in range(1,6):
                    if at==year:
                        value+=price*(20**(year-1))*(21**(6-year))
                        age=0
                    t=age_cost[age]
                    age+=1
                    out=int(t['repairs_usd'])+60*(int(t['downtime_h'])+extra*(at==year))
                    if year==5:
                        out-=int(age_cost[age]['resale_usd'])
                    value+=out*(20**year)*(21**(5-year))
                costs.append(value)
            updated={}
            for counts,(v,prefix) in dp.items():
                for at,cost in enumerate(costs):
                    key=tuple(c+(at==i) for i,c in enumerate(counts,1))
                    if max(key)*price<=6000 and sum(key)*price<=18000:
                        choice=(v+cost,prefix+(at,))
                        updated[key]=min(choice,updated.get(key,choice))
            dp=updated
        return price*sum(v>0 for v in min(dp.values())[1])
    bids=read(base/'SC-04/bids.csv')
    c=[r for r in bids if r['vendor']=='C']
    price_score=F(100*min(int(r['unit_usd']) for r in bids),int(c[0]['unit_usd']))
    deliver=F(100*sum(int(r['on_time']) for r in c),sum(int(r['ordered']) for r in c))
    return {'SC-02':(shortages(3),shortages(7)),'SC-03':(selected(8),selected(24)),
            'SC-04':tuple(F(f'{float((price_score+w*deliver)/(1+w)):.6f}') for w in (1,2))}


def retention(base):
    staff={t['id']:t for t in read(base/'GH-05/workforce.csv')}
    def rates(key):
        r=staff[key]
        n,e,u=map(int,(r['start'],r['confirmed_exit'],r['unknown']))
        return [(i,F(n-e-u+i+j,n)) for i in range(e+1) for j in range(u+1)]
    upper=tuple(max(100*(v-w) for i,v in rates('s') for j,w in rates('x') if i+j<=k) for k in (9,10))
    tasks=read(base/'HE-01/tasks.csv')
    gaps=[(role,r['skill'],int(r['add_minutes']),r['lesson']==r['drill']=='0')
          for r in tasks for role in ('desk','analyst')
          if r[role]=='1' and (r['lesson']=='0' or r['drill']=='0')]
    incomplete=[]
    for shared in (False,True):
        scores=[]
        for use in product([0,1],repeat=len(gaps)):
            minutes=sum(need*f for (_,_,need,_),f in zip(gaps,use))
            exp=[n for (_,s,n,_),flag in zip(gaps,use) if flag and s=='export']
            if shared and len(exp)==2:
                minutes-=min(exp)
            if minutes<=30:
                by_role=Counter(role for (role,_,_,_),f in zip(gaps,use) if not f)
                exam=sum(only for (_,_,_,only),f in zip(gaps,use) if not f)
                scores.append((max(by_role.values(),default=0),sum(by_role.values()),exam))
        incomplete.append(min(scores)[1])
    return {'GH-05':upper,'HE-01':tuple(incomplete)}


def service(base):
    districts=read(base/'districts.csv')
    costs={}
    for combo in product(*(range(1,int(row['capacity'])+1) for row in districts)):
        money=sum(n*int(r['visit_usd']) for n,r in zip(combo,districts))
        hours=sum(n*int(r['staff_h'])+int(r['setup_h']) for n,r in zip(combo,districts))
        if money<=1400 and hours<=16:
            costs[sum(combo)]=min(hours,costs.get(sum(combo),17))
    # Hold service totals fixed to find the highest feasible cumulative block count.
    best={0:0}
    incoming=0
    for row in read(base/'quarter.csv'):
        incoming+=int(row['requested_blocks'])
        slack=int(row['paid_h'])+12-int(row['coverage_h'])-8
        nxt={}
        for a,b in best.items():
            for size,h in costs.items():
                if h<=slack:
                    nxt[a+size]=max(nxt.get(a+size,-1),min(incoming,b+(slack-h)//4))
        best=nxt
    return {'HF-05':tuple(max(a for a,n in best.items() if n>=r) for r in (32,64))}


def travel(base):
    times=read(base/'walkin/timetable.csv')
    tuesday=next(t for t in read(base/'walkin/windows.csv') if t['day']=='Tue')
    start,end=int(tuesday['open']),int(tuesday['close'])
    returns=sorted(int(t['stop_back']) for t in times)
    ready=[]
    for row in times:
        t=int(row['stop_out'])
        a,b=max(start,t+5),max(start,t+60)
        if a-t-5<=90 and b+180<=end:
            ready.append((a+120+5+10,b+180+30+10))
    def works(bounds,schedule,wait,fixed):
        low,high=bounds
        if fixed:
            return any(t-wait<=low<=high<=t for t in schedule)
        covered=low
        for t in schedule:
            if t-wait<=covered<=t:
                covered=t
                if covered>=high:
                    return True
        return False
    def limit(fixed):
        possible=[returns]+[sorted(returns+[k]) for k in range(returns[0],returns[-1]+1) if k%15==0 and k not in returns]
        return next(w for w in range(1441) if any(sum(works(bounds,s,w,fixed) for bounds in ready)>=2 for s in possible))
    v,d,c=[{r['GEO_ID']:r for r in read(base/'households'/(n+'.csv'))} for n in ('vehicle','device','cross')]
    aggregate=0
    for g,r in v.items():
        total=int(r['B08201_E001'])
        digital=total-int(d[g]['B28002_E004'])-int(c[g]['B28003_E003'])-int(c[g]['B28003_E005'])
        aggregate+=min(digital,int(r['B08201_E002']))
    if aggregate!=10137:
        raise ValueError('Tract reconciliation failed')
    return {'PH-01':(limit(True),limit(False))}


METHODS=dict(access_outreach=outreach,navigation_checks=navigation,care_coordination=coordination,
             policy_endpoints=policy,procurement=procurement,retention_training=retention,
             protected_service=service,travel_access=travel)


def evaluate(folder):
    name=folder+'.zip'
    hashes={k:h for h,k in (line.split() for line in (ROOT/'archives.sha256').read_text().splitlines())}
    if sha256((ROOT/name).read_bytes()).hexdigest()!=hashes[name]:
        raise ValueError('Unexpected packet')
    with TemporaryDirectory(dir=ROOT) as temporary,ZipFile(ROOT/name) as z:
        d=Path(temporary)
        if any(not (d/entry).resolve().is_relative_to(d) for entry in z.namelist()):
            raise ValueError('Archive path')
        z.extractall(d)
        replayed=METHODS[folder](d/'inputs')
    # Only now open the pre-existing instructor tables.
    keys=[r for r in read(ROOT/'comparison.csv') if r['folder']==folder]
    if set(replayed)!={r['project'] for r in keys}:
        raise ValueError('Coverage mismatch')
    for row in keys:
        source=ROOT.parents[1]/row['table']
        if sha256(source.read_bytes()).hexdigest()!=row['digest']:
            raise ValueError('Instructor source drift')
        data=read(source)
        expected=tuple(data[int(row[f'row_{side}'])-2][row['field']] for side in 'ab')
        if expected!=(row['value_a'],row['value_b']) or tuple(map(F,expected))!=replayed[row['project']]:
            raise ValueError((row['project'],expected,replayed[row['project']]))
    return len(keys)


if __name__=='__main__':
    for folder in METHODS:
        print(folder,evaluate(folder),'matched contrasts')
