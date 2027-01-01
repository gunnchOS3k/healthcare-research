"""Reconstruct CP-01 public aggregate inputs and verify prior rankings. Offline only."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parents[1]/'community'
VIEWS = {'Point':0,'Lower':-1,'Upper':1}
COUNTIES = ('18089','18091','18127')
GAPS = ('device','broadband','vehicle')
EQUAL = (F(1,3),)*3


def require(ok, cause):
    if not ok:
        raise ValueError(cause)


def read(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def index(path):
    rows = read(path)
    result = {r['GEO_ID']:r for r in rows}
    require(len(result)==len(rows)==206,'Unexpected geography count')
    return result


def rank(scores):
    return sorted(scores,key=lambda k:(-scores[k],k))


def weighted(levels,w):
    return {k:sum(a*b for a,b in zip(row,w)) for k,row in levels.items()}


def bases():
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        digest, path = line.split()
        require(sha256((ROOT/path).read_bytes()).hexdigest()==digest,'Input mismatch '+path)
    devices = index(PRIOR/'tracts.csv')
    vehicles = index(PRIOR/'vehicles.csv')
    require(devices.keys()==vehicles.keys(),'ID mismatch')
    out = {}
    for k,a in devices.items():
        b = vehicles[k]
        require(k[9:14] in COUNTIES and (a['lat'],a['lon'])==(b['lat'],b['lon']),'ID or point mismatch')
        n,m = int(a['B28001_E001']),int(a['B28001_M001'])
        for r,prefix in ((a,'B28002'),(b,'B08201')):
            require((n,m)==(int(r[prefix+'_E001']),int(r[prefix+'_M001'])),'Household base mismatch')
        d,g,v = int(a['B28001_E011']),int(a['B28002_E004']),int(b['B08201_E002'])
        md,mg,mv = int(a['B28001_M011']),int(a['B28002_M004']),int(b['B08201_M002'])
        require(0<=min(d,g,v) and max(d,g,v)<=n and min(m,md,mg,mv)>=0,'Invalid estimate')
        require(n-g==sum(int(a['B28002_E0'+j]) for j in ('03','12','13')),'Subscription partition')
        if n:
            out[k] = n,d,g,v,m,md,mg,mv
    require(len(out)==201 and sum(x[0] for x in out.values())==307402,'Wrong reference population')
    return out


def layers(raw,step):
    rates,counts = {},{}
    for k,(n,d,g,v,m,md,mg,mv) in raw.items():
        bottom = n-step*m
        top = n+step*m
        device,subs,car = max(0,d+step*md),max(0,g-step*mg),max(0,v+step*mv)
        counts[k] = min(n+m,device),max(0,top-subs),min(n+m,car)
        if bottom <= 0:
            rates[k] = (F(1),)*3
        else:
            rates[k] = (min(F(device,bottom),F(1)),F(max(0,top-subs),top) if top>0 else F(0),
                        min(F(car,bottom),F(1)))
    totals = list(map(sum,zip(*counts.values())))
    regional = tuple(F(x,sum(totals)) for x in totals)
    return rates,counts,regional


def verify():
    raw = bases()
    saved = read(PRIOR/'results'/'CP-01.csv')
    require(saved==read(ROOT.parents[1]/'labs'/'CP-01'/'comparison.csv'),'Lab drift')
    scores = read(PRIOR/'results'/'ranks.csv')
    old = {(r['view'],r['rule'],r['tract']):r for r in scores}
    require(len(old)==len(scores)==1809 and len(saved)==9,'Missing old ranks')
    settings = {s['setting']:s for s in saved}
    result = {}
    reference = None
    for view,step in VIEWS.items():
        rates,counts,regional = layers(raw,step)
        result[view] = rates,regional
        for rule,w in [('Equal rates',EQUAL),('Affected counts',EQUAL),('Weighted rates',regional)]:
            previous = settings[view+' · '+rule]
            count_based = rule=='Affected counts'
            vals = weighted(counts if count_based else rates,w)
            order = rank(vals)
            chosen = order[:10]
            if reference is None:
                reference = set(chosen)
            require(chosen==previous['detail'].split(),'Historical selection differs '+view+' '+rule)
            require(len(reference.intersection(chosen))==int(previous['retained']),'Reference difference')
            require(sum(raw[k][0] for k in chosen)==int(previous['area_households']),'Household mismatch')
            for k in vals:
                r = old[view,rule,k]
                score = vals[k] if count_based else 100*vals[k]
                require(abs(float(score)-float(r['score']))<1e-9,'Prior score mismatch')
                for i,key in enumerate(GAPS):
                    require(abs(float(r[key+'_rate'])-float(rates[k][i]))<1e-12,'Historical rate mismatch')
                    require(int(r[key+'_count'])==counts[k][i],'Historical count mismatch')
    return {k:r[0] for k,r in raw.items()}, result


if __name__=='__main__':
    verify()
    print('Matched 206 source rows, 201 positive origins, 1,809 prior scores, nine prior top tens and lab copy')
