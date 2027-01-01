"""D01. Aggregate cells and selection losses only. Requires no external service."""
import csv
import hashlib
import math
import sys
from collections import defaultdict, deque
from fractions import Fraction as F
from itertools import product
from pathlib import Path

BASE=Path(__file__).resolve().parent
M='../access/robust/'
C='../access/contact_limits/'
P='../reading_d01/results/'


def read(path):
    with (BASE/path).open(encoding='utf8',newline='') as handle:
        return list(csv.DictReader(handle))


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def frozen():
    manifest=BASE/'inputs.sha256'
    require(hashlib.sha256(manifest.read_bytes()).hexdigest()==
            (BASE/'frozen.txt').read_text().splitlines()[1].split()[0],'manifest')
    for line in manifest.read_text().splitlines():
        digest,path=line.split('  ',1)
        require(hashlib.sha256((BASE/path).read_bytes()).hexdigest()==digest,path)


def limit(arcs, chosen, sign):
    """Extremize a designated arc via residual paths starting from a feasible count."""
    start,end,low,at,high=arcs[chosen]
    if sign==1:
        src,dst,remaining=end,start,high-at
    else:
        src,dst,remaining=start,end,at-low
    graph=defaultdict(dict)
    for label,(u,v,lo,n,hi) in arcs.items():
        require(0<=lo<=n<=hi,'invalid band')
        if label!=chosen:
            graph[u][v]=hi-n
            graph[v][u]=n-lo
    while remaining>0:
        pred={src:None}
        todo=deque([src])
        while todo and dst not in pred:
            u=todo.popleft()
            for v,amount in graph[u].items():
                if amount and v not in pred:
                    pred[v]=u
                    todo.append(v)
        if dst not in pred:
            break
        path=[]
        v=dst
        while v!=src:
            path.append((pred[v],v))
            v=pred[v]
        delta=min([remaining]+[graph[u][v] for u,v in path])
        for u,v in path:
            graph[u][v]-=delta
            graph[v][u]+=delta
        at+=sign*delta
        remaining-=delta
    return at


def counts(r):
    n=int(r['B28001_E001'])
    require(n==int(r['B28002_E001'])==int(r['B28003_E001']) and n>=0,'base')
    if n==0:
        return None
    def field(table,line):
        value=int(r[f'B2800{table}_E{line:03}'])
        delta=int(r[f'B2800{table}_M{line:03}'])//4
        return max(0,value-delta),value,min(n,value+delta)
    d1,d2,t=field(1,11),field(3,6),field(3,2)
    d=(max(d1[0],d2[0]),d1[1],min(d1[2],d2[2]))
    q,g=field(2,3),field(2,4)
    v=tuple(map(sum,zip(field(2,12),field(2,13))))
    w,c,z=[field(3,x) for x in (3,4,5)]
    require(d1[1]==d2[1] and n==d[1]+t[1]==g[1]+q[1]+v[1] and
            t[1]==w[1]+c[1]+z[1],'partition')
    x=d[1]+c[1]-g[1]
    u=n-c[1]
    require(x==(q[1]-w[1])+(v[1]-z[1]) and x+u==d[1]+n-g[1],'joint')
    arcs={'T':('src','yes',*t), 'D':('src','no',*d),
          'C':('yes','broad',*c), 'W':('yes','dial',*w), 'Z':('yes','none',*z),
          'X':('no','joint',0,x,n), 'NG':('no','broad',0,g[1]-c[1],n),
          'NQ':('joint','dial',0,q[1]-w[1],n),'NV':('joint','none',0,v[1]-z[1],n),
          'G':('broad','sink',*g), 'Q':('dial','sink',*q),'V':('none','sink',*v)}
    return dict(N=n,D=d[1],H=n-g[1],X=x,U=u,X_min=limit(arcs,'X',-1),
                X_max=limit(arcs,'X',1),U_min=n-limit(arcs,'C',1),U_max=n-limit(arcs,'C',-1))


def evaluate(bands,selected):
    """One endpoint's maximum loss. Values scaled by one common denominator."""
    active=set(selected)
    adversary=[lo if i in active else hi for i,(lo,hi) in enumerate(bands)]
    return sum(sorted(adversary,reverse=True)[:len(active)])-sum(adversary[i] for i in active)


