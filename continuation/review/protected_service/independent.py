"""Different state space and exact price inequalities, no import of the solver."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from history import HERE,load,read,check

FIELDS=['budget','teach_h','floor','relief_h','loss_h']
VALUES=((500,800,1400,2200),(0,8,16,24),range(4),(0,12,20),(0,8))


def equal(row,**fields):
    for k,v in fields.items():
        check(row[k]==str(v),f'{row} differs at {k}, expected {v}')


def index(name,extra):
    data=read(HERE/'results'/(name+'.csv'))
    keys=FIELDS+extra
    result={tuple(int(row[k]) for k in keys):row for row in data}
    check(len(data)==len(result),'Duplicate keys in '+name)
    return result


def enumerate_weeks(budget,floor):
    # Explicit historical costs and hours, independently read against the original inputs.
    by_visit={}
    for c in range(floor,6):
        for b in range(floor,7):
            for a in range(floor,9):
                if 100*a+200*b+150*c>budget:
                    continue
                h=a+2*b+2*c+int(c>0)
                if h<=16:
                    by_visit[a+b+c]=min(h,by_visit.get(a+b+c,17))
    return by_visit


def reverse(calendar,scenario):
    budget,teach,floor,relief,loss=scenario
    offers=enumerate_weeks(budget,floor)
    # For each cumulative visit count retain maximum research only.
    # More prior blocks cannot reduce min(arrivals, prior + capacity).
    reachable={0:0}
    arrivals=0
    for w,h,forced,new in calendar:
        h+=relief-(loss if w%4==0 else 0)
        arrivals+=new
        slack=h-forced-teach
        if slack<0 or not offers or slack<min(offers.values()):
            reason='coverage' if h<forced else 'teaching' if slack<0 else 'district_budget' if not offers else 'district_time'
            return [],reason,w
        nxt={}
        for visits,needed in offers.items():
            cap=(slack-needed)//4
            if cap<0:
                continue
            for previous,done in reachable.items():
                key=previous+visits
                nxt[key]=max(nxt.get(key,-1),min(arrivals,done+cap))
        reachable=nxt
    # Free disposal of a research block preserves all service choices.
    return [max(v for v,n in reachable.items() if n>=k) for k in range(max(reachable.values())+1)],'ok',''


def certify(line,profile):
    efficient=singles=0
    for k,v in enumerate(profile):
        r=line[k]
        efficient_here=all(v>u for u in profile[k+1:])
        lo=F(r['price_min'])
        hi=None if r['price_max']=='unbounded' else F(r['price_max'])
        lower_slack=[(v-u)*lo.denominator+(k-j)*lo.numerator for j,u in enumerate(profile[:k])]
        check(lo>=0 and all(d>=0 for d in lower_slack) and (lo==0 or min(lower_slack)==0),'Lower witness')
        if k+1==len(profile):
            check(hi is None,'Missing infinity')
        else:
            check(hi is not None and min((v-u)*hi.denominator+(k-j)*hi.numerator
                  for j,u in enumerate(profile) if j>k)==0, 'Upper witness')
        supported=hi is None or lo<=hi
        if supported:
            check(all(v+lo*k>=u+lo*j for j,u in enumerate(profile)),'Dominating weight challenger')
        equal(r,feasible=1,visits=v,efficient=int(efficient_here),weighted=int(supported))
        efficient+=int(efficient_here)
        singles+=int(efficient_here and lo==hi)
    for r in line[len(profile):]:
        equal(r,feasible=0,visits='',efficient='',weighted='',price_min='',price_max='')
    return efficient,singles


def witness(state,calendar,weeks,decision,visits,blocks):
    budget,t,floor,relief,loss=state
    count=issued=done=cost=age=0
    for w,paid,forced,new in calendar:
        r=weeks[w-1]
        a,b,c,n=map(int,(r['A'],r['B'],r['C'],r['research_blocks']))
        price=100*a+200*b+150*c
        hours=a+2*b+2*c+int(c!=0)
        paid+=relief-loss*(w%4==0)
        residual=paid-forced-t-hours-4*n
        issued+=new
        done+=n
        count+=a+b+c
        age+=issued-done
        cost+=price
        check(floor<=min(a,b,c) and a<=8 and b<=6 and c<=5 and 0<=hours<=16 and
              price<=budget and n>=0 and done<=issued and residual>=0,'Ledger inconsistency')
        equal(r,paid_h=paid,coverage_h=forced,research_in=new,backlog=issued-done,visits=a+b+c,
              visit_h=hours,visit_usd=price,slack_h=residual)
    check(count==visits and done==blocks,'Quarter discrepancy')
    equal(decision,visit_usd=cost,backlog_sum=age)


def verify(calendar):
    frontier=index('frontier',['blocks'])
    grid=index('grid',['target'])
    plans=index('weeks',['target','week'])
    compact=index('service',['target'])
    states=list(product(*VALUES))
    profiles={s:reverse(calendar,s) for s in states}
    efficient=single=feasible=decisions=rows=mini=0
    for state,(vs,why,w) in profiles.items():
        a,b=certify([frontier[(*state,k)] for k in range(65)],vs)
        efficient+=a
        single+=b
        feasible+=len(vs)
        budget,t,f,relief,loss=state
        no_teach=profiles[budget,0,f,relief,loss][0]
        for target in (0,32,64):
            key=(*state,target)
            r=grid[key]
            if budget==1400 and t<=16 and f<=2 and relief>0:
                equal(compact[key],**{k:r[k] for k in compact[key]})
                mini+=1
            equal(r,relief_usd=relief*585,max_blocks=len(vs)-1 if vs else '',first_week=w)
            if target>=len(vs):
                equal(r,feasible=0,failure='research' if vs else why,visits='',blocks='',loss_teach='',
                      loss_research='',loss_both='',research_first_loss='',teaching_second_loss='',
                      visit_usd='',backlog_sum='')
                continue
            decisions+=1
            best,k=max((v,k) for k,v in enumerate(vs) if k>=target)
            equal(r,feasible=1,failure='ok',visits=best,blocks=k,loss_teach=no_teach[0]-vs[0],
                  loss_research=vs[0]-best,loss_both=no_teach[0]-best,
                  research_first_loss=no_teach[0]-no_teach[target],teaching_second_loss=no_teach[target]-best)
            ledger=[plans[(*key,w)] for w in range(1,14)]
            witness(state,calendar,ledger,r,best,k)
            rows+=len(ledger)
    check(len(plans)==rows and len(compact)==mini and len(frontier)==65*len(states) and
          len(grid)==3*len(states),'Incomplete verification')
    return len(frontier),feasible,efficient,single,len(grid),decisions,rows


if __name__=='__main__':
    _,calendar=load()
    print('Exact targets, feasible, efficient, unique supporting weight, decisions, feasible decisions, weekly rows')
    print(verify(calendar))
