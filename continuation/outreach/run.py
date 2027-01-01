"""Fictional outreach experiments. Standard library Python 3.9+."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import argparse,csv,hashlib
ROOT=Path(__file__).resolve().parent


def load(key,name):
    with (ROOT/key/'inputs'/(name+'.csv')).open() as f:
        rows=list(csv.reader(f))[1:]
        if len(set(r[0] for r in rows))!=len(rows):
            raise ValueError('Repeated ID')
        return rows


def write(out,name,header,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:
            w.writerow([round(float(x),6) if isinstance(x,F) else x for x in row])


def split(area,hours,weight,unknown):
    if hours<0 or hours%2 or not 0<=weight<=100 or not 0<=unknown<=100:
        raise ValueError('Unusable quota')
    pop=[]
    need=[]
    for name,p,n,u in area:
        p,n,u=map(int,(p,n,u))
        if not 0<n<=n+u<=p:
            raise ValueError('Unusable need count')
        pop.append(p)
        need.append(n+F(u*unknown,100))
    quotas=[F(hours,200)*((100-weight)*F(p,sum(pop))+weight*x/sum(need)) for p,x in zip(pop,need)]
    counts=[int(q) for q in quotas]
    for i in sorted(range(len(area)),key=lambda j:counts[j]-quotas[j])[:hours//2-sum(counts)]:
        counts[i]+=1
    return [2*x for x in counts],need


def allocations(out):
    src=load('PH-04','areas')
    if [r[0] for r in src]!=['West','Center','East']:
        raise ValueError('Wrong geography')
    data=[]
    rows=[]
    for hours,weight,missing in product((40,24,12),(0,25,50,75,100),(0,50,100)):
        key=f'Hours {hours} need {weight}% unresolved {missing}%'
        values,need=split(src,hours,weight,missing)
        baseline=split(src,hours,0,missing)[0]
        gaps=[v-b for v,b in zip(values,baseline)]
        intensity=[h*100/x for h,x in zip(values,need)]
        data.append([key,*values,*gaps,min(intensity)])
        rows.extend([key,a[0],b,v,g,n,x] for a,b,v,g,n,x in zip(src,baseline,values,gaps,need,intensity))
    write(out,'PH-04','setting west_h center_h east_h west_change_h center_change_h east_change_h min_h_per100',data)
    write(out,'area_map','setting area baseline_h assigned_h change_h projected_need hours_per100',rows)


def track(src,day,capacity,limit):
    left=capacity
    for ticket,named,original,extra in sorted(src):
        if named not in ('yes','no') or (named=='yes')!=bool(original) or int(extra)<0 or (original and int(original)<0):
            raise ValueError('Invalid reply')
        reply=int(original) if original else None
        owner='Original' if original else 'School'
        reserve=int(day>0 and left>0 and (reply is None or reply>day))
        left-=reserve
        if reserve and (reply is None or reply>day+1):
            owner='Backup'
            reply=day+1
        update=reply+int(extra) if reply is not None else None
        yield [ticket,reserve,owner,reply,update,int(reply is None or reply>limit),int(update is None or update>limit)]


def handoff(out):
    src=load('CP-03','referrals')
    rows=[]
    trace=[]
    for limit in (3,5):
        for day,capacity in [(0,0),*product((2,4),(1,2,4))]:
            key=f'Target {limit} review {day} slots {capacity}'
            data=list(track(src,day,capacity,limit))
            rows.append([key,sum(r[5] for r in data),sum(r[6] for r in data),sum(r[1] for r in data),
                         sum(r[2]=='Backup' for r in data),sum(r[2]=='School' for r in data)])
            trace.extend([key,*r] for r in data)
    write(out,'CP-03','setting missed_acceptance missed_update reserved backup_owners no_partner',rows)
    write(out,'handoff','setting ticket reserved final_owner accepted_day updated_day missed_acceptance missed_update',trace)


def duration(kb,kbps,failed):
    if min(kb,kbps)<0:
        raise ValueError('Negative transfer size or throughput')
    if not kbps:
        return -1
    return 2+F(8*kb,kbps)+(5+F(4*kb,kbps) if failed else 0)


def workshop(out):
    src=load('HE-05','tasks')
    rows=[]
    tasks=[]
    for rate,version,limit,failure in product((100,25,800,0),('Standard','Compact'),(35,10,90),('None','Schedule','Every')):
        key=f'{rate} kbps {version} limit {limit} retry {failure}'
        times=[]
        for i,(task,normal,small,alt) in enumerate(src):
            size=int(normal if version=='Standard' else small)
            seconds=duration(size,rate,failure=='Every' or (failure=='Schedule' and i==1))
            times.append(seconds)
            tasks.append([key,task,seconds,int(0<=seconds<=limit),alt if not 0<=seconds<=limit else ''])
        rows.append([key,sum(not 0<=x<=limit for x in times),*times,sum(times) if rate else -1])
    write(out,'HE-05','setting blocked locator_s schedule_s preparation_s total_s',rows)
    write(out,'fallback','setting task seconds within_limit proposed_alternative',tasks)


def run(out):
    for row in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        digest,path=row.split()
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Source changed '+path)
    out.mkdir(exist_ok=True,parents=True)
    for lab in (allocations,handoff,workshop):
        lab(out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