def thresholds(bands,k):
    """All attainable kth thresholds lie in this finite superset."""
    highs=sorted((pair[1] for pair in bands),reverse=True)
    lower=highs[2*k-1] if len(bands)>=2*k else min(x[0] for x in bands)
    upper=highs[k-1]
    for t in sorted({v for pair in bands for v in pair if lower<=v<=upper}):
        baseline=k*t+sum(max(0,b-t) for a,b in bands)
        weights=tuple(a+max(0,b-t)-max(0,a-t) for a,b in bands)
        yield t,baseline,weights


def nondominated(states):
    # With equal gains retain the lexicographically smallest index tuple.
    result=[]
    for item in sorted(states,key=lambda x:(-x[0],-x[1],x[2])):
        if not result or item[1]>result[-1][1]:
            result.append(item)
    return result


def frontier(x,y,k):
    # An item strictly dominated by k available items cannot enter an optimum
    # under the sum-of-losses second criterion. Keep ties for exact ID ordering.
    xs=sorted(range(len(x)),key=lambda i:(-x[i],-y[i],i))
    keep=[]
    for i in xs:
        if sum(y[j]>=y[i] and (x[j],y[j])!=(x[i],y[i]) for j in keep)<k:
            keep.append(i)
    dp=[[(0,0,())]]+[[] for _ in range(k)]
    for i in sorted(keep):
        for m in range(k,0,-1):
            extra=[(a+x[i],b+y[i],s+(i,)) for a,b,s in dp[m-1]]
            dp[m]=nondominated(dp[m]+extra)
    return dp[k]


def choose(bx,bu,k):
    require(len(bx)==len(bu) and 0<k<=len(bx),'capacity')
    opts=[]
    for bands in (bx,bu):
        cand=[]
        for t,base,weights in thresholds(bands,k):
            ids=tuple(sorted(sorted(range(len(weights)),key=lambda i:-weights[i])[:k]))
            cand.append((base-sum(weights[i] for i in ids),ids,t,base,weights))
        opts.append(sorted(cand))
    best=None
    pairs=tried=0
    for (lx,sx,tx,cx,x),(lu,su,tu,cu,u) in product(*opts):
        pairs+=1
        if best and (max(lx,lu),lx+lu)>best[:2]:
            continue
        tried+=1
        for a,b,ids in frontier(x,u,k):
            z=(max(cx-a,cu-b),cx-a+cu-b,ids)
            if best is None or z<best:
                best=z
    leaders=(opts[0][0][1],opts[1][0][1],best[2])
    losses=[evaluate(bands,best[2]) for bands in (bx,bu)]
    require(best[:2]==(max(losses),sum(losses)),'threshold mismatch')
    return leaders,pairs,tried


def fmt(x):
    return format(float(x),'.6f')


