"""Matched survey weights, fixed network and a separate capped-assignment sensitivity."""
from pathlib import Path
from statistics import NormalDist
from itertools import combinations
import csv,math,io,hashlib,sys
from extract import fields
D=Path(__file__).resolve().parent
R=D.parents[2]/'projects/CP-02'
P=D.parent/'benefit_overlap/tables'
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def txt(rows):
    data=io.StringIO()
    csv.writer(data,lineterminator='\n').writerows(rows)
    return data.getvalue()
def check(x,msg):
    if not x:raise ValueError(msg)
def verify():
    for name in ('inputs.sha256','subset.sha256'):
        for row in (D/name).read_text().splitlines():
            sig,file=row.split()
            check(hashlib.sha256((D/file).read_bytes()).hexdigest()==sig,file)
def matched(rows,original):
    base={r['GEO_ID']:r for r in original}
    check(len(base)==len(original)==206,'count')
    by={t:{} for t in base}
    for r in rows:
        check(list(r)==fields,'replicate fields')
        t,k=r['GEOID'],r['ORDER']
        check(t in by and k not in by[t] and k in ('1','3','10'),'key')
        by[t][k]=[int(r[f]) for f in fields[2:]]
    report=[['tract','B08201_all','B25044_all','B08201_no_car','B25044_owner','B25044_renter','difference']]
    weights={}
    for t,u in by.items():
        check(len(u)==3,'missing')
        n,a=int(base[t]['B08201_E001']),int(base[t]['B08201_E002'])
        totals=[x+y for x,y in zip(u['3'],u['10'])]
        check(u['3'][0]>=0 and u['10'][0]>=0 and all(0<=v<=s for v,s in zip(totals,u['1'])),'bounds')
        report.append([t,n,u['1'][0],a,u['3'][0],u['10'][0],totals[0]-a])
        check((n,a)==(u['1'][0],totals[0]),'published crosswalk')
        if n:weights[t]=totals
    return weights,report

def network(weights):
    tr={r['GEO_ID']:r for r in read(R/'tracts.csv')}
    sites=read(R/'partners.csv')
    ref={r['tract']:r for r in read(R/'results/minutes.csv')}
    check(set(ref)==set(weights) and len(ref)==201,'reference tracts')
    inc={};base=0
    for t in weights:
        cover=set()
        for r in sites:
            k=r['id']
            x,y=[float(r[u])-float(tr[t][u]) for u in ['lon','lat']]
            minutes=10+3.125*math.sqrt((83*x)**2+(111*y)**2)
            check(abs(minutes-float(ref[t][k]))<=5.1e-9,'time')
            if r['day']=='1' and minutes<=30:cover.add(k)
        if any(s.startswith('H') for s in cover):base+=weights[t][0]
        elif cover:inc[t]=' '.join(sorted(cover))
    check(base==3283,'current')
    check(inc=={r['GEO_ID']:r['options'] for r in read(P/'incremental.csv')},'membership')
    check(not any('A' in x and 'C' in x for x in inc.values()),'AC intersection')
    costs={r['id']:int(r['cost_usd']) for r in sites if r['role']=='option'}
    plans={'+'.join(g) or 'none':sum(costs[k] for k in g) for i in range(6) for g in combinations(sorted(costs),i) if sum(costs[k] for k in g)<=90000}
    check(len(plans)==15 and max(len(x.split('+')) for x in plans)<=2,'plans')
    return inc,plans

def cap2(x,y,shared,k):
    check(k>=0 and 0<=shared<=min(x,y),'capacity')
    return min(x+y-shared,2*k,k+min(x,y))
def scores(weights,inc,plans,r,k):
    counts={s:sum(weights[t][r] for t,options in inc.items() if s in options) for s in 'ABCDE'}
    out={'none':0}
    for p in plans:
        if p=='none':continue
        if len(p)==1:out[p]=min(k,counts[p]);continue
        a,b=p.split('+')
        overlap=sum(weights[t][r] for t,u in inc.items() if a in u and b in u)
        out[p]=cap2(counts[a],counts[b],overlap,k)
    b_only=sum(weights[t][r] for t,u in inc.items() if 'B' in u and 'C' not in u)
    return (counts['A'],counts['C'],b_only),out
def limits(data):
    check(len(data)==81,'replicates')
    x=data[0];se=math.sqrt(sum((z-x)**2 for z in data[1:])/20)
    wide=NormalDist().inv_cdf(1-.10/6)*se
    return [x,se,1.645*se,x-1.645*se,x+1.645*se,x-wide,x+wide]
def fmt(x):return ('%.6f'%x) if isinstance(x,float) else x
def build():
    verify()
    weights,report=matched(read(D/'b25044.csv'),read(R/'tracts.csv'))
    inc,plans=network(weights)
    comp=[['series','A','C','B_excluding_C','K_minus_B_excluding_C','AC_minus_BC',*plans]]
    for r in range(81):
        (a,c,b),s=scores(weights,inc,plans,r,3000)
        if not r:check({row['plan']:int(row['distinct']) for row in read(P/'primary.csv')}==s,'prior results')
        comp.append([r,a,c,b,3000-b,s['A+C']-s['B+C'],*[s[p] for p in plans]])
    margins=[['measure','point','se','moe90','lo90','hi90','lo_family90','hi_family90']]
    for j in range(1,5):
        stats=limits([row[j] for row in comp[1:]])
        margins.append([comp[0][j]]+list(map(fmt,stats)))
    precision=[['measure','point','squared_deviation_sum','sdr_se_diagnostic']]
    for j in range(5,len(comp[0])):
        x=comp[1][j]
        ss=sum((r[j]-x)**2 for r in comp[2:])
        precision.append([comp[0][j],x,ss,fmt(math.sqrt(ss/20))])
    grid=[['per_site','A+C','B+C','difference','winner','uncapped','A_above','C_below','B_outside_C_below','all_three','envelope_lo','envelope_hi']]
    p=comp[1][3]
    for k in sorted({*range(2000,4001,100),p-1,p,p+1}):
        _,s=scores(weights,inc,plans,0,k)
        w=min(plans,key=lambda x:(-s[x],plans[x],x))
        ok=[int(float(margins[1][-2])>k),int(float(margins[2][-1])<k),int(float(margins[3][-1])<k)]
        endpoints=['','']
        if ok[1]:
            endpoints=[fmt(min(k,float(margins[1][a]))-min(k,float(margins[3][b]))) for a,b in [(-2,-1),(-1,-2)]]
        grid.append([k,s['A+C'],s['B+C'],s['A+C']-s['B+C'],w,k-p,*ok,int(all(ok)),*endpoints])
    return {name+'.csv':txt(rows) for name,rows in [('crosswalk',report),('bounds',margins),('precision',precision),('capacity',grid)]}
if __name__=='__main__':
    for name,data in build().items():
        if sys.argv[1:]==['--write']:
            with (D/name).open('x') as f:f.write(data)
        else:check((D/name).read_bytes()==data.encode(),name)
        print(name,len(data.splitlines())-1)
