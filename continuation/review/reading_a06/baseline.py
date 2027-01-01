"""Independent checks of two earlier exercises. ABC are synthetic labels."""
from collections import Counter
import csv
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

HERE=Path(__file__).resolve().parent
OLD=Path('../../readiness')
LATER=Path('../launch_support/results')
ABC='ABC'
FIX=('None','Support','Restore','Both')


def require(ok,issue):
    if not ok:
        raise ValueError(issue)


def read(name):
    with (HERE/name).open(newline='') as f:
        return list(csv.DictReader(f))


def check(name,records):
    left=Counter(tuple(r.values()) for r in read(name))
    right=Counter(tuple(str(x) for x in r) for r in records)
    require(left==right,(name,list((left-right).items())[:1],list((right-left).items())[:1]))
    return dict(file=str(name),matched_rows=len(records))


def sources():
    result=[]
    for group,filename in (('HS-03','teams'),('HW-04','roster'),('DH-04','network')):
        data=read(OLD/group/'inputs'/(filename+'.csv'))
        require([r['team'] for r in data]==list(ABC),group)
        result.append({r['team']:{k:int(v) for k,v in r.items() if k!='team'} for r in data})
    org,staff,tech=result
    require(all(r['eligible']==r['quality_checked']==100 for r in org.values()),'expected hundred-person grid')
    require(all(r['total']==100 for r in tech.values()),'expected hundred test grid')
    require([staff[i]['night'] for i in ABC]==[1,1,0] and
            all(staff[i]['day']>=1 and staff[i]['evening']>=1 for i in ABC),'night inventory')
    return org,staff,tech


def checks(tech,people,cut,loss,fix):
    staff={i:tech[i]['support']+int(i=='B' and fix in ('Support','Both'))>=people for i in ABC}
    link={i:tech[i]['success']-loss+5*int(i=='A' and fix in ('Restore','Both'))>=cut for i in ABC}
    eligible=[int(staff[i] and link[i]) for i in ABC]
    workload=sum(tech[i]['offline_tasks'] for i in ABC if not(staff[i] and link[i]))
    return [sum(eligible),3-sum(staff.values()),3-sum(link.values()),workload,*eligible]


def original(org,staff,tech):
    hs,score,roster,coverage,digital,combined=[],[],[],[],[],[]
    def ranking(scores,ready):
        ordered=sorted(range(3),key=lambda i:-scores[i])
        first=ordered[0]+1
        chosen=next((i+1 for i in ordered if ready[i]),0)
        return [first,chosen,int(chosen>0 and first!=chosen)]
    for t,q,w,filled in product((80,85,95),(70,80,95),(25,50,75),(0,1)):
        name=f'Train {t} quality {q} weight {w} missing '+('pass' if filled else 'fail')
        times=[]; values=[]
        for i in ABC:
            a=org[i]['training_recorded']+filled*org[i]['training_missing']
            y=org[i]['quality_pass']
            weeks=max(t-a+4,q-y+4,0)//5
            times.append(weeks)
            values.append(y+(a-y)*w/100)
            score.append((name,i,float(a),float(y),values[-1],float(weeks)))
        ready=[int(x==0) for x in times]
        hs.append((name,sum(ready),max(times),*ranking(values,ready),*ready))
    for minimum,extra,absence,night in product((1,2),range(4),('None','A night','B evening'),(0,1)):
        name=f'Need {minimum} relief {extra} absent {absence} night relief {night}'
        slots=[(i,t) for t in ('day','evening','night') for i in ABC]
        gaps=[max(0,minimum-staff[i][s]+int(i+' '+s==absence)) for i,s in slots]
        queue=sorted((-level,p) for p,(i,s) in enumerate(slots) if night or s!='night'
                     for level in range(1,gaps[p]+1))
        chosen=Counter(p for level,p in queue[:extra])
        left=[n-chosen[p] for p,n in enumerate(gaps)]
        covered=[int(not any(left[j::3])) for j in range(3)]
        roster.append((name,sum(x>0 for x in left),sum(left),sum(chosen.values()),sum(covered),*covered))
        coverage.extend((name,i,s,chosen[p],left[p]) for p,(i,s) in enumerate(slots))
    for m,c,loss,fix in product((1,2,3),(90,95,99),(0,3),FIX):
        digital.append((f'Support {m} link {c} loss {loss} fix {fix}',*checks(tech,m,c,loss,fix)))
    for extra,fix,upper,w in product((0,1),FIX,(0,1),(0,2)):
        name=f'Relief {extra} fix {fix} upper {upper} weeks {w}'
        ready=[]; values=[]
        for i,passes in zip(ABC,checks(tech,2,95,0,fix)[-3:]):
            a=min(100,org[i]['training_recorded']+upper*org[i]['training_missing']+5*w)
            b=min(100,org[i]['quality_pass']+5*w)
            values.append(a+b)
            ready.append(int(passes and a>=85 and b>=80 and staff[i]['night']+extra>0))
        combined.append((name,sum(ready),*ranking(values,ready),*ready))
    verified=[]
    for name,rr in (('HS-03',hs),('scores',score),('HW-04',roster),('coverage',coverage),
                   ('DH-04',digital),('combined',combined)):
        verified.append(check(OLD/'results'/(name+'.csv'),rr))
        if name in ('HS-03','HW-04','DH-04'):
            verified.append(check(Path('../../labs')/name/'comparison.csv',rr))
    return verified


