"""Run from any directory. Write only generated CSVs."""
from pathlib import Path
import csv,json,itertools,sys,math
base=Path(__file__).resolve().parent
def read(p):return json.loads((base/p).read_text())
def option(n,rate,cost,fee,training,wage,hours,pool,first,steady,lag,down,conversion,cap,limit):
    if not (isinstance(n,int) and n>0 and 0<=lag<=12 and all(0<=x<=1 for x in (first,steady,down,conversion)) and
            all(math.isfinite(x) and x>=0 for x in (cost,fee,training,wage,hours,pool,cap,limit,rate))):raise ValueError('Contract out of bounds')
    balance=-cost
    pays=0
    flow=[]
    for t in range(1,n+1):
        gross=hours*(first*(1-lag/12) if t==1 else steady)*(1-down)
        avoided=min(pool,conversion*gross)
        net=wage*avoided-fee-(training if t==1 else 0)
        pv=net/(1+rate)**t
        balance+=pv
        if not pays and balance>=0:pays=t
        flow.append((t,gross,avoided,net,pv,balance))
    return balance,cost<=cap and fee+training<=limit,pays or 'none',flow

def board():
    d=read('HF-01/inputs.json')
    for a,b,lag,down,c,cap,limit in itertools.product([.2,.3,.5],[.65,.8],[0,6],[0,.1],[0,.35,.55,.75],[70000,90000],[30000,35000]):
        r=dict(initial=a,steady=b,months=lag,downtime=down,conversion=c,capital=cap,annual=limit)
        allowed={'manual':0}
        for key in ['subscribe','purchase']:
            t=d['options'][key]
            p=option(5,d['discount_rate'],t['capital'],t['annual_fee'],t['training'],d['overtime_cost_per_hour'],
                d['annual_coordination_tasks']*d['minutes_released_per_task']/60,d['annual_overtime_hours'],
                *( (a,b,lag,down) if key=='purchase' else (.5,.8,0,0) ),c,cap,limit)
            r[key+'_usd']=round(p[0],2);r[key+'_permitted']=int(p[1])
            if p[1]:allowed[key]=r[key+'_usd']
        yield dict(r,choice=max(allowed,key=allowed.get))

def scheduling():
    d=read('HF-02/terms.json')
    annuity=sum((1+d['rate'])**(-i) for i in range(1,d['years']+1))
    cut=(d['startup_usd']+d['training_usd']/(1+d['rate'])+annuity*d['annual_fee_usd'])/d['wage_usd']/annuity
    for a,lag,down,c,pool in itertools.product([.25,.5,.8],[0,6,12],[0,.1],[0,.25,.55,1],[250,d['paid_overtime_hours']]):
        def calc(x):
            return option(d['years'],d['rate'],d['startup_usd'],d['annual_fee_usd'],d['training_usd'],d['wage_usd'],
                          d['yearly_released_hours'],pool,a,a,lag,down,x,d['capital_limit_usd'],d['operating_limit_usd'])
        end,legal,pays,ledger=calc(c)
        cutoff='unreachable'
        if calc(1)[0]>=0:
            lo,hi=0,1
            for i in range(40):
                mid=(lo+hi)/2
                if calc(mid)[0]<0:lo=mid
                else:hi=mid
            cutoff=f'{hi:.10f}'
        yield dict(uptake=a,months=lag,downtime=down,conversion=c,overtime_h=pool,npv_usd=round(end,2),
            released_h=round(sum(f[1] for f in ledger),3),avoided_h=round(sum(f[2] for f in ledger),3),
            annual_equiv_h=round(cut,3),threshold=cutoff,payback_year=pays,permitted=int(legal),
            decision='invest' if end>0 and legal else 'retain'),ledger
def save(loc,rows):
    with loc.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main(out):
    out.mkdir(exist_ok=True,parents=True)
    save(out/'HF-01.csv',list(board()))
    cases=list(scheduling())
    save(out/'HF-02.csv',[k for k,_ in cases])
    save(out/'cash.csv',[dict(case_id=i,year=t,released_h=round(h,4),paid_h=round(u,4),net_usd=round(v,2),pv_usd=round(p,2),balance_usd=round(z,2)) for i,(_,ledger) in enumerate(cases,1) for t,h,u,v,p,z in ledger])
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else base/'results')