def run():
    frozen()
    frames={'NW':{},'Marion':{}}
    controls=[]
    totals=[]
    for r in read(M+'tract_counts.csv'):
        g=r['GEO_ID']
        county=g.split('US')[1][:5]
        require(county in ('18089','18091','18127','18097'),'scope')
        bucket=frames['Marion' if county=='18097' else 'NW']
        require(g not in bucket,'duplicate')
        bucket[g]=counts(r)
    old={r['GEO_ID']:r for r in read(M+'tables/bounds.csv')
         if r['model']=='nested' and F(r['width'])==F(1,4)}
    prior={(r['GEO_ID'],r['mode']):r for r in read(C+'stress/endpoints.csv')}
    recalled=read(C+'stress/risk.csv')
    screened=read(P+'decisions.csv')
    nw=frames['NW']
    for row in read(P+'frame.csv'):
        p=nw[row['tract']] or dict(N=0,D=0,H=0)
        require(tuple(int(row[k]) for k in ('n','d','h'))==tuple(p[k] for k in ('N','D','H')),'frame')
    eligibility=[]
    for r in read(P+'summary.csv'):
        if r['benchmark']=='inclusive' and r['screen'] in ('point','local','strict','large'):
            selected=sorted(a['tract'] for a in screened if a['benchmark']=='inclusive'
                            and a['screen']==r['screen'] and a['result']=='pass_both')
            require(selected==sorted(r['ids'].split()),'screen')
            eligibility.append(dict(screen=r['screen'],passed=len(selected),
                                    shortfall=max(0,10-len(selected))))
            if r['screen']=='local':
                local=selected
    tables=dict(totals=totals,controls=controls,eligibility=eligibility,cells=[],scores=[],search=[])
    for label,source in frames.items():
        data={g:v for g,v in source.items() if v}
        ids=sorted(data)
        sums={k:sum(p[k] for p in data.values()) for k in ('N','D','H','X','U')}
        saved=next(r for r in read(M+'tables/frames.csv') if r['frame']==label)
        totals.append(dict(frame=label,total_tracts=len(source),eligible=len(ids),**sums))
        require(len(source)==int(saved['tracts']) and len(ids)==int(saved['eligible']) and
                all(sums[k]==int(saved[k]) for k in 'NDHX'),'region')
        scale=math.lcm(*(p['N'] for p in data.values()))
        def val(p,k):
            return p[k]*min(100,p['N'])*(scale//p['N'])
        for g in ids:
            p=data[g]
            tables['cells'].append(dict(frame=label,GEO_ID=g,**p))
            require(all(int(old[g][k])==p[k] for k in ('N','D','H','X','X_min','X_max')),'bounds')
            for mode in ('point','fixed'):
                r=prior[g,mode]
                for end,key in (('low','X_min'),('high','X_max')):
                    require(F(r[end])==F(val(p,key if mode=='fixed' else 'X'),scale),'endpoints')
        scenarios={}
        rules={}
        for mode in ('point','fixed'):
            def get(k):
                a,b=(k,k) if mode=='point' else (k+'_min',k+'_max')
                return tuple((val(data[g],a),val(data[g],b)) for g in ids)
            bx,bu=get('X'),get('U')
            scenarios[mode]=(bx,bu)
            leaders,pairs,tried=choose(bx,bu,10)
            for name,chosen in zip(('X','U','both_tasks'),leaders):
                rules[mode+'_'+name]=chosen
            tables['search'].append(dict(frame=label,mode=mode,threshold_pairs=pairs,visited=tried))
            for row in recalled:
                if row['frame']==label and row['mode']==mode:
                    member=tuple(sorted(ids.index(g) for g in row['selection'].split()))
                    loss=evaluate(bx,member)
                    require(F(loss,scale)==F(row['exact_regret']),'old loss')
                    if row['rule']=='minimax':
                        require(loss==evaluate(bx,leaders[0]),'old minimum')
                    if row['rule']=='original':
                        rules['original']=member
        if label=='NW':
            rules['marginal_local']=tuple(ids.index(g) for g in local)
        for row in read(C+'results/replay.csv'):
            if row['frame']==label:
                chosen=next(r['selection'].split() for r in recalled if r['frame']==label and
                            r['rule']==row['rule'] and r['mode']=='point')
                require(sum(data[g]['X'] for g in chosen)==int(row['full_count']),'prior counts')
        controls.append(dict(frame=label,old_X_ranges=len(data),old_score_ranges=2*len(data),
                             old_risk_rows=sum(a['frame']==label and a['mode'] in scenarios for a in recalled),
                             old_ten_totals=3,marginal_frame=len(source) if label=='NW' else 0))
        for mode,(bx,bu) in scenarios.items():
            for name,s in rules.items():
                require(len(s)==len(set(s))==10,'membership')
                x,u=(F(evaluate(b,s),scale) for b in (bx,bu))
                px,pu=(F(sum(b[i][0] for i in s),scale) for b in scenarios['point'])
                tables['scores'].append(dict(frame=label,mode=mode,choice=name,loss_X=fmt(x),
                     loss_U=fmt(u),larger=fmt(max(x,u)),at_point_X=fmt(px),at_point_U=fmt(pu),
                     changed_from_X=len(set(s)-set(rules[mode+'_X'])),
                     changed_from_U=len(set(s)-set(rules[mode+'_U'])),
                     exact_X=x,exact_U=u,ids=' '.join(ids[i] for i in s)))
    return tables


def generate(path):
    tables=run()
    path.mkdir(exist_ok=False)
    for name,records in tables.items():
        with (path/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(records)


if __name__=='__main__':
    if len(sys.argv)!=2 or Path(sys.argv[1]).name!=sys.argv[1] or sys.argv[1] in ('','..'):
        sys.exit('Specify an unused local folder.')
    generate(BASE/sys.argv[1])
