"""Freeze a choice, then evaluate it separately on a new set of arrival streams."""
import hashlib,sys
from pathlib import Path
from statistics import mean
from itertools import product
import model as m
D=Path(__file__).resolve().parent
speeds=(30,35,40,45)
plans=('base','cart','relief')
gates=('separate','linked')
def price(r):
    return dict(wait=r['new_total'],cost=r['total_cost'],advance=r['advance30'],deadline=1-r['by168'])
def metrics(x):
    return {'mean_min':m.dec(mean(y['wait'] for y in x)/30),'mean_usd':m.dec(mean(y['cost'] for y in x)),
            'max_advance':max(y['advance'] for y in x),'miss':sum(y['deadline'] for y in x)}
def decide(arm,budget):
    valid=[p for p in plans if arm[p]['max_advance']<=budget and not arm[p]['miss']]
    if not valid:return 'hold'
    low=min(float(arm[p]['mean_min']) for p in valid)
    close=[p for p in valid if float(arm[p]['mean_min'])<=low+15]
    return min(close,key=lambda p:(float(arm[p]['mean_usd']),float(arm[p]['mean_min']),p))
def build(out):
    for line in (D/'reserve.sha256').read_text().splitlines():
        sha,name=line.split('  ',1)
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==sha,name
    h=m.load()[m.case(16)]
    source={(int(r['seed']),r['gate'],r['plan']):r for r in m.read(D/'results/runs.csv') if r['early']=='16' and r['n']=='10'}
    allruns=[];training={};options={};limits={0};rows=[];cache={}
    for start in (0,256):
        for g,p in product(gates,plans):
            for width in (speeds if p=='cart' else [45]):
                arm=[]
                for seed in range(start,start+256):
                    record=m.run(h,m.select(m.intake(seed),10),g,p,cart_time=width)[0]
                    if start==0 and (p!='cart' or width==30):
                        assert all(source[seed,g,p][k]==str(x) for k,x in record.items())
                    if p=='base':cache[g,seed]=record
                    if p=='cart' and width==45:
                        assert record['total_cost']==cache[g,seed]['total_cost']+96*record['clean_days']
                        assert all(record[k]==cache[g,seed][k] for k in record if k not in ('advance0','advance30','total_cost','extra_cost','settled'))
                    a=price(record)
                    arm.append(a);allruns.append(dict(gate=g,plan=p,width=width,seed=seed,**a))
                options[start,g,p,width]=arm
                summary=metrics(arm)
                rows.append(dict(gate=g,plan=p,width=width,start=start,**summary))
                if start==0:
                    training[g,p,width]=summary
                    limits.update([summary['max_advance']-1,summary['max_advance']])
        if start==0:
            decisions=[]
            for w,b in product(speeds,sorted(limits)):
                for g in gates:
                    t={p:training[g,p,w if p=='cart' else 45] for p in plans}
                    choice=decide(t,b)
                    decisions.append((w,b,g,choice,t.get(choice)))
    report=[]
    for w,b,g,p,t in decisions:
        r=dict(width=w,reserve=b,gate=g,choice=p,train_min='',train_usd='',test_min='',test_usd='',over_budget='',late='',shortfall='')
        if p!='hold':
            test=options[256,g,p,w if p=='cart' else 45]
            z=metrics(test)
            r.update(train_min=t['mean_min'],train_usd=t['mean_usd'],test_min=z['mean_min'],test_usd=z['mean_usd'],
                     over_budget=sum(x['advance']>b for x in test),late=z['miss'],shortfall=max(0,z['max_advance']-b))
        report.append(r)
    out.mkdir()
    for name,data in [('streams',allruns),('policies',rows),('choices',report)]:m.save(out/(name+'.csv'),data)
if __name__=='__main__':build(Path(sys.argv[1]))
