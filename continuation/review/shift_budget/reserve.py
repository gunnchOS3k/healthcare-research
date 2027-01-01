from pathlib import Path
import csv,importlib.util,math,sys
from statistics import mean
D=Path(__file__).resolve().parent
P=D.parents[2]/'projects/EX-01'
def module(path):
    spec=importlib.util.spec_from_file_location('prior',path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m
e=module(P/'run.py')
other=module(D.parents[1]/'extensions/ops/run.py')
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def money(events,cfg):
    end=cfg['planned_end_min'];cost=0
    for role,key,stop in [('intake','desk','intake_end'),('reset','worker','ready'),('bay','bay','ready')]:
        for resource in sorted({r[key] for r in events}):
            out=max([end]+[r[stop] for r in events if r[key]==resource])
            cost+=1.5*cfg['roles'][role]['shift_usd']*(out-end)/end
    return cost
def threshold(costs,allow):
    if not 0<=allow<len(costs) or not all(v>=0 and math.isfinite(v) for v in costs):raise ValueError('cost')
    return math.ceil(sorted(costs,reverse=True)[allow])
def decide(plans,reserve,cap):
    if reserve<0:raise ValueError('reserve')
    return min((v for v in plans if v[0]<=reserve and v[1]<=cap),key=lambda v:(v[2],v[1],v[3]),default=None)
def run(out):
    cfg,days=e.load()
    assert set(days)=={(d,i) for d in ('usual','surge') for i in range(1,41)}
    ref={(r['demand'],int(r['reset_min']),r['plan'],int(r['day'])):r for r in read(P/'results/daily.csv') if r['model']=='linked'}
    assert len(ref)==960
    out.mkdir(exist_ok=True);audit=[];cuts=[];picks=[]
    for demand in ('usual','surge'):
        for width in cfg['reset_minutes']:
            vals={p:[] for p in e.PLANS}
            for p in vals:
                roster=e.roster(cfg,p)
                for i in range(1,41):
                    rows=days[demand,i]
                    events=e.simulate(rows,roster,width,'linked')
                    a=e.reconcile(events,roster,cfg,[z['visit'] for z in rows],width,'linked')
                    v=ref[demand,width,p,i]
                    assert abs(a['wait_min']-float(v['wait_min']))<=.00000051 and a['payroll_usd']==int(v['payroll_usd'])
                    assert a['visit_gap']==a['cost_gap_usd']==0 and a['visits']==int(v['visits'])
                    cost=money(events,cfg)
                    assert abs(cost-other.overtime(events,cfg))<1e-8
                    vals[p].append((cost,a['payroll_usd'],a['wait_min']))
                    audit.append((demand,width,p,i,len(rows),*vals[p][-1]))
            for cap_count in (0,1):
                plans=[]
                for p,z in vals.items():
                    c=threshold([r[0] for r in z[:20]],cap_count)
                    v=(c,z[0][1],mean(r[2] for r in z[:20]),p)
                    plans.append(v);cuts.append((demand,width,cap_count,*v))
                fixed={0,250,500,1000}
                for b in sorted(fixed|{max(0,v[0]-delta) for v in plans for delta in (0,1)}):
                    choice=decide(plans,b,cfg['payroll_cap_usd'])
                    r=(demand,width,cap_count,b,int(b in fixed))
                    if choice is None:picks.append((*r,'none','','','','','',''));continue
                    cost,pay,wait,p=choice
                    obs=vals[p][20:];count=sum(t[0]>b for t in obs)
                    picks.append((*r,p,pay,wait,mean(t[2] for t in obs),count,max(0,max(t[0] for t in obs)-b),int(count>cap_count)))
    for name,head,data in [('daily','demand reset plan day visits overtime scheduled wait',audit),('thresholds','demand reset allowed required scheduled wait plan',cuts),('decisions','demand reset allowed reserve fixed plan scheduled selection_wait later_wait later_excess_days largest_gap exceeds_allowance',picks)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(head.split())
            for r in data:w.writerow([f'{x:.8f}' if isinstance(x,float) else x for x in r])
if __name__=='__main__':run(Path(sys.argv[1]))
