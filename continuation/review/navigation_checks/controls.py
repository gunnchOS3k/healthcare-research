"""Frozen, synthetic inputs and independent replay of the preceding pilot."""
import csv
import hashlib
from pathlib import Path
from itertools import combinations, product

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=ROOT/'navigation'
FILES={'PH-05':'steps','PE-03':'labels','PE-05':'controls'}
BASE=('keyboard','reader','zoom','keyboard+zoom')
MORE=BASE+('keyboard+reader','reader+zoom','keyboard+reader+zoom')
LANGS=('english','spanish','arabic')
ORIGINAL={'Original':set(),'Scheduling':{2,3},'Consent':{4},'All':set(range(1,6))}


def require(value,reason):
    if not value:
        raise ValueError(reason)


def read(path):
    with path.open(newline='',encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def load():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split(maxsplit=1)
        require(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,'Changed '+name)
    steps,labels,controls=[read(PREV/k/'inputs'/(name+'.csv')) for k,name in FILES.items()]
    require([r['step'] for r in steps]==list('1234') and [r['step'] for r in labels]==list('12345'),'Missing step')
    require([r['step'] for r in controls]==list('112233'),'Incomplete alternatives')
    require(all(r[k] in ('0','1') for r in steps for k in BASE[:3]) and
            all(r[k] in ('0','1') for r in labels for k in ('missing_spanish','missing_arabic')),'Invalid flags')
    require(all(int(r['repair_h'])>0 for r in steps) and all(r[k] for r in labels for k in LANGS),'Incomplete input')
    return steps,labels,controls


def replay(steps,labels,controls):
    tables={k:[] for k in (*FILES,'priorities')}
    candidates=[]
    for n in range(5):
        for fix in combinations('1234',n):
            title=''.join(fix) or 'None'
            cost=sum(int(r['repair_h']) for r in steps if r['step'] in fix)
            finished=prefix=0
            for mode in BASE:
                flawed=[int(r['step']) for r in steps if r['step'] not in fix and any(r[m]=='1' for m in mode.split('+'))]
                pos=flawed[0] if flawed else 5
                tables['PH-05'].append([mode+' repair '+title,len(flawed),pos if flawed else 0,pos-1,
                                        int(not flawed),max(0,4-pos),cost])
                finished+=int(not flawed)
                prefix+=pos-1
            candidates.append([title,cost,finished,prefix])
    for h in range(8):
        best=sorted((c for c in candidates if c[1]<=h),key=lambda c:(-c[2],-c[3],c[1],c[0]))[0]
        tables['priorities'].append([h,*best])
    for lang,fix,(method,limit) in product(LANGS,ORIGINAL,[('Unaided',0),('One assist',1),('Switch',5)]):
        gaps=[int(r['step']) for r in labels if lang!='english' and r['missing_'+lang]=='1'
              and int(r['step']) not in ORIGINAL[fix]]
        blocked=gaps[limit] if len(gaps)>limit else 0
        tables['PE-03'].append([' '.join([lang,fix,method]),len(gaps),gaps[0]-1 if gaps else 5,
                                min(len(gaps),limit),blocked,blocked-1 if blocked else 5,int(not blocked)])
    for a,b,c,lost,restore in product(controls[:2],controls[2:4],controls[4:],(0,1),(0,1)):
        choices=(a,b,c)
        flags=[r['defect']!='None' for r in choices]
        loss=int(lost and not restore and not any(flags[:2]))
        total=sum(flags)
        flags[2]|=bool(loss)
        prefix=flags.index(True) if any(flags) else 3
        title=' '.join(r['design'] for r in choices)+f' interrupt {lost} restore {restore}'
        tables['PE-05'].append([title,total,loss,prefix+1 if any(flags) else 0,prefix,int(not any(flags)),
                                sum(int(r['repair_h']) for r in choices)])
    counts=[]
    for name,rows in tables.items():
        path=PREV/'results'/(name+'.csv')
        require([list(map(str,r)) for r in rows]==[list(r.values()) for r in read(path)],'Failed replay '+name)
        if name in FILES:
            require((ROOT/'labs'/name/'comparison.csv').read_bytes()==path.read_bytes(),'Lab mismatch')
        counts.append(dict(table=name,rows=len(rows),lab_rows=len(rows) if name in FILES else 0))
    return counts
