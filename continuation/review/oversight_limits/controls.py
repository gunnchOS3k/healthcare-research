"""Recalculate the retained exercises without importing the previous generator."""
import csv
import hashlib
from math import ceil
from fractions import Fraction as F
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'oversight'
FIELDS=('scheduled','late','scope','rule')
PERIODS=tuple(f'M{i:02}' for i in range(1,7))
AREAS=('East','West')


def check(cond,error):
    if not cond:
        raise ValueError(error)


def read(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def table(project,name,keys=('brief',)):
    rows=read(BASE/project/'inputs'/(name+'.csv'))
    out={}
    for r in rows:
        k=tuple(r[x] for x in keys)
        check(all(k),'Missing key')
        k=k[0] if len(k)==1 else k
        check(k not in out,'Duplicate key')
        out[k]=r
    return out


def decision(row):
    n,l=int(row['scheduled']),int(row['late'])
    check(n>0 and 0<=l<=n,'Invalid counts')
    return 'review' if l>=ceil(F(n,5)) else 'monitor'


def compare(row,source):
    check(source['scope'] in ('pilot','partial','complete'),'Invalid reference scope')
    decision(row)
    return tuple(field for field in FIELDS if
                 (row[field]!=source[field] if field!='rule' else row['recommendation']!=decision(source)))


def load():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split(maxsplit=1)
        check(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,'Input changed '+name)
    for name in ('briefs.csv','register.csv'):
        check((BASE/'AI-04'/'inputs'/name).read_bytes()==(BASE/'AI-05'/'inputs'/name).read_bytes(),'Divergent facts')
    register=table('AI-04','register',('period','area'))
    briefs=table('AI-04','briefs')
    cards=table('AI-05','cards')
    history=table('HG-05','history',('period',))
    log=table('HG-05','decisions')
    check(len(briefs)==len(register)==12 and briefs.keys()==cards.keys()==log.keys(),'Inconsistent IDs')
    check(set(history)==set(PERIODS) and set(register)=={(p,a) for p in PERIODS for a in AREAS},'Missing cell')
    check({(r['period'],r['area']) for r in briefs.values()}==set(register),'Mapping is not one to one')
    sources={}
    for i,b in briefs.items():
        check(log[i]['period']==b['period'],'Ledger mismatch')
        sources[i]=register[b['period'],b['area']]
        check(sources[i]['priority'] in ('high','low'),'Priority')
        check(all(cards[i][role] in ('pass','hold') for role in ('first','peer','specialist')),'Card')
    return briefs,sources,cards,history,log


def flags(r,ref):
    return (int(ref is None or not r['snapshot'] or ref['snapshot']!=r['snapshot']),
            int(ref is None or not r['build'] or len({ref['build'],ref['authorized'],r['build']})!=1),
            int(r['reviewer'] not in ('Desk','Lead')),
            int(r['disposition']!='accept' and (r['disposition']!='correct' or not r['reason'].strip())))


def replay(briefs,sources,cards,history,log):
    out=[]
    errors={i:compare(r,sources[i]) for i,r in briefs.items()}
    def prove(key,summary,trace):
        for suffix,rows in [('',summary),('-trace',trace)]:
            file=BASE/'results'/(key+suffix+'.csv')
            check([list(map(str,row)) for row in rows]==[list(r.values()) for r in read(file)],'Mismatch '+key+suffix)
        check((ROOT/'labs'/key/'comparison.csv').read_bytes()==(BASE/'results'/(key+'.csv')).read_bytes(),'Lab mismatch')
        out.append(dict(project=key,summary=len(summary),trace=len(trace),lab=len(summary)))
    summary,trace=[],[]
    for area in ('all',*AREAS):
        for gate,n in [('numbers',2),('plus scope',3),('full',4)]:
            setting=area+' '+gate
            chunk=[]
            for i,b in briefs.items():
                if area not in ('all',b['area']):
                    continue
                e=errors[i]
                caught=bool(set(e).intersection(FIELDS[:n]))
                chunk.append([setting,i,' '.join(e),decision(sources[i]),int(bool(e)),
                              sum(k in e for k in FIELDS[:2]),int('scope' in e),int('rule' in e),
                              int(caught),int(bool(e) and not caught)])
            summary.append([setting,len(chunk),*map(sum,list(zip(*chunk))[4:])])
            trace.extend(chunk)
    prove('AI-04',summary,trace)
    summary,trace=[],[]
    high={i for i in cards if sources[i]['priority']=='high'}
    schemes=[('none','none',0)]+[(q,r,c) for q in ('high','all') for r in ('peer','specialist') for c in (3,12)]
    for q,role,cap in schemes:
        label=f'{q} {role} up to {cap}' if cap else 'first only'
        selected=sorted(high if q=='high' else cards)[:cap]
        chunk=[]
        for i,r in cards.items():
            second=r[role] if i in selected else 'unread'
            held='hold' in (r['first'],second)
            faulty=bool(errors[i])
            chunk.append([label,i,int(i in high),int(faulty),r['first'],second,int(held),
                          int(faulty and not held),int(held and not faulty),int(i in selected and r['first']!=second)])
        summary.append([label,sum(r[2]*r[7] for r in chunk),sum(r[7] for r in chunk),sum(r[8] for r in chunk),
                        len(selected),4*len(selected),sum(bool(errors[i]) for i in high)])
        trace.extend(chunk)
    prove('AI-05',summary,trace)
    summary,trace=[],[]
    for missing in ('none','M04'):
        for depth in range(1,5):
            label=('complete' if missing=='none' else 'M04 offline')+f' stage {depth}'
            chunk=[]
            for i,r in log.items():
                gaps=flags(r,None if r['period']==missing else history[r['period']])
                ok=sum(gaps[:depth])==0
                chunk.append([label,i,*gaps,int(ok),int(ok and any(gaps))])
            summary.append([label,sum(r[-2] for r in chunk),sum(r[-1] for r in chunk),
                            *map(sum,list(zip(*chunk))[2:6])])
            trace.extend(chunk)
    prove('HG-05',summary,trace)
    return out
