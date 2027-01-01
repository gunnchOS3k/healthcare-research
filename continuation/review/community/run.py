"""Independent methods checks on local, read-only educational datasets."""
import argparse
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import sqrt, lcm
from pathlib import Path

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[2]/'projects'
D02=BASE/'PH-01'
G09=BASE/'CP-02'
D01=BASE/'PH-02'


def require(test,label):
    if not test:
        raise ValueError(label)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def write(path,header,rows):
    with path.open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)


def geo(row):
    return float(row['lat']),float(row['lon'])


def km(a,b):
    return sqrt(((a[0]-b[0])*111)**2+((a[1]-b[1])*83)**2)


@dataclass
class Population:
    n:list
    x:list
    margin:list
    county:list

    def __post_init__(self):
        self.pools=[]
        self.lower=[]
        upper=[]
        require(len(self.n)==len(self.x)==len(self.margin)==len(self.county),'Vector size')
        for n,x,m in zip(self.n,self.x,self.margin):
            require(0<=x<=n and m>=0,'Invalid count or margin')
            self.lower.append(max(0,x-m))
            upper.append(min(n,x+m))
        for county in sorted(set(self.county)):
            ids=[i for i,g in enumerate(self.county) if g==county]
            reserve=sum(self.x[i]-self.lower[i] for i in ids)
            self.pools.append((ids,reserve))
        self.slack=[b-a for a,b in zip(self.lower,upper)]

    def support(self,c):
        """Maximize linear functional by county within calibrated count intervals."""
        require(len(c)==len(self.n),'Coefficient length')
        score=sum(a*b for a,b in zip(c,self.lower))
        for ids,need in self.pools:
            for i in sorted(ids,key=c.__getitem__,reverse=True):
                used=min(need,self.slack[i])
                score+=used*c[i]
                need-=used
                if need==0:
                    break
            require(need==0,'Infeasible population')
        return score


def source():
    a=read(D02/'tracts.csv')
    b={r['GEO_ID']:r for r in read(D01/'tracts.csv')}
    require(len(a)==len(b)==206 and {r['GEO_ID'] for r in a}==set(b),'Universe')
    require(a==read(G09/'tracts.csv'),'Vehicle files')
    for r in a:
        v=b[r['GEO_ID']]
        require(geo(r)==geo(v) and all(r['B08201_'+suffix]==v['B28001_'+suffix]
                                      for suffix in ('E001','M001')),'D01 mismatch')
    rows=[r for r in a if int(r['B08201_E001'])]
    require(len(rows)==201,'Tract support')
    p=Population(*[[int(r['B08201_'+s]) for r in rows] for s in ('E001','E002','M002')],
                 [r['GEO_ID'][9:14] for r in rows])
    points=list(map(geo,rows))
    hubs=[]
    for r in read(D02/'households.csv'):
        if r['GEO_ID'].startswith('050'):
            group=[i for i,c in enumerate(p.county) if c==r['GEO_ID'][-5:]]
            n=sum(p.n[i] for i in group)
            require(n==int(r['B08201_E001']) and sum(p.x[i] for i in group)==int(r['B08201_E002']),
                    'County weights')
            hubs.append(tuple(round(sum(points[i][j]*p.n[i] for i in group)/n,2) for j in (0,1)))
    sites={r['id']:r for r in read(G09/'partners.csv')}
    require(len(hubs)==3 and sorted(hubs)==sorted(geo(r) for r in sites.values() if r['role']=='existing' and r['day']=='1'),
            'Hubs')
    reps={r['GEO_ID']:[int(r[f'Var_Rep{j}']) for j in range(1,81)]
          for r in read(ROOT/'../../community/replicates.csv') if r['table']=='B28001' and r['line']=='1'}
    require(set(reps)==set(b),'Replicate geography')
    return p,points,hubs,sites,list(zip(*(reps[r['GEO_ID']] for r in rows)))


