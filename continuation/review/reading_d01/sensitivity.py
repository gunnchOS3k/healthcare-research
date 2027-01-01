"""Additional screening rules considered after the first results."""
from statistics import NormalDist
from pathlib import Path
from assess import D,rows,store
import sys

def main(out):
    base=rows(D/'results/contrasts.csv')
    rank={r['tract']:int(r['rank']) for r in rows(D/'results/frame.csv') if r['rank']}
    checks=[]
    for b in ('inclusive','rest'):
        indicators={}
        for r in base:
            if r['benchmark']==b and r['status']=='assessed':
                indicators.setdefault(r['tract'],[]).append(float(r['diff'])/float(r['contrast_se']))
        common={k:min(v) for k,v in indicators.items() if len(v)==2}
        leader=max(common,key=common.get)
        for z in [1.645,1.96,NormalDist().inv_cdf(1-.05/201),NormalDist().inv_cdf(1-.05/402)]:
            passed=sorted((k for k in common if common[k]>z),key=rank.get)
            checks.append(dict(benchmark=b,z=z,passing=len(passed),retained=sum(rank[k]<=10 for k in passed),leader=leader,limiting_stat=common[leader],ids=' '.join(passed)))
    store(out,checks)
if __name__=='__main__':main(Path(sys.argv[1]))
