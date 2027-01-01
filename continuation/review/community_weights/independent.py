"""Independent primary certificate from counts. Enumerate line intersections without clipping."""
import csv
from fractions import Fraction as F
from itertools import combinations
from math import atan2
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parents[1]/'community'


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def require(ok,what):
    if not ok:
        raise ValueError(what)


def cross(a,b):
    x,y,z = a
    p,q,r = b
    return y*r-z*q,z*p-x*r,x*q-y*p


def primary():
    v = {r['GEO_ID']:int(r['B08201_E002']) for r in rows(DATA/'vehicles.csv')}
    raw = {}
    for r in rows(DATA/'tracts.csv'):
        n = int(r['B28002_E001'])
        if n:
            k = r['GEO_ID']
            raw[k] = n,(int(r['B28001_E011']),n-int(r['B28002_E004']),v[k])
    def chosen(w):
        def score(k):
            n,x = raw[k]
            return sum(i*j for i,j in zip(w,x))/n
        return set(sorted(raw,key=lambda k:(-score(k),k))[:10])
    center = (F(1,3),)*3
    reference = chosen(center)
    lines = [(1,0,0),(0,1,0),(0,0,1)]
    for i in sorted(reference):
        m,a = raw[i]
        for j in sorted(raw.keys()-reference):
            n,b = raw[j]
            direction = tuple(n*s-m*t for s,t in zip(a,b))
            if min(direction)<0:
                lines.append(direction)
    vertices = set()
    for first,second in combinations(lines,2):
        xyz = cross(first,second)
        if sum(xyz)<0:
            xyz = tuple(-x for x in xyz)
        if min(xyz)<0 or not sum(xyz):
            continue
        x,y,z = xyz
        if all(x*p+y*q+z*r>=0 for p,q,r in lines):
            vertices.add(tuple(F(i,sum(xyz)) for i in xyz))
    # The equal point is interior in this case. Angle determines order only.
    ordered = sorted(vertices,key=lambda w:atan2(w[1]-center[1],w[0]-center[0]))
    area = F(0)
    distances = []
    for a,b in zip(ordered,ordered[1:]+ordered[:1]):
        area += abs((a[0]-center[0])*(b[1]-center[1])-(b[0]-center[0])*(a[1]-center[1]))
        # Along an edge, TV distance is piecewise linear. Check both endpoints
        # and every coordinate crossing of 1/3, hence all possible breakpoints.
        values = [F(0),F(1)]
        for i in range(3):
            if a[i]!=b[i]:
                values.append((center[i]-a[i])/(b[i]-a[i]))
        for t in values:
            if 0<=t<=1:
                point = tuple(x+t*(y-x) for x,y in zip(a,b))
                distances.append(sum(abs(u-z) for u,z in zip(point,center))/2)
    def matching(file):
        return [r for r in rows(ROOT/'results'/file) if r['view']=='Point' and r['slots']=='10']
    stored = {tuple(F(r[k]) for k in ('device','broadband','vehicle')) for r in matching('vertices.csv')}
    require(vertices==stored,'Vertices')
    b = matching('boundaries.csv')[0]
    require(area==F(b['area_exact']),'Area')
    require(min(distances)==F(b['exact_mass']),'Radius')
    def shift(t):
        return chosen((center[0],center[1]+t,center[2]-t))
    require(shift(min(distances))==reference,'Tie identity')
    moved = shift(F(15,1000))
    require(reference-moved=={b['incumbent']} and moved-reference=={b['challenger']},'1.5-point witness')
    return len(lines),len(vertices),area,min(distances)


if __name__=='__main__':
    count,n,area,mass = primary()
    print('Independent support lines and vertices',count,n,'area share',area,'threshold',mass)
