"""A06 synthetic launch gates. All rows are aggregate teaching inputs."""
import argparse,csv,hashlib
from itertools import product
from fractions import Fraction as F
from math import ceil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
TEAMS='ABC'
SHIFTS=('day','evening','night')
FIX=('None','Support','Restore','Both')


def read(key,name):
    with (ROOT/key/'inputs'/(name+'.csv')).open() as f:
        data={}
        for row in csv.DictReader(f):
            k=row.pop('team')
            vals={a:int(b) for a,b in row.items()}
            if k in data or min(vals.values())<0:
                raise ValueError('Duplicate or negative input')
            data[k]=vals
    if set(data)!=set(TEAMS):
        raise ValueError('Incomplete teams')
    return data


def save(out,key,columns,rows):
    with (out/(key+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns.split())
        w.writerows(rows)


def organization(src,min_train,min_quality,weight,upper,weeks=0):
    checks={}
    for k,r in src.items():
        n,m=r['eligible'],r['quality_checked']
        if min(n,m)<=0 or r['training_recorded']+r['training_missing']>n or r['quality_pass']>m:
            raise ValueError('Invalid denominator')
        t=min(100,F(100*(r['training_recorded']+upper*r['training_missing']),n)+5*weeks)
        q=min(100,F(100*r['quality_pass'],m)+5*weeks)
        lag=ceil(max(0,min_train-t,min_quality-q)/5)
        checks[k]=(t,q,(weight*t+(100-weight)*q)/100,lag)
    return checks


def choose(checks,ready):
    order=sorted(TEAMS,key=lambda k:(-checks[k][2],k))
    lead=TEAMS.index(order[0])+1
    pick=next((TEAMS.index(k)+1 for k in order if ready[k]),0)
    return lead,pick,int(bool(pick and lead!=pick))


def staff(src,floor,relief,absence,allow_night):
    gaps={}
    for s in SHIFTS:
        for k in TEAMS:
            have=src[k][s]-int(absence==k+' '+s)
            if have<0:
                raise ValueError('Cannot remove from empty shift')
            gaps[s,k]=max(0,floor-have)
    used=0
    assigned=[]
    while used<relief:
        eligible=[e for e,x in gaps.items() if x and (e[0]!='night' or allow_night)]
        if not eligible:
            break
        selected=max(eligible,key=gaps.get)
        gaps[selected]-=1
        assigned.append(selected)
        used+=1
    ready={k:int(all(gaps[s,k]==0 for s in SHIFTS)) for k in TEAMS}
    return ready,gaps,assigned


def digital(src,support,minimum,loss,fix):
    passed={}
    for k,r in src.items():
        n=r['total']
        if not 0<=loss<=r['success']<=n or n==0:
            raise ValueError('Invalid test counts')
        staff_n=r['support']+int(k=='B' and fix in ('Support','Both'))
        correct=min(n,r['success']-loss+5*int(k=='A' and fix in ('Restore','Both')))
        passed[k]=(int(staff_n<support),int(100*correct<n*minimum))
    ready={k:int(not any(passed[k])) for k in TEAMS}
    tasks=sum(src[k]['offline_tasks'] for k in TEAMS if not ready[k])
    return ready,*map(sum,zip(*passed.values())),tasks


def run(out):
    for row in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        digest,path=row.split()
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Inspect changed input '+path)
    out.mkdir(parents=True,exist_ok=True)
    h=read('HS-03','teams')
    w=read('HW-04','roster')
    d=read('DH-04','network')
    intro=[]
    scorecard=[]
    for t,q,weight,upper in product((85,80,95),(80,95,70),(50,25,75),(0,1)):
        data=organization(h,t,q,weight,upper)
        ready={k:int(data[k][3]==0) for k in TEAMS}
        key=f'Train {t} quality {q} weight {weight} missing '+('pass' if upper else 'fail')
        intro.append([key,sum(ready.values()),max(r[3] for r in data.values()),*choose(data,ready),*ready.values()])
        scorecard.extend([key,k,*[float(x) for x in data[k]]] for k in TEAMS)
    save(out,'HS-03','setting teams_ready weeks_to_all raw_first eligible_first order_changed A_ready B_ready C_ready',intro)
    save(out,'scores','setting team training_pct quality_pct score weeks',scorecard)
    roster=[]
    shifts=[]
    for floor,r,absence,night in product((1,2),(0,1,2,3),('None','A night','B evening'),(1,0)):
        key=f'Need {floor} relief {r} absent {absence} night relief {night}'
        ok,gaps,assigned=staff(w,floor,r,absence,night)
        roster.append([key,sum(x>0 for x in gaps.values()),sum(gaps.values()),len(assigned),sum(ok.values()),*ok.values()])
        shifts.extend([key,k,s,assigned.count((s,k)),x] for (s,k),x in gaps.items())
    save(out,'HW-04','setting uncovered_shifts unfilled_slots relief_used teams_ready A_ready B_ready C_ready',roster)
    save(out,'coverage','setting team shift relief_assigned unfilled',shifts)
    network=[]
    for s,c,l,f in product((2,1,3),(95,90,99),(0,3),FIX):
        ok,x,y,tasks=digital(d,s,c,l,f)
        network.append([f'Support {s} link {c} loss {l} fix {f}',sum(ok.values()),x,y,tasks,*[ok[k] for k in TEAMS]])
    save(out,'DH-04','setting sites_ready support_holds network_holds offline_needed A_ready B_ready C_ready',network)
    joint=[]
    for relief,fix,upper,weeks in product((0,1),FIX,(0,1),(0,2)):
        data=organization(h,85,80,50,upper,weeks)
        covered=staff(w,1,relief,'None',True)[0]
        connected=digital(d,2,95,0,fix)[0]
        ok={k:int(not data[k][3] and covered[k] and connected[k]) for k in TEAMS}
        joint.append([f'Relief {relief} fix {fix} upper {upper} weeks {weeks}',sum(ok.values()),*choose(data,ok),*ok.values()])
    save(out,'combined','setting teams_ready raw_first eligible_first order_changed A_ready B_ready C_ready',joint)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
