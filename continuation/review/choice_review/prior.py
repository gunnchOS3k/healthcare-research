"""Independent reconstruction of the original fictional choice fixtures."""
from csv import DictReader
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=ROOT/'choices'
FILES=(('HP-02','copy'),('HP-03','notices'),('HP-05','history'),('HP-05','jobs'))


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    with path.open(newline='') as stream:
        return list(DictReader(stream))


def load():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split(maxsplit=1)
        check(sha256((HERE/name).read_bytes()).hexdigest()==digest,'Changed '+name)
    out=[]
    for key,filename in FILES:
        rows=read(PREV/key/'inputs'/(filename+'.csv'))
        ids=[r.get('id',r.get('job',(r.get('person'),r.get('minute')))) for r in rows]
        check(all(ids) and len(ids)==len(set(ids)),'Key mismatch')
        out.append(rows)
    return out


def prove(key,main,detail):
    for suffix,rows in [('',main),('-trace',detail)]:
        saved=read(PREV/'results'/(key+suffix+'.csv'))
        check([list(map(str,r)) for r in rows]==[list(r.values()) for r in saved],'Mismatch '+key+suffix)
    check((ROOT/'labs'/key/'comparison.csv').read_bytes()==(PREV/'results'/(key+'.csv')).read_bytes(),'Lab mismatch')
    return dict(project=key,summary=len(main),trace=len(detail),lab=len(main))


def claims(rows):
    main,detail=[],[]
    for policy,lost in product(('count','full','broad'),('none','accuracy')):
        name=policy+' lost '+lost
        counts=[]
        for r in rows:
            scope={'count'}
            if policy!='count':
                if r['id'] in ('2','3','5','6','8','9'):
                    scope.add('accuracy')
                if r['id'] in ('5','6','8','9'):
                    scope.add('purpose')
                if policy=='broad' or r['id'] in ('3','6','9'):
                    scope.add('audience')
            gaps=scope-(set(r['proof'].split())-{lost})
            detail.append([name,*r.values(),' '.join(sorted(scope)),' '.join(sorted(gaps))])
            counts.append((len(scope),len(gaps)))
        main.append([name,sum(n>0 for _,n in counts),sum(n for _,n in counts),sum(p for p,_ in counts)])
    return prove('HP-02',main,detail)


def appeals(rows):
    main,detail=[],[]
    for fix,phone,lost in product((0,1),(0,1),('none','phone','web')):
        label=f'recover {fix} add-phone {phone} down {lost}'
        pending=[]
        for r in rows:
            reason=(r['recorded'] or r['shown']) if fix else r['shown']
            bad=not r['recorded'] or reason!=r['recorded']
            reachable=[k for k in ('phone','web') if k!=lost and k in r['usable'].split() and
                       (k in r['channels'].split() or (k=='phone' and phone))]
            pending.append([label,*r.values(),reason,' '.join(reachable),int(bad),int(not reachable),
                            int(bad or not reachable)])
        main.append([label,sum(r[-1] for r in pending),sum(r[-3] for r in pending),sum(r[-2] for r in pending),
                     sum(r[-2] for r in pending if r[6]=='phone')])
        detail.extend(pending)
    return prove('HP-03',main,detail)


def past_sharing(history,jobs):
    def status(p,t):
        past=[r for r in history if r['person']==p and int(r['minute'])<=t]
        return max(past,key=lambda r:int(r['minute']))['choice'] if past else 'unknown'
    main,detail=[],[]
    for n,lag in product((1,2,3),(0,5,10)):
        label=f'{n} checks lag {lag}'
        part=[]
        for r in jobs:
            def views(age):
                return [status(r['person'],int(r[k])-age) for k in ('queued','sent','used')]
            truth,seen=views(0),views(lag)
            failed=next((j for j,v in enumerate(seen[:n]) if v!='allow'),3)
            send,use=failed>1,failed>2
            part.append([label,*r.values(),' '.join(truth),' '.join(seen),int(send),int(use),
                         int(send and truth[1]!='allow'),int(use and truth[2]!='allow'),
                         int(not use and truth.count('allow')==3)])
        detail.extend(part)
        main.append([label,*[sum(r[k] for r in part) for k in (-3,-2,-5,-4,-1)]])
    return prove('HP-05',main,detail)


def replay(copy,notices,history,jobs):
    return [claims(copy),appeals(notices),past_sharing(history,jobs)]
