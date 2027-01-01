"""Exact geometry of a criterion-weight sensitivity test. No outreach or preference inference."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from io import StringIO
from math import gcd, lcm
from pathlib import Path
from control import ROOT, COUNTIES, EQUAL, GAPS, verify, weighted, rank, require

SIZES = (5,10,20)
TRIANGLE = [(1,0,0),(0,1,0),(0,0,1)]


def as_percent(x):
    return f'{100*float(x):.8f}'


def constraints(a,b):
    """Homogeneous integral coefficients for incumbent minus challenger."""
    diffs = [x-y for x,y in zip(a,b)]
    denom = lcm(*(d.denominator for d in diffs))
    return tuple(d.numerator*(denom//d.denominator) for d in diffs)


def dot(p,q):
    return p[0]*q[0]+p[1]*q[1]+p[2]*q[2]


def edges(poly):
    return zip(poly,poly[1:]+poly[:1])


def clip(poly,v):
    """Vertices are nonnegative integer triples interpreted after dividing by their sum."""
    out = []
    for a,b in edges(poly):
        x,y = dot(a,v),dot(b,v)
        if x>=0:
            out.append(a)
        if x*y<0:
            cross = tuple(abs(y)*p+abs(x)*q for p,q in zip(a,b))
            factor = gcd(*cross)
            out.append(tuple(i//factor for i in cross))
    return out


def area(poly):
    # Shoelace returns twice area and the original triangle has area one half.
    return abs(sum((F(a[0]*b[1]-a[1]*b[0],sum(a)*sum(b)) for a,b in edges(poly)),F(0)))


def radius(v,earlier):
    """Nearest equal-score crossing if the outsider can win at or beyond equality."""
    require(sum(v)>=0,'Incumbent cannot be below outsider under equal weights')
    first,second,low = sorted(range(3),key=lambda i:(-v[i],i))
    if v[low]>0 or (v[low]==0 and not earlier):
        return None
    remaining = F(sum(v),3)
    w = list(EQUAL)
    distance = F(0)
    for donor in (first,second):
        slope = v[donor]-v[low]
        if not remaining or not slope:
            break
        move = min(w[donor],remaining/slope)
        distance += move
        w[donor] -= move
        w[low] += move
        remaining -= move*slope
    require(not remaining and dot(v,w)==0 and sum(w)==1 and min(w)>=0,'Crossing mismatch')
    return distance,tuple(w),low


def geometry(rates,slots):
    equal = rank(weighted(rates,EQUAL))
    current = set(equal[:slots])
    polygon = TRIANGLE.copy()
    nearest = None
    for a,b in product(equal[:slots],equal[slots:]):
        v = constraints(rates[a],rates[b])
        if min(v)>=0 and (min(v)>0 or b>a):
            continue
        polygon = clip(polygon,v)
        out = radius(v,b<a)
        if out is None:
            continue
        distance,w,low = out
        candidate = (distance,b>a,a,b,w,low)
        if nearest is None or candidate<nearest:
            nearest = candidate
    if nearest is None:
        return polygon, None
    distance,strict,a,b,w,low = nearest
    at = set(rank(weighted(rates,w))[:slots])
    epsilon = F(1,1000000)
    probe = tuple((1-epsilon)*w[i]+epsilon*int(i==low) for i in range(3)) if strict else w
    after = set(rank(weighted(rates,probe))[:slots])
    inside = tuple((1-epsilon)*x+epsilon*F(1,3) for x in w)
    if distance:
        require(set(rank(weighted(rates,inside))[:slots])==current,'Earlier reversal')
    require((at!=current)==(not strict) and after!=current,'Witness tie handling')
    return polygon,dict(mass_pct=as_percent(distance), exact_mass=str(distance),
                        attained=int(not strict), incumbent=a, challenger=b,
                        **{key+'_at_tie':str(x) for key,x in zip(GAPS,w)},
                        probe_weights=' '.join(map(str,probe)), lost=' '.join(sorted(current-after)),
                        gained=' '.join(sorted(after-current)))


def represent(scores,k,groups):
    """Best sum of scores subject to at least one area per named group."""
    order = rank(scores)
    membership = set(groups.values())
    require(len(membership)<=k<=len(order),'Infeasible group requirement')
    selected = set()
    seen = set()
    for key in order:
        if groups[key] not in seen:
            selected.add(key)
            seen.add(groups[key])
    for key in order:
        if len(selected)==k:
            break
        selected.add(key)
    return [key for key in order if key in selected]


def comparison(view,slots,rule,w,rates,n,reference):
    scores = weighted(rates,w)
    choice = rank(scores)[:slots]
    by_county = {k:k[9:14] for k in rates}
    require(set(by_county.values())==set(COUNTIES),'County list mismatch')
    alternative = represent(scores,slots,by_county)
    selected, required = set(choice),set(alternative)
    loss = sum(scores[i] for i in choice) - sum(scores[i] for i in alternative)
    require(loss>=0 and len(selected)==len(required)==slots,'Representation objective')
    return dict(view=view,slots=slots,rule=rule,**{x+'_pct':as_percent(z) for x,z in zip(GAPS,w)},
                retained=len(selected&reference),replaced=len(selected-reference),
                households=sum(n[k] for k in choice),
                lake=sum(by_county[i]=='18089' for i in choice),
                laporte=sum(by_county[i]=='18091' for i in choice),
                porter=sum(by_county[i]=='18127' for i in choice),
                cutoff_extra_ties=sum(v==scores[choice[-1]] for v in scores.values())-1,
                county_rule_replacements=len(required-selected),county_rule_loss_pp=as_percent(loss),
                county_rule_loss_pp_exact=str(100*loss),county_rule_lost=' '.join(sorted(selected-required)),
                county_rule_gained=' '.join(sorted(required-selected)),ids=' '.join(choice))


def encode(rows):
    stream = StringIO()
    csvout = csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    csvout.writeheader()
    csvout.writerows(rows)
    return stream.getvalue().encode()


def tables():
    n,data = verify()
    compare,edges_out,polygons = [],[],[]
    for view,(rates,regional) in data.items():
        weights = [('equal',EQUAL),('regional',regional),('two_domains',(F(1,4),F(1,4),F(1,2)))]
        weights.extend(('omit_'+x,tuple(F(0) if y==x else F(1,2) for y in GAPS)) for x in GAPS)
        for slots in SIZES:
            reference = set(rank(weighted(rates,EQUAL))[:slots])
            for rule,w in weights:
                compare.append(comparison(view,slots,rule,w,rates,n,reference))
            poly,boundary = geometry(rates,slots)
            require(boundary is not None,'Reference set invariant. Check recorded output layout.')
            share = area(poly)
            edges_out.append(dict(view=view,slots=slots,area_pct=as_percent(share),area_exact=str(share),
                                  vertices=len(poly),**boundary))
            for i,p in enumerate(poly,1):
                polygons.append(dict(view=view,slots=slots,vertex=i,
                                     **{x:str(F(z,sum(p))) for x,z in zip(GAPS,p)}))
    return {k+'.csv':encode(v) for k,v in dict(comparison=compare,boundaries=edges_out,vertices=polygons).items()}


def run(new=None):
    result = tables()
    if new:
        new.mkdir(mode=0o700,exist_ok=False)
    for name,content in result.items():
        if new:
            with (new/name).open('xb') as f:
                f.write(content)
        else:
            require(content==(ROOT/'results'/name).read_bytes(),'Mismatch '+name)
        print('Created' if new else 'Matched',name,content.count(b'\n')-1,'data rows')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new',type=Path,help='Create a separate output folder')
    run(parser.parse_args().new)
