"""Synthetic route audit. Offline Python standard library."""
import argparse,csv,hashlib
from pathlib import Path
from itertools import product,combinations
ROOT=Path(__file__).resolve().parent


def load(key,filename):
    with (ROOT/key/'inputs'/(filename+'.csv')).open() as f:
        return list(csv.DictReader(f))


def write(dest,key,cols,rows):
    with (dest/(key+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(cols.split())
        w.writerows(rows)


def outcome(steps,blocks):
    if not blocks<=set(range(1,steps+1)):
        raise ValueError('Illegal step')
    first=min(blocks,default=0)
    return first,first-1 if first else steps,int(not first)


def audit(dest):
    src=load('PH-05','steps')
    rows=[]
    plans=[]
    for count in range(5):
        for fix in combinations(range(1,5),count):
            name=''.join(map(str,fix)) or 'None'
            hours=sum(int(src[i-1]['repair_h']) for i in fix)
            completed=prefix=0
            for mode in ('keyboard','reader','zoom','keyboard+zoom'):
                blocked={int(r['step']) for r in src if any(int(r[m]) for m in mode.split('+'))}-set(fix)
                first,n,ok=outcome(4,blocked)
                rows.append([f'{mode} repair {name}',len(blocked),first,n,ok,max(0,3-n),hours])
                completed+=ok
                prefix+=n
            plans.append((name,hours,completed,prefix))
    write(dest,'PH-05','setting barriers first_block completed_steps finished unreached_steps repair_effort_h',rows)
    write(dest,'priorities','budget_h steps hours finished_routes prefix_total',
          [[b,*min((r for r in plans if r[1]<=b),key=lambda r:(-r[2],-r[3],r[1],r[0]))] for b in range(8)])


def translation(dest):
    src=load('PE-03','labels')
    rows=[]
    fixes={'Original':set(),'Scheduling':{2,3},'Consent':{4},'All':{1,2,3,4,5}}
    for lang,fix,rule in product(('english','spanish','arabic'),fixes,('Unaided','One assist','Switch')):
        missing=sorted({int(r['step']) for r in src if lang!='english' and int(r['missing_'+lang])}-fixes[fix])
        allow={'Unaided':0,'One assist':1,'Switch':5}[rule]
        _,prefix,_=outcome(5,set(missing))
        first,n,ok=outcome(5,set(missing[allow:]))
        rows.append([f'{lang} {fix} {rule}',len(missing),prefix,min(len(missing),allow),first,n,ok])
    write(dest,'PE-03','setting gaps unaided_steps assisted_steps first_block completed_steps finished',rows)


def redesign(dest):
    src=load('PE-05','controls')
    rows=[]
    for a,b,c,i,s in product(*[[r for r in src if int(r['step'])==n] for n in (1,2,3)],(0,1),(0,1)):
        controls=(a,b,c)
        blocks={int(r['step']) for r in controls if r['defect']!='None'}
        lost=int(i and not s and not blocks.intersection({1,2}))
        first,n,ok=outcome(3,blocks|({3} if lost else set()))
        label=' '.join(r['design'] for r in controls)+f' interrupt {i} restore {s}'
        rows.append([label,len(blocks),lost,first,n,ok,sum(int(r['repair_h']) for r in controls)])
    write(dest,'PE-05','setting static_defects selection_lost first_block completed_steps finished repair_h',rows)


def run(dest):
    for row in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        digest,path=row.split()
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Inspect amended source '+path)
    dest.mkdir(exist_ok=True,parents=True)
    for task in (audit,translation,redesign):
        task(dest)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