def ratio_moe(n,reps,idx):
    require(len(reps)==80 and all(len(r)==len(n) and sum(r)>0 for r in reps),'Replicate count')
    def pct(count):
        return 100*sum(count[i] for i in idx)/sum(count)
    point=pct(n)
    return point,1.645*sqrt(sum((pct(r)-point)**2 for r in reps)/20)


def bands(dist,a,b,radius=1):
    require(a<b and radius>=0,'Bad distance band')
    lower=set()
    middle=set()
    upper=set()
    for i,d in enumerate(dist):
        lo=max(0,d-radius)
        hi=d+radius
        if a<lo and hi<=b:
            lower.add(i)
        if a<d<=b:
            middle.add(i)
        if hi>a and lo<=b:
            upper.add(i)
    return lower,middle,upper


def routes(p,points,hubs,reps,out):
    nearest=[min(km(point,h) for h in hubs) for point in points]
    baseline=read(D02/'results/scenarios.csv')
    require(len(baseline)==12,'Missing D02 settings')
    for r in baseline:
        speed=45 if r['mode']=='car' else 24
        ids=[i for i,d in enumerate(nearest)
             if d<=speed*(int(r['cutoff_min'])-int(r['wait_min']))/75]
        require([len(ids),sum(p.n[i] for i in ids),sum(p.x[i] for i in ids)]==
                [int(r[k]) for k in ('eligible_tracts','households','no_vehicle')],'D02 mismatch')
    rows=[]
    for f,(mode,a,b) in product((1,1.25,1.5),[('car',-1,22.5),('short',-1,8),('long',-1,4),('lost',4,8)]):
        low,mid,high=bands(nearest,a/f,b/f)
        point,moe=ratio_moe(p.n,reps,mid)
        def bound(mask,sign):
            return sign*p.support([sign*int(i in mask) for i in range(len(points))])
        rows.append([f,mode,len(low),len(mid),len(high),round(point,6),round(moe,6),
                     sum(p.x[i] for i in mid),bound(mid,-1),bound(mid,1),bound(low,-1),bound(high,1)])
    write(out/'D02.csv','factor measure certain_tracts point_tracts possible_tracts households_pct conditional_moe_pp no_vehicle weights_min weights_max joint_min joint_max',rows)


@dataclass
class Plan:
    key:str
    cost:int
    ids:set
    base:int
    added:int
    duplicate:int
    homes:int
    floor:Fraction


def plans(p,points,sites,window,minutes,factor,wait):
    reach={k:{i for i,pt in enumerate(points) if km(pt,geo(r))*factor<=(minutes-wait)*0.4}
           for k,r in sites.items() if r[window]=='1'}
    opts=sorted(k for k in reach if int(sites[k]['cost_usd']))
    base={i for k in reach if k not in opts for i in reach[k]}
    def count(mask):
        return sum(p.x[i] for i in mask)
    for bits in product((0,1),repeat=len(opts)):
        chosen=[k for k,t in zip(opts,bits) if t]
        cost=sum(int(sites[k]['cost_usd']) for k in chosen)
        added={i for k in chosen for i in reach[k]}-base
        duplicate=sum(count(reach[k]-base) for k in chosen)-count(added)
        floor=min(Fraction(count(set(group)&(added|base)),count(group)) for group,_ in p.pools)
        yield Plan('+'.join(chosen) or 'none',cost,added,count(base),count(added),duplicate,
                   sum(p.n[i] for i in added),floor)


