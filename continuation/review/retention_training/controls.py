"""Historical administrative comparisons, independent of former programs."""
from csv import DictReader
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREVIOUS={'GH-05':ROOT/'comparison','HE-01':ROOT/'training'}
PACKET={'GH-05/workforce.csv':PREVIOUS['GH-05']/'GH-05/inputs/workforce.csv',
        'HE-01/tasks.csv':PREVIOUS['HE-01']/'HE-01/inputs/tasks.csv',
        **{'HE-01/'+f.name:f for f in sorted((HERE/'cards').glob('*.csv'))}}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    with path.open(newline='',encoding='utf-8') as stream:
        return list(DictReader(stream))


def load():
    digest=lambda p:sha256(p.read_bytes()).hexdigest()
    check(digest(HERE/'inputs.sha256')==(HERE/'frozen.txt').read_text().splitlines()[1].split()[0],
          'Manifest changed')
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        expected,path=line.split(maxsplit=1)
        check(digest(HERE/path)==expected,'Changed '+path)
    return read(PACKET['GH-05/workforce.csv']),read(PACKET['HE-01/tasks.csv'])


def verify(code,label,rows):
    path=PREVIOUS[code]/'results'/(label+'.csv')
    expected=[list(x.values()) for x in read(path)]
    check([list(map(str,r)) for r in rows]==expected, 'Historical discrepancy '+label)
    lab=0
    if code==label:
        check(path.read_bytes()==(ROOT/'labs'/code/'comparison.csv').read_bytes(),'Lab discrepancy '+code)
        lab=len(rows)
    return dict(project=code,table=label,original_rows=len(rows),lab_rows=lab)


def prior_workforce(cohorts):
    historical=[]
    x,*rest=cohorts
    for r in rest:
        count,exits,unknown=[int(r[k]) for k in ('start','confirmed_exit','unknown')]
        gaps=sum(x[k]!=r[k] for k in ('role','months','event'))
        high=count-exits
        low=high-unknown
        result='hold' if gaps else 'lower' if 100*high<87*count else 'higher' if 100*low>92*count else 'unresolved'
        historical.append(['x vs '+r['id'],gaps,round(100*low/count,4),round(100*high/count,4),result])
    return verify('GH-05','GH-05',historical)


def prior_teaching(tasks):
    summaries,detail,pool,budgets=[],[],[],[]
    for mask in range(8):
        blocks=[name for bit,name in enumerate(('Export','Assurance','Correction')) if (mask>>bit)&1]
        minutes=sum(int(t['add_minutes']) for t in tasks if t['block'] in blocks)
        for role in ('desk','analyst','union'):
            label=role+' '+('+'.join(reversed(blocks)) or 'baseline')
            missing=set()
            for t in tasks:
                if role!='union' and t[role]=='0':
                    continue
                for phase in ['lesson','drill']:
                    if t[phase]=='0' and t['block'] not in blocks:
                        missing.add((t['skill'],phase))
                detail.append([label,t['skill'],int((t['skill'],'lesson') in missing),int((t['skill'],'drill') in missing)])
            lessons={s for s,f in missing if f=='lesson'}
            drills={s for s,f in missing if f=='drill'}
            incomplete,exam=len(lessons|drills),len(lessons&drills)
            summaries.append([label,incomplete,len(lessons),len(drills),minutes,exam])
            if role=='union':
                pool.append((incomplete,exam,minutes,label))
    for b in (0,10,20,30):
        choices=sorted(p for p in pool if p[2]<=b)
        best=choices[0]
        budgets.append([b,*best,sum(p[:2]==best[:2] for p in choices)])
    return [verify('HE-01',label,rows) for label,rows in
            [('HE-01',summaries),('map',detail),('minutes',budgets)]]
