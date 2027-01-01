from reserve import D,read,inputs,engine,ward,save
from statistics import mean,stdev
from math import sqrt
import hashlib

def verify():
    for line in (D/'selection.txt').read_text().splitlines()[1:]:
        digest,file=line.split('  ')
        if hashlib.sha256((D/file).read_bytes()).hexdigest()!=digest:raise ValueError(file)

def histories(folder):
    verify()
    table=[]
    weeks,old,_,_=inputs()
    for q in range(320,448):
        for (w,*_) in weeks:
            arrivals=engine.demand(q,w,12)
            for plan in engine.PATTERNS:
                score,_=engine.ward(w,old if w==1 else {},arrivals,plan)
                table.append(dict(q=q,week=w,ward=plan,**score))
    save(folder/'weeks.csv',table)

def paired(folder):
    verify()
    data=read(folder/'weeks.csv')
    values={(int(r['q']),int(r['week']),r['ward']):int(r['wait']) for r in data}
    assert len(values)==len(data)==128*13*8
    _,_,assigned,_=inputs()
    summary=[];out=[]
    memo={}
    for rec in read(D/'decisions.csv'):
        margin=float(rec['margin'])
        if int(rec['ceiling'])!=11 or margin not in (1.5,4,5,6,8):continue
        name,plan=rec['name'],rec['plan']
        key=(name,plan)
        if key not in memo:
            words=ward(plan);ref=ward(assigned[name])
            changes=[sum(values[q,i,a]-values[q,i,b] for i,(a,b) in enumerate(zip(words,ref),1))/468 for q in range(320,448)]
            memo[key]=changes
        vals=memo[key]
        a=mean(vals)
        d=1.96*stdev(vals)/sqrt(len(vals))
        out.append({**rec,'mean_min':round(a,6),'low':round(a-d,6),'high':round(a+d,6),
                    'over_quarters':sum(x>margin for x in vals),'mean_over':int(a>margin),
                    'low_over':int(a-d>margin),'high_over':int(a+d>margin)})
    for rec in read(D/'limits.csv'):
        if int(rec['ceiling'])!=11 or float(rec['margin']) not in (1.5,4,5,6,8):continue
        selected=[r for r in out if all(rec[k]==r[k] for k in ['name','rule','margin'])]
        assert len(selected)==39
        worst=max(selected,key=lambda r:r['mean_min'])
        summary.append({**rec,'worst_mean':worst['mean_min'],'first_date':worst['date'],
              'mean_over_dates':sum(r['mean_over'] for r in selected),
              'low_over_dates':sum(r['low_over'] for r in selected),'high_over_dates':sum(r['high_over'] for r in selected),
              'max_over_quarters':max(r['over_quarters'] for r in selected)})
    save(folder/'detail.csv',out);save(folder/'summary.csv',summary)
if __name__=='__main__':
    histories(D);paired(D)