def all_paths(jobs,crews):
    """List complete non-idling schedules, each week identified by sorted team letters."""
    active=[i for i,n in zip(ABC,jobs) if n]
    if not active:
        yield ()
        return
    for group in combinations(active,min(crews,len(active))):
        remainder=tuple(n-int(i in group) for i,n in zip(ABC,jobs))
        for tail in all_paths(remainder,crews):
            yield (''.join(group),)+tail


def ends(path):
    return tuple(max((t for t,group in enumerate(path,1) if i in group),default=0) for i in ABC)


@lru_cache(None)
def fastest(jobs,crews):
    return min(all_paths(jobs,crews),key=lambda p:(sum(ends(p)),len(p),p))


def by_rank(jobs,crews,rank):
    remaining=dict(zip(ABC,jobs))
    path=[]
    while sum(remaining.values()):
        chosen=''.join(sorted([i for i in rank if remaining[i]][:crews]))
        path.append(chosen)
        for i in chosen:
            remaining[i]-=1
    return tuple(path)


def prior(org):
    summaries=[]; scores=[]; weekly=[]; profiles=[]; inputs=[]
    maxima=tuple(org[i]['training_missing'] for i in ABC)
    for (t,q),w,c in product(((85,80),(95,95)),(25,50,75),(1,2)):
        main=(t,q,w,c)
        diff=[]
        for m in product(*(range(n+1) for n in maxima)):
            a=[org[i]['training_recorded']+x for i,x in zip(ABC,m)]
            y=[org[i]['quality_pass'] for i in ABC]
            vals=[b+(x-b)*w/100 for x,b in zip(a,y)]
            rank=''.join(sorted(ABC,key=lambda i:-vals[ABC.index(i)]))
            work=[[max(0,t-x),max(0,q-b)] for x,b in zip(a,y)]
            jobs=tuple(sum((v+4)//5 for v in task) for task in work)
            paths=[by_rank(jobs,c,rank),fastest(jobs,c)]
            left,right=map(ends,paths)
            diff.append((sum(left)-sum(right),max(left)-max(right)))
            if main==(95,95,25,2):
                inputs.append((m,rank,left,right))
            if m not in ((0,0,0),maxima):
                continue
            for rule,path in zip(('score','minimum_wait'),paths):
                key=(*main,'all' if m==maxima else 'none',rule)
                finish=ends(path)
                first=next((i for i in rank if finish[ABC.index(i)]==0),'none')
                summaries.append((*key,rank[0],first,sum(finish),max(finish),*finish))
                todo=[x[:] for x in work]
                for k,i in enumerate(ABC):
                    scores.append((*key,i,a[k],y[k],*work[k],vals[k],jobs[k],rank.index(i)+1,
                                   int(jobs[k]==0),finish[k]))
                for week,group in enumerate(path,1):
                    for pos,i in enumerate(group,1):
                        remaining=todo[ABC.index(i)]
                        focus=int(not remaining[0])
                        count=min(5,remaining[focus])
                        remaining[focus]-=count
                        weekly.append((*key,week,pos,i,('training','quality')[focus],count,
                                       *remaining,int(not sum(remaining))))
        profiles.append((*main,len(diff),sum(x>0 for x,y in diff),sum(x==0<y for x,y in diff),
                        diff.count((0,0)),max(x for x,y in diff),min(y for x,y in diff),max(y for x,y in diff)))
    verified=[check(LATER/(name+'.csv'),table) for name,table in
              (('remediation',summaries),('scorecard',scores),('timeline',weekly),('profiles',profiles))]
    require(len(inputs)==330,'expected complete profile grid')
    return verified,inputs
