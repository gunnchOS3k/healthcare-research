"""No person records. Work only with integer constraints and independent cost events."""
from pathlib import Path
from fractions import Fraction as F
import csv,sys,itertools
D=Path(__file__).resolve().parent;C=D.parents[1]
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def save(out,file,head,data):
    with (out/(file+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split());w.writerows(data)
def counts(n,e,r,y):
    if not (0<=e<=n and 0<=y<=r<=n):raise ValueError('bad margins')
    return {k:(max(0,k+e-n),min(k,e)) for k in range(y,y+n-r+1)}
def merge(a,b):
    out={}
    for k,(lo,hi) in a.items():
        for j,(m,p) in b.items():
            u,v=out.get(k+j,(lo+m,hi+p))
            out[k+j]=(min(lo+m,u),max(hi+p,v))
    return out
def gap(n,e,k,t):
    if k<=0 or k>=n:raise ValueError('empty comparison')
    return 100*(F(t,k)-F(e-t,n-k))
def survey(out):
    cohorts=read(C.parent/'projects/HW-01/cohorts.csv')
    pool={0:(0,0)};N=E=0;lst=[];stats=[];raw=[]
    num=lambda x:f'{float(x):.6f}'
    def inspect(name,n,e,possible):
        records=[]
        for k,(low,high) in sorted(possible.items()):
            u,v=gap(n,e,k,low),gap(n,e,k,high)
            raw.append([name,n,e,k,low,high,num(u),num(v)])
            records.extend([(u,k,low),(v,k,high)])
        a,b=min(records),max(records)
        stats.append([name,num(a[0]),num(b[0]),*a[1:],*b[1:]])
        return a[0],b[0]
    for r in cohorts:
        n,e,b,y=(int(r[f]) for f in ['staff','voluntary_exits_90d','respondents','reported_exhaustion'])
        s=counts(n,e,b,y);pool=merge(pool,s);N+=n;E+=e
        lst.append(inspect(r['unit']+' '+r['weekly_overtime'],n,e,s))
    inspect('all staff',N,E,pool)
    stats.append(['equal stratum weights',*(num(sum(x)/len(x)) for x in zip(*lst)),'','','',''])
    save(out,'margins','stratum staff exits affirmative min_joint max_joint lower_pp upper_pp',raw)
    save(out,'bounds','stratum lower_pp upper_pp low_affirmative low_joint high_affirmative high_joint',stats)
def posts():
    return {r['post']:(int(r['exit_week']),r['reason'],int(r['recruit_usd'])) for r in read(C/'growth/HW-03/inputs/openings.csv')}
def cumulative(positions,omit,duration,capacity,train,horizon):
    # Sum costs from service interval endpoints. Opening week included, hire week excluded.
    changes=[0]*(horizon+1);costs=changes.copy()
    for key,(start,_,cost) in positions.items():
        if key in omit or start>horizon:continue
        costs[start]+=cost;changes[start]+=1
        if start+duration<=horizon:
            changes[start+duration]-=1;costs[start+duration]+=45*train
    spells=0
    for j in range(1,horizon+1):
        spells+=changes[j]
        # Base vacancy premium for all hours, plus incremental agency premium for overflow.
        costs[j]+=spells*500+max(0,spells-capacity//40)*700
    return list(itertools.accumulate(costs))
def staffing(out):
    p=posts();old={r['setting']:r for r in read(C/'growth/results/HW-03.csv')}
    audit=[];pairs=[];trace=[]
    for dur,pool,hours in itertools.product([6,12],[40,120],[0,40]):
        end=max(z[0] for z in p.values())+dur
        sets=[''.join(g) for n in range(len(p)+1) for g in itertools.combinations(sorted(p),n)]
        costs={s:cumulative(p,s,dur,pool,hours,end) for s in sets}
        def saved(s,t):return costs[''][t]-costs[s][t]
        for t,scope,cost in itertools.product([52,end],['voluntary','all'],[16000,24000]):
            ok=[s for s in sets if scope=='all' or all(p[k][1]=='voluntary' for k in s)]
            group={n:[saved(s,t) for s in ok if len(s)==n] for n in range(max(map(len,ok))+1)}
            key='-'.join(map(str,[dur,pool,hours,'year' if t==52 else 'full',scope,cost]))
            steps=[next((n for n,vals in group.items() if fn(vals)>=cost),-1) for fn in [max,min]]
            v=[costs[''][t],*steps,min(group[2])-cost,max(group[2])-cost]
            assert v==[int(old[key][j]) for j in ['total_usd','possible_count','all_count','two_low_usd','two_high_usd']],key
            audit.append([key,*v])
            if (dur,pool,hours,t,scope)!=(6,40,40,end,'voluntary'):continue
            for s in ok:
                if len(s)!=2:continue
                path=[saved(s,j)-cost for j in range(end+1)]
                solo=lambda j:sum(saved(k,j) for k in s)-saved(s,j)
                first=next((j for j,net in enumerate(path) if net>=0),'unrecovered')
                assert all(u<=v for u,v in zip(path,path[1:]))
                pairs.append([s,cost,path[52],path[-1],first,solo(52),solo(end)])
                trace.extend([s,cost,j,path[j],solo(j)] for j in range(end+1))
    assert set(r[0] for r in audit)==set(old)
    save(out,'check','setting total_usd possible_count all_count two_low_usd two_high_usd',audit)
    save(out,'pairs','posts price_usd net52_usd net_final_usd first_week excess_sum52_usd excess_sum_final_usd',pairs)
    save(out,'trace','posts price_usd week net_usd excess_sum_usd',trace)
def run(out):
    out.mkdir(exist_ok=True);survey(out);staffing(out)
if __name__=='__main__':run(Path(sys.argv[1]))
