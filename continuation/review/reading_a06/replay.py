"""A06. Shared night posts for simulated launch windows."""
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import csv
import sys
from baseline import ABC, HERE, checks, original, prior, require, sources


def posts(t,starts,local,duration):
    backfill=''.join(i for i in ABC if i in starts and starts[i]<=t and i not in local)
    startup=''.join(i for i in ABC if i in starts and starts[i]<=t<starts[i]+duration)
    return backfill,startup,len(backfill)+len(startup)


def launch(release,rank,local,duration,pool,dispatch):
    require(duration>0 and pool>=1 and len(local)==2 and len(set(local))==2 and set(local)<=set(ABC),
            'night roster')
    ready=dict(zip(ABC,release))
    candidates=[i for i in rank if (1+(i not in local))<=pool]
    cutoff=max(release)+len(ABC)*duration
    if dispatch=='rank':
        starts={}
        for t in range(cutoff+1):
            for i in candidates:
                if i in starts or ready[i]>t:
                    continue
                if posts(t,{**starts,i:t},local,duration)[2]<=pool:
                    starts[i]=t
            if len(starts)==len(candidates):
                break
    else:
        require(dispatch=='earliest','unknown dispatch')
        options=[]
        for order in permutations(candidates):
            path={}
            t=0
            for i in order:
                t=max(t,ready[i])
                while t<=cutoff and posts(t,{**path,i:t},local,duration)[2]>pool:
                    t+=1
                require(t<=cutoff,'no feasible start for a schedulable team')
                path[i]=t
            options.append(path)
        starts=min(options,key=lambda p:(max(p.values()),sum(p.values()),tuple(p[i] for i in candidates)))
    require(set(starts)==set(candidates),'incomplete schedule')
    for t in range(max(starts.values())+duration+1):
        require(posts(t,starts,local,duration)[2]<=pool,'overbooking')
    return starts


def amounts(starts,release,prefix):
    first=''.join(i for i in ABC if starts.get(i)==min(starts.values()))
    metrics={i:starts.get(i,'') for i in ABC}
    full=len(starts)==3
    metrics.update(first=first,last=max(starts.values()) if full else '',
                   wait=sum(starts.values()) if full else '',
                   extra_delay=max(starts.values())-max(release) if full else '')
    return {prefix+'_'+k:v for k,v in metrics.items()}


def compare(inputs):
    signature=Counter((r,a,b) for m,r,a,b in inputs)
    ids={s:idx for idx,s in enumerate(signature,1)}
    mapping=[]
    for m,r,a,b in inputs:
        mapping.append(dict(A_confirmed=m[0],B_confirmed=m[1],C_confirmed=m[2],group=ids[r,a,b],
                            rank=r,score_A=a[0],score_B=a[1],score_C=a[2],minimum_A=b[0],
                            minimum_B=b[1],minimum_C=b[2],eligibility_gain=max(a)-max(b)))
    pairs=[]; summary=[]; trace=[]
    primary=mapping[0]['group']
    for local,pool,duration,rule in product(('AB','AC','BC'),range(1,5),range(1,5),('rank','earliest')):
        knobs=dict(local_nights=local,pool=pool,startup_weeks=duration,dispatch=rule)
        counts=Counter()
        gaps=[]
        for (rank,a,b),n in signature.items():
            group=ids[rank,a,b]
            plans=[launch(rel,rank,local,duration,pool,rule) for rel in (a,b)]
            x,y=plans
            blocked=''.join(i for i in ABC if i not in x)
            require(set(x)==set(y),'unequal coverage')
            data={**amounts(x,a,'score'),**amounts(y,b,'minimum')}
            gain=wait_gain=''
            if not blocked:
                gain=max(x.values())-max(y.values())
                wait_gain=sum(x.values())-sum(y.values())
                gaps.append(gain)
                counts['faster' if gain>0 else 'slower' if gain<0 else 'tie']+=n
                counts['any_delay_score']+=n*int(data['score_extra_delay']>0)
                counts['any_delay_minimum']+=n*int(data['minimum_extra_delay']>0)
            else:
                counts['held']+=n
            for arm in ('score','minimum'):
                counts[arm+'_leader_first']+=n*int(rank[0] in data[arm+'_first'])
            pairs.append(dict(**knobs,group=group,profiles=n,rank=rank,held=blocked or 'none',
                              eligibility_gain=max(a)-max(b),**data,last_gain=gain,wait_gain=wait_gain))
            if group==primary and local=='AB':
                for label,release,plan in zip(('score','minimum'),(a,b),plans):
                    for t in range(max(plan.values())+duration+1):
                        standby,temp,used=posts(t,plan,local,duration)
                        trace.append(dict(**knobs,day_priority=label,week=t,
                          eligible=''.join(i for i,z in zip(ABC,release) if z<=t),
                          launched=''.join(i for i in ABC if plan.get(i)==t),
                          ongoing_substitute=standby,temporary=temp,used=used,free=pool-used,
                          held=blocked or 'none'))
        require(sum(counts[k] for k in ('faster','slower','tie','held'))==330,'profile grid')
        summary.append(dict(**knobs,profiles=330,held=counts['held'],minimum_faster=counts['faster'],
            same_last=counts['tie'],minimum_slower=counts['slower'],
            least_gain=min(gaps,default=''),largest_gain=max(gaps,default=''),
            score_delayed=counts['any_delay_score'] if gaps else '',
            minimum_delayed=counts['any_delay_minimum'] if gaps else '',
            score_leader_first=counts['score_leader_first'],minimum_leader_first=counts['minimum_leader_first']))
    return dict(mapping=mapping,comparisons=pairs,summary=summary,trace=trace)


def printed():
    # Public counts, journal references and locators in sources.md.
    return [dict(pmid=pmid,source=table,group=label,count=x,denominator=n,pct=f'{100*x/n:.4f}')
        for pmid,table,label,x,n in [
          (43202030,'abstract','primary_data',49,111),
          (43202030,'abstract','other_peer_reviewed',75-49,111),
          (43202030,'abstract','gray_literature',36,111),
          (25889076,'Table 1','unit_1_designated',6,42),
          (25889076,'Table 1','unit_2_designated',9,48),
          (25889076,'survey','initial',60,90),
          (25889076,'survey','follow_up',63,81),
          (25889076,'survey','longitudinal_among_still_eligible',43,52)]]


def run(out):
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        h,name=line.split(maxsplit=1)
        require(sha256((HERE/name).read_bytes()).hexdigest()==h,name)
    org,staff,tech=sources()
    first=original(org,staff,tech)
    later,inputs=prior(org)
    require(checks(tech,2,95,0,'Both')==[3,0,0,0,1,1,1],'digital prerequisites')
    tables={'controls':first+later,'external':printed(),**compare(inputs)}
    out.mkdir()
    for name,rows in tables.items():
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        print(name,len(rows))


if __name__=='__main__':
    run(HERE/(sys.argv[1] if len(sys.argv)==2 else 'fresh'))
