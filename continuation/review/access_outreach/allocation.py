"""Marginal sensitivity by area and fixed-size allocation blocks."""
from fractions import Fraction as F
from itertools import product
from common import data,match,export

AREAS = ('West','Center','East')
LEVELS = (0,25,50,75,100)


def allocate(src,h,w,pattern):
    if tuple(r[0] for r in src)!=AREAS or h<0 or h%2 or w not in LEVELS:
        raise ValueError('Invalid area or choice')
    if len(pattern)!=3 or any(p not in LEVELS for p in pattern):
        raise ValueError('Invalid unknown fraction')
    pop,needs = [],[]
    for (area,residents,n,u),p in zip(src,pattern):
        if not 0<int(n)<=int(n)+int(u)<=int(residents):
            raise ValueError('Invalid projected counts')
        pop.append(int(residents))
        needs.append(int(n)+F(int(u)*p,100))
    blocks = h//2
    shares = [F(100-w,100)*F(a,sum(pop))+F(w,100)*b/sum(needs) for a,b in zip(pop,needs)]
    base = [int(b*blocks) for b in shares]
    prizes = sorted(range(3),key=lambda i:(-(shares[i]*blocks-base[i]),i))
    for index in prizes[:blocks-sum(base)]:
        base[index] += 1
    return tuple(n*2 for n in base),tuple(needs),tuple(shares)


def control():
    src = data('PH-04')
    choices,detail = [],[]
    for h,w,u in product((40,24,12),LEVELS,(0,50,100)):
        label = f'Hours {h} need {w}% unresolved {u}%'
        values,need,_ = allocate(src,h,w,(u,)*3)
        ref = allocate(src,h,0,(u,)*3)[0]
        delta = [x-y for x,y in zip(values,ref)]
        index = [100*x/y for x,y in zip(values,need)]
        choices.append((label,*values,*delta,min(index)))
        detail.extend((label,*r) for r in zip(AREAS,ref,values,delta,need,index))
    return [match('PH-04',choices),match('area_map',detail)]


def run(out):
    src = data('PH-04')
    choices,detail = [],[]
    for h,w in product((12,24,40),LEVELS):
        baseline = allocate(src,h,0,(0,0,0))[0]
        all_rows = {}
        for u in product(LEVELS,repeat=3):
            values,need,shares = allocate(src,h,w,u)
            all_rows[u] = values,need
            detail.append((h,w,*u,*values,*need,*shares))
        for name in ('linked','independent'):
            profiles = [u for u in all_rows if name=='independent' or len(set(u))==1]
            for i,area in enumerate(AREAS):
                values = [all_rows[u][0][i] for u in profiles]
                ref = baseline[i]
                least,most = min(values),max(values)
                intensity = min(100*all_rows[u][0][i]/all_rows[u][1][i] for u in profiles)
                gains,ties,losses = sum(v>ref for v in values),values.count(ref),sum(v<ref for v in values)
                directions = '+'.join(d for d,n in [('loss',losses),('tie',ties),('gain',gains)] if n)
                low = profiles[values.index(least)]
                high = profiles[values.index(most)]
                choices.append((h,w,name,area,ref,least,most,least-ref,most-ref,len(values),gains,ties,losses,
                                directions,intensity,'/'.join(map(str,low)),'/'.join(map(str,high))))
    export(out,'PH-04','hours weight pattern area baseline_h min_h max_h min_change max_change profiles '
           'gains ties losses directions min_h_per100 low_profile high_profile',choices)
    export(out,'profiles','hours weight west_pct center_pct east_pct west_h center_h east_h '
           'west_need center_need east_need west_share center_share east_share',detail)
