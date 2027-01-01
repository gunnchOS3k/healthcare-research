"""Independent aggregate intervals and strict-improvement search. Does not import compare."""
import csv
from fractions import Fraction as Q
from math import lcm
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(name):
    with (HERE/name).open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))


def algebra(r):
    """Eliminate by A=computer but no broadband. Enumerate its integer support."""
    n=int(r['B28003_E001'])
    def lohi(tag):
        num=int(r[tag.replace('_','_E')])
        radius=int(r[tag.replace('_','_M')])//4
        return max(0,num-radius),min(n,num+radius)
    tl,th=lohi('B28003_002')
    dl,dh=lohi('B28003_006')
    el,eh=lohi('B28001_011')
    dl,dh=max(dl,el,n-th),min(dh,eh,n-tl)
    vl,vh=map(sum,zip(lohi('B28002_012'),lohi('B28002_013')))
    ql,qh=lohi('B28002_003')
    wl,wh=lohi('B28003_003')
    zl,zh=lohi('B28003_005')
    cl,ch=lohi('B28003_004')
    gl,gh=lohi('B28002_004')
    ext=[]
    for a in range(wl+zl,wh+zh+1):
        left,right=max(wl,a-zh,a-vh),min(wh,a-zl,qh)
        if left>right:
            continue
        # min_W max(W,q_low)+max(A-W,v_low), a piecewise-linear envelope
        min_h=max(a,ql+vl,left+vl,ql+a-right,n-gh)
        max_h=min(n-gl,qh+vh)
        xl=min_h-a
        dmin=max(dl,n-a-ch,xl)
        dmax=min(dh,n-a-cl)
        xh=min(max_h-a,dmax)
        if xh>=xl and dmin<=dmax:
            ext.append((xl,xh,dmin+a,dmax+a))
    if not ext:
        raise ValueError('infeasible')
    return tuple(fn(x) for fn,x in zip((min,max,min,max),zip(*ext)))


def menus(pairs,k,b):
    # Try all observed thresholds for each score separately. A strict improvement
    # at a threshold must beat b even if that score gets its best possible set.
    highs=sorted((h for l,h in pairs),reverse=True)
    for t in {x for pair in pairs for x in pair}:
        if t>highs[k-1] or (2*k<=len(highs) and t<highs[2*k-1]):
            continue
        needs=k*t+sum(h-t for _,h in pairs if h>t)-b
        benefit=[h if t<=l else l if t>=h else l+h-t for l,h in pairs]
        if sum(sorted(benefit,reverse=True)[:k])>needs:
            yield needs,benefit


def improves(a,x,b,y,k):
    """Branch on inclusion of high joint-benefit items. No Pareto pruning."""
    pairs=sorted(zip(x,y),key=lambda p:-(p[0]+p[1]))
    if sum(i+j for i,j in pairs[:k])<=a+b:
        return False
    # Any competitive set must contain a competitive total even if the other
    # nine slots were free to take their highest combined gains.
    threshold=a+b-sum(i+j for i,j in pairs[:k-1])
    items=[p for p in pairs if sum(p)>threshold]
    n=len(items)
    limits=[]
    for u,v in ((1,0),(0,1),(1,1),(1,2),(2,1)):
        remaining=[[0]*(k+1) for _ in range(n+1)]
        for z in range(n-1,-1,-1):
            w=items[z][0]*u+items[z][1]*v
            for h in range(1,min(k,n-z)+1):
                remaining[z][h]=max(remaining[z+1][h],w+remaining[z+1][h-1])
        limits.append((u,v,remaining))
    def visit(start,count,first,second):
        if not count:
            return first<0 and second<0
        if n-start<count or any(tbl[start][count]<=u*first+v*second for u,v,tbl in limits):
            return False
        while n-start>=count:
            p,q=items[start]
            if visit(start+1,count-1,first-p,second-q):
                return True
            start+=1
            if any(tbl[start][count]<=u*first+v*second for u,v,tbl in limits):
                break
        return False
    return visit(0,k,a,b)


def prove(frame,mode,windows):
    c=sorted((r for r in windows if r['frame']==frame),key=lambda p:p['GEO_ID'])
    base=lcm(*(int(r['N']) for r in c))
    def weight(r,col):
        n=int(r['N'])
        return int(r[col])*min(100,n)*(base//n)
    def bounds(key):
        l,h=(key,key) if mode=='point' else (key+'_min',key+'_max')
        return [(weight(r,l),weight(r,h)) for r in c]
    tasks=(bounds('X'),bounds('U'))
    records=[s for s in read('results/scores.csv') if s['frame']==frame and s['mode']==mode]
    for s in records:
        chosen=set(s['ids'].split())
        places=[i for i,r in enumerate(c) if r['GEO_ID'] in chosen]
        if len(places)!=10:
            raise ValueError('choice count')
        for name,task in zip(('X','U'),tasks):
            # Swaps pair highest omitted highs with lowest selected lows.
            inside=sorted(task[i][0] for i in places)
            outside=sorted((pair[1] for i,pair in enumerate(task) if i not in places),reverse=True)
            loss=sum(max(0,y-x) for x,y in zip(inside,outside))
            if Q(loss,base)!=Q(s['exact_'+name]):
                raise ValueError('score discrepancy')
    r=next(s for s in records if s['choice']==mode+'_both_tasks')
    bound=max(Q(r['exact_X']),Q(r['exact_U']))*base
    if bound.denominator!=1:
        raise ValueError('non-integral')
    b=int(bound)
    options=[list(menus(task,10,b)) for task in tasks]
    if any(improves(ax,x,au,u,10) for ax,x in options[0] for au,u in options[1]):
        raise ValueError('better selection')
    return len(options[0])*len(options[1]),Q(b,base)


def check_cells():
    raw={r['GEO_ID']:r for r in read('../access/robust/tract_counts.csv') if int(r['B28003_E001'])>0}
    cells=read('results/cells.csv')
    for p in cells:
        r=raw.pop(p['GEO_ID'])
        if algebra(r)!=tuple(int(p[k]) for k in ('X_min','X_max','U_min','U_max')):
            raise ValueError('component mismatch')
        if int(p['U'])!=int(r['B28003_E006'])+int(r['B28003_E003'])+int(r['B28003_E005']):
            raise ValueError('union')
    if raw:
        raise ValueError('missing tracts')
    return cells


if __name__=='__main__':
    cells=check_cells()
    print('Independent aggregate intervals',len(cells))
    for frame in ('NW','Marion'):
        for mode in ('point','fixed'):
            pairs,score=prove(frame,mode,cells)
            print(frame,mode,pairs,'threshold pairs after individual bounds, no strict improvement on',score)
