"""Identical per-area effort on public aggregate pseudo-populations. No contacts."""
import csv,sys
from pathlib import Path
from fractions import Fraction as F
from bisect import bisect_right
D=Path(__file__).resolve().parent
R=D.parent/'robust'
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def load():
    frames={'NW':{},'Marion':{}};omitted=[]
    for row in read(R/'tract_counts.csv'):
        g=row['GEO_ID'];code=g[9:14]
        if code not in {'18089','18091','18127','18097'}:raise ValueError('unexpected area')
        region='Marion' if code=='18097' else 'NW'
        p=frames[region]
        if g in p or g in omitted:raise ValueError('duplicate')
        z=lambda table,line:int(row[f'B2800{table}_E{line:03d}'])
        n=z(3,1)
        if n!=z(1,1) or n!=z(2,1):raise ValueError('inconsistent denominator')
        if n==0:omitted.append(g);continue
        d=z(1,11);h=z(2,3)+z(2,12)+z(2,13);x=h-z(3,3)-z(3,5)
        if not (n>0 and x==d-z(2,4)+z(3,4) and 0<=x<=min(d,h)<=max(d,h)<=n):raise ValueError('counts')
        p[g]=(n,x,d,h)
    assert len(omitted)==6 and list(map(len,frames.values()))==[201,252]
    old={(r['frame'],r['GEO_ID']):tuple(int(r[k]) for k in ['N','X','D','H']) for r in read(R/'tables/bounds.csv') if r['width']=='0' and r['model']=='nested'}
    assert old=={(label,g):p[g] for label,p in frames.items() for g in p}
    return frames,omitted
def top(scores,k):
    if not 0<k<=len(scores):raise ValueError('slots')
    return tuple(sorted(scores,key=lambda g:(-scores[g],g))[:k])
def static(p,k):
    n,x,d,h=map(sum,zip(*p.values()))
    if not min(d,h)>0:raise ValueError('empty comparison')
    return dict(count=top({g:y for g,(_,y,_,_) in p.items()},k),
                share=top({g:F(y,t) for g,(t,y,_,_) in p.items()},k),
                original=top({g:min(F(a*n,t*d),F(b*n,t*h)) for g,(t,y,a,b) in p.items()},k))
def value(p,g,c):return F(p[g][1]*min(c,p[g][0]),p[g][0])
def expected(p,s,c):
    if c<0 or len(set(s))!=len(s):raise ValueError('capacity or repeated tract')
    return sum(value(p,g,c) for g in s)
def pooled(p,s,budget):
    if budget<0 or len(set(s))!=len(s):raise ValueError('capacity or repeated tract')
    score=F(0)
    for g in sorted(s,key=lambda g:(-F(p[g][1],p[g][0]),g)):
        take=min(p[g][0],budget)
        score+=value(p,g,take);budget-=take
    return score,budget
def scan(p,k):
    # Partition by whether all households fit. Only the best k from each part can qualify.
    order=sorted(p,key=lambda g:(p[g][0],g));sizes=[p[g][0] for g in order]
    rates={g:F(v[1],v[0]) for g,v in p.items()}
    prefix=[()];suffix=[()]
    for g in order:prefix.append(tuple(sorted((*prefix[-1],g),key=lambda x:(-p[x][1],x))[:k]))
    for g in reversed(order):suffix.append(tuple(sorted((*suffix[-1],g),key=lambda x:(-rates[x],x))[:k]))
    for c in range(1,max(sizes)+1):
        i=bisect_right(sizes,c)
        scores={g:F(p[g][1]) for g in prefix[i]}
        scores.update({g:c*rates[g] for g in suffix[len(order)-i]})
        yield c,tuple(sorted(top(scores,k)))
def fmt(v):return f'{float(v):.8f}'
def table(out,name,header,data):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(data)
def run(out):
    frames,omitted=load();out.mkdir(exist_ok=True)
    samples=[];intervals=[];summary=[];controls=[];k=10
    old=read(R/'tables/decisions.csv')
    for f,p in frames.items():
        largest=max(r[0] for r in p.values())
        rules=static(p,k);old_names=dict(share='X_share',count='X_count',original='original')
        for rule,s in rules.items():
            check=next(r for r in old if (r['frame'],r['width'],r['model'],r['objective'],r['k'],r['rule'])==(f,'0','nested','X','10',old_names[rule]))
            point=sum(p[g][1] for g in s);assert point==int(check['point'])
            controls.append((f,rule,point,check['point']))
        last=None;spans=[];bad={name:[] for name in rules};equal={name:0 for name in rules}
        scan_data=list(scan(p,k))
        for c,opt in scan_data:
            if opt!=last:spans.append([f,c,c,' '.join(opt)]);last=opt
            else:spans[-1][2]=c
            best=expected(p,opt,c)
            for rule,s in rules.items():
                if set(s)==set(opt):continue
                diff=best-expected(p,s,c)
                assert diff>=0
                if diff>0:bad[rule].append(c)
                else:equal[rule]+=1
        intervals.extend(spans)
        for name,loss in bad.items():summary.append([f,len(p),largest,len(spans),name,len(loss),min(loss,default=''),max(loss,default=''),equal[name]])
        for c in sorted({1,25,50,100,250,500,1000,2000,5000,largest}):
            opt=scan_data[min(c,largest)-1][1];best=expected(p,opt,c)
            target=top({g:min(c,r[1]) for g,r in p.items()},k)
            for name,s in dict(optimal=opt,**rules,targeted=target).items():
                achieved=expected(p,s,c);pool,slack=pooled(p,s,k*c)
                unused=k*c-sum(min(c,p[g][0]) for g in s)
                assert 0<=achieved<=best and pool>=achieved and 0<=slack<=unused
                samples.append((f,c,name,fmt(achieved),fmt(best-achieved),unused,len(set(opt)-set(s)),fmt(pool),slack,str(achieved),str(best-achieved),' '.join(sorted(s))))
    table(out,'landmarks','frame per_tract rule expected_units shortfall unused changed pooled_units pooled_unused exact_units exact_loss selection',samples)
    table(out,'intervals','frame first last selection',intervals)
    table(out,'ranges','frame eligible largest intervals rule worse_caps first_worse last_worse ties_other_list',summary)
    table(out,'replay','frame rule full_count previous',controls)
    table(out,'omitted','GEO_ID reason',[(g,'zero households') for g in omitted])
if __name__=='__main__':run(Path(sys.argv[1]))
