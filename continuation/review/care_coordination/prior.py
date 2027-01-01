"""Reconcile the original rows and lab copies independently of the pilot code."""
import csv
from hashlib import sha256
from itertools import product,combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=ROOT/'coordination'
FILES=[('SP-03','tasks','task'),('SP-05','families','family'),('SP-05','windows','slot'),
       ('EX-04','rubric','gate'),('EX-04','files','record')]


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def load():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split(maxsplit=1)
        check(sha256((HERE/name).read_bytes()).hexdigest()==digest,'Changed '+name)
    data=[]
    for project,name,key in FILES:
        src=rows(PREV/project/'inputs'/(name+'.csv'))
        check(src and len({r[key] for r in src if r[key]})==len(src),'Invalid key')
        data.append(src)
    return data


def prove(name,summary,log):
    for suffix,data in [('',summary),('-trace',log)]:
        actual=rows(PREV/'results'/(name+suffix+'.csv'))
        check([list(r.values()) for r in actual]==[list(map(str,r)) for r in data],'Control failure '+name+suffix)
    check((ROOT/'labs'/name/'comparison.csv').read_bytes()==(PREV/'results'/(name+'.csv')).read_bytes(),'Lab mismatch')
    return dict(project=name,summary=len(summary),trace=len(log),lab=len(summary))


def ownership(tasks):
    summary,trace=[],[]
    for timer,extra in ((None,0),(30,0),(30,30),(60,0),(60,30)):
        label=f'backup {timer} extra {extra}' if timer else 'primary only'
        logs=[]
        for x in tasks:
            at=int(x['delay']) if x['delay'] else None
            valid=x['reply']=='yes' and bool(x['owner']) and '+' not in x['owner']
            trigger=timer
            if timer and at is not None and at<=timer:
                trigger=None if valid else at
            btime=trigger+int(x['backup_delay'])+extra if trigger and x['backup_delay'] else None
            if valid and (btime is None or at<=btime):
                answer,role=at,x['owner']
            else:
                answer,role=btime,x['backup_owner'] if btime is not None else ''
            state='open' if answer is None else ('on time' if answer<=int(x['due']) else 'late')
            logs.append([label,x['task'],x['case'],x['transition'],trigger or '',role,answer or '',state,
                         int(valid and btime is not None)])
        missed=[r for r in logs if r[7]!='on time']
        summary.append([label,len(missed),sum(r[7]=='late' for r in logs),sum(r[7]=='open' for r in logs),
                        len(set(r[2] for r in missed)),sum(bool(r[4]) for r in logs),sum(r[8] for r in logs)])
        trace.extend(logs)
    return prove('SP-03',summary,trace)


def schedule(families,windows):
    summary,trace=[],[]
    for (a,b),duration,delay in product(combinations(windows,2),(45,60),(0,20,45)):
        label=f"{a['slot']} + {b['slot']} {duration}min bus +{delay}"
        caps=[int(w['capacity']) for w in (a,b)]
        names=[a['slot'],b['slot'],'unplaced']
        allowed=[]
        first=[]
        for f in families:
            options=[]
            for k,w in enumerate((a,b)):
                start=int(w['start'])
                if (int(f['first_arrival'])+delay*(f['mode']=='bus')<=start and
                    start+duration+int(f['return_minutes'])<=int(f['caregiver_home_by'])):
                    options.append(k)
            allowed.append(options)
            first.append(next((j for j in options if first.count(j)<caps[j]),2))
        candidates=[]
        for assignment in product(*[opts+[2] for opts in allowed]):
            if any(assignment.count(i)>caps[i] for i in (0,1)):
                continue
            occupied=sum(j!=2 for j in assignment)
            transit=sum(f['mode']=='bus' and j!=2 for f,j in zip(families,assignment))
            candidates.append((-occupied,-transit,assignment))
        neg,bt,best=min(candidates)
        summary.append([label,sum(bool(x) for x in allowed),len(first)-first.count(2),-neg,-bt,best.count(2)])
        trace.extend([[label,f['family'],f['mode'],' '.join(names[j] for j in choices),names[g],names[h]]
                      for f,choices,g,h in zip(families,allowed,first,best)])
    return prove('SP-05',summary,trace)


def documents(gates,files):
    summary,trace=[],[]
    for target,stage,policy in product(('v1','v2'),(1,2,3),('naive','versioned')):
        label=f'{target} stage {stage} {policy}'
        logs=[]
        for gate in gates:
            candidates=[x for x in files if x['gate']==gate['gate'] and int(x['stage'])<=stage]
            qualified=[x for x in candidates if x['role']==gate['required_role']]
            verified=[x for x in qualified if x['verified']=='yes']
            bound=[x for x in verified if gate['version_bound']=='no' or x['version']==target]
            gap=next((msg for msg,xs in [('absent',candidates),('role',qualified),('unverified',verified),
                                         ('version',bound)] if not xs),'')
            use=bound if policy=='versioned' else verified
            logs.append([label,gate['gate'],gate['evidence'],' '.join(x['record'] for x in use),int(len(use)>0),gap])
        passed=sum(r[4] for r in logs)
        summary.append([label,passed,len(gates)-passed,sum(bool(r[4] and r[5]) for r in logs),int(passed==len(gates))])
        trace.extend(logs)
    return prove('EX-04',summary,trace)


def replay(tasks,families,windows,gates,files):
    return [ownership(tasks),schedule(families,windows),documents(gates,files)]
