"""Vary the common denominator while preserving nested component constraints."""
from outreach import D,R,F,load,read,table,fmt,static,value
from pathlib import Path
import sys
sys.path.insert(0,str(R))
import decision as dec
MODES=('point','fixed','vary')
def local(r,mode,c=100):
    assert mode in MODES
    n=r['B28001_E001'];w=int(mode!='point')
    rad=r['B28001_M001']//4 if mode=='vary' else 0
    assert all(r[f'B2800{j}_M001']==r['B28001_M001'] for j in (1,2,3))
    lo=None;hi=None;count=0
    for m in range(max(1,n-rad),n+rad+1):
        changed=dict(r,**{f'B2800{j}_E001':m for j in (1,2,3)})
        try:x,y=dec.extrema(*dec.bands(changed,w,True))
        except ValueError as exc:
            if str(exc) not in ('Infeasible interval','No feasible household counts'):raise
            continue
        count+=1
        a,b=(F(x*min(c,m),m),m,x),(F(y*min(c,m),m),m,y)
        if lo is None or a<lo:lo=a
        if hi is None or b>hi:hi=b
    if not count:raise ValueError('Empty feasible set')
    return lo,hi,count
def contrast(bounds,a,b):
    # loss of a against b: positive values favour b
    first=set(a)-set(b);second=set(b)-set(a)
    return tuple(sum(bounds[g][j] for g in second)-sum(bounds[g][1-j] for g in first) for j in [0,1])
def assess(label,p,mode,band):
    rules=static(p,10)
    point={g:value(p,g,100) for g in p}
    origin=rules['share']
    assert sum(point[g] for g in origin)==sum(sorted(point.values(),reverse=True)[:10])
    rules['minimax']=dec.minimax(band,point,[10])[10]
    a,b=contrast(band,origin,rules['count'])
    rows=[]
    for name,s in rules.items():
        risk=dec.worst(band,s)[0]
        loss=sum(point[g] for g in origin)-sum(point[g] for g in s)
        assert risk>=loss>=0
        rows.append([label,mode,name,fmt(risk),fmt(loss),len(set(origin)-set(s)),str(risk),str(loss),' '.join(sorted(s))])
    return rows,[label,mode,fmt(a),fmt(b),str(a),str(b)]
def run(out):
    out.mkdir(exist_ok=True)
    frames,_=load();raw=dec.index(R/'tract_counts.csv')
    old={(r['frame'],r['GEO_ID']):(int(r['X_min']),int(r['X_max'])) for r in read(R/'tables/bounds.csv')
        if r['model']=='nested' and F(r['width'])==F(1,4)}
    ends=[];results=[];pairs=[]
    for label,p in frames.items():
        last={}
        for mode in MODES:
            band={}
            for g in sorted(p):
                a,b,num=local({k:int(v) for k,v in raw[g].items()},mode)
                if mode=='fixed':assert (a[2],b[2])==old[label,g]
                if g in last:assert a[0]<=last[g][0]<=last[g][1]<=b[0]
                band[g]=(a[0],b[0])
                ends.append([label,mode,g,num,*a,*b])
            rows,pair=assess(label,p,mode,band)
            pairs.append(pair);results.extend(rows);last=band
    table(out,'endpoints','frame mode GEO_ID feasible_sizes low low_n low_x high high_n high_x',ends)
    table(out,'risk','frame mode rule worst_regret point_loss swaps_vs_share exact_regret exact_loss selection',results)
    table(out,'contrast','frame mode min_count_minus_share max_count_minus_share exact_min exact_max',pairs)
if __name__=='__main__':run(Path(sys.argv[1]))