def check_plans(table):
    originals=read(G09/'results/plans.csv')
    decisions=read(G09/'results/decisions.csv')
    require(len(originals)==len(table)==144 and len(decisions)==72,'Missing plans')
    for r in originals:
        a=table[r['window'],int(r['cutoff_min']),r['plan']]
        require([a.cost,a.base,a.added,a.homes,a.duplicate,a.base+a.added]==
                [int(r[k]) for k in ('cost_usd','base_no_vehicle','added_no_vehicle','added_households',
                                     'duplicate_no_vehicle','final_no_vehicle')],'G09 mismatch')
    for r in decisions:
        def rank(a):
            scores=dict(added_no_vehicle=a.added,added_households=a.homes,
                        per_10k=Fraction(a.added,a.cost or 1),floor_pct=a.floor)
            return -scores[r['objective']],-a.added,a.cost,a.key
        eligible=[a for (w,t,k),a in table.items() if w==r['window'] and t==int(r['cutoff_min'])
                  and a.cost<=int(r['budget_usd'])]
        require(min(eligible,key=rank).key==r['plan'],'G09 decision mismatch')


def regret(p,choices,quarter,objective):
    den=[a.cost//5000 or 1 for a in choices] if objective=='efficiency' else [1]*len(choices)
    scale=lcm(*den)
    divisor=scale*(2 if objective=='efficiency' else 4)
    scores={}
    detail={}
    for a,d in zip(choices,den):
        mult=scale//d
        intercept=mult*quarter*a.homes
        coeff=[mult*(4-quarter)*int(i in a.ids) for i in range(len(p.n))]
        detail[a.key]=intercept,coeff
        scores[a.key]=intercept+mult*(4-quarter)*a.added
    def gap(x,y):
        ay,cy=detail[y]
        ax,cx=detail[x]
        return ay-ax+p.support([b-a for a,b in zip(cx,cy)])
    shortfall={a:max((gap(a,b),b) for b in detail) for a in detail}
    ordered=sorted(choices,key=lambda a:(-scores[a.key],-a.added,a.cost,a.key))
    return [a.key for a in ordered],scores,shortfall,divisor


def allocation(p,points,sites,out):
    baseline={}
    rows=[]
    summary=[]
    for window,t in product(('day','evening'),(20,30,45)):
        cases={}
        for f,w in product((1,1.25,1.5),(10,20)):
            options=list(plans(p,points,sites,window,t,f,w))
            if (f,w)==(1.25,10):
                baseline.update({(window,t,a.key):a for a in options})
            cases[f,w]=[a for a in options if a.cost<=90000]
        for q,objective in product((0,1),('reach','efficiency')):
            across={}
            prefix=[window,t,q/4,objective]
            for (f,w),opts in cases.items():
                order,score,risk,div=regret(p,opts,q,objective)
                choice=min(order,key=lambda key:risk[key][0])
                best=order[0]
                for k in order:
                    across.setdefault(k,[]).append((*risk[k],f,w))
                if (f,w)==(1.25,10):
                    reference=order
                rows.append([*prefix,f,w,best,round(score[best]/div,6),risk[best][1],
                             round(risk[best][0]/div,6),choice,round(risk[choice][0]/div,6)])
            first=reference[0]
            worst={k:max(v) for k,v in across.items()}
            robust=min(reference,key=lambda k:worst[k][0])
            summary.append([*prefix,first,round(worst[first][0]/div,6),robust,
                            round(worst[robust][0]/div,6),*worst[robust][1:]])
    check_plans(baseline)
    h='window cutoff_min with_vehicle_credit objective '
    write(out/'G09.csv',h+'factor wait point_plan point_score challenger point_regret minimax_plan minimax_regret',rows)
    write(out/'committed.csv',h+'reference reference_regret committed committed_regret challenger factor wait',summary)


def run(out):
    for line in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        expected,path=line.split()
        require(sha256((ROOT/path).read_bytes()).hexdigest()==expected,'Frozen input changed '+path)
    p,pts,hubs,sites,reps=source()
    out.mkdir(parents=True,exist_ok=True)
    routes(p,pts,hubs,reps,out)
    allocation(p,pts,sites,out)
    print('Matched 206 source rows, 201 populated, 3 hubs, 12 D02 settings, 144 plans and 72 decisions.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results')
    run(parser.parse_args().output)
