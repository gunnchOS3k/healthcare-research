"""All county splits, allocating ten places within the northwest frame."""
import itertools,sys
from pathlib import Path
from outreach import D,F,load,read,value,fmt,table
from stress import contrast
def splits(points,county,k):
    regions=sorted(set(county.values()))
    groups=[sorted([g for g in points if county[g]==j],key=lambda g:(-points[g],g)) for j in regions]
    for counts in itertools.product(*(range(min(len(v),k)+1) for v in groups)):
        if sum(counts)!=k:continue
        selected=tuple(sorted(g for n,ordering in zip(counts,groups) for g in ordering[:n]))
        yield counts,selected,sum(points[g] for g in selected)
def best(plans,floor):
    return min((v for v in plans if min(v[0])>=floor),key=lambda v:(-v[2],v[1]))
def run(out):
    out.mkdir(exist_ok=True)
    p=load()[0]['NW'];points={g:value(p,g,100) for g in p}
    bounds={r['GEO_ID']:(F(r['low']),F(r['high'])) for r in read(D/'stress/endpoints.csv')
            if r['frame']=='NW' and r['mode']=='vary'}
    plans=list(splits(points,{g:g[9:14] for g in p},10));assert len(plans)==66
    _,ref,baseline=best(plans,0);rows=[]
    for floor in range(4):
        counts,s,total=best(plans,floor);low,high=contrast(bounds,ref,s)
        assert low<=total-baseline<=high and total<=baseline
        rows.append([floor,*counts,fmt(total),fmt(baseline-total),len(set(ref)-set(s)),fmt(low),fmt(high),str(total),str(low),str(high),' '.join(s)])
    table(out,'floors','minimum lake laporte porter expected point_cost swaps low_change high_change exact_expected exact_low exact_high selection',rows)
    table(out,'allocations','lake laporte porter expected exact_expected selection',[[*ns,fmt(t),str(t),' '.join(s)] for ns,s,t in plans])
if __name__=='__main__':run(Path(sys.argv[1]))
