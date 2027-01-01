"""Synthetic message accounting and scheduling workload. All operations offline."""
from pathlib import Path
from itertools import combinations,product
from collections import defaultdict
import argparse,csv,hashlib,math
ROOT=Path(__file__).resolve().parent


def load(key,file):
    with (ROOT/key/'inputs'/(file+'.csv')).open() as f:
        return list(csv.DictReader(f))


def put(out,key,header,rows):
    with (out/(key+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def lost(k,step,offset):
    ids={(offset+i*step)%12 for i in range(k)}
    if len(ids)!=k:
        raise ValueError('Repeated loss position')
    return ids


def readings(out):
    groups=[set(map(int,r['packets'].split())) for r in load('HC-01','report')]
    if sorted(i for g in groups for i in g)!=list(range(12)):
        raise ValueError('Inconsistent report IDs')
    rows=[]
    summary=[]
    for k,n in product(range(7),(4,3,2)):
        def usable(drop):
            return sum(len(g-drop)>=n for g in groups)
        avg=sum(usable(set(c)) for c in combinations(range(12),k))/math.comb(12,k)
        for name,step in [('Burst',1),('Spread',2)]:
            counts=[]
            for phase in range(12):
                missing=lost(k,step,phase)
                counts.append(usable(missing))
                rows.append([f'{name} lost {k} start {phase} need {n}',counts[-1],
                             sum(not g&missing for g in groups),k,12-k])
            summary.append([k,n,name,min(counts),max(counts),sum(counts)/12,avg])
    put(out,'HC-01','setting usable_reports complete_reports lost_packets retained_packets',rows)
    put(out,'curves','lost minimum pattern worst best alignment_mean all_subsets_mean',summary)
    svg=['<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 720 362" font-family="sans-serif" font-size="14" fill="#173c52"><title>Mean complete reports by lost packet count</title><rect width="720" height="362" fill="white"/><text x="26" y="35" font-size="22">Complete reports · mean across twelve starts</text>']
    for i in range(4):
        y=286-64*i
        svg.append(f'<text x="23" y="{y+5}">{i}</text><path d="M50 {y}h625" stroke="#c9d4dc"/>')
    for i in range(7):
        svg.append(f'<text x="{56+100*i}" y="315">{i}</text>')
    for i,(pattern,color) in enumerate([('Burst','#00745a'),('Spread','#ad4411')]):
        coords=' '.join(f'{60+100*k},{286-64*avg:.2f}' for k,n,p,a,b,avg,v in summary if p==pattern and n==4)
        svg.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="4" fill="none" stroke-dasharray="{("8 4" if i else "none")}"/><text x="{40+i*230}" y="67" fill="{color}">{pattern} · {("dashed" if i else "solid")}</text>')
    (out/'curves.svg').write_text('\n'.join(svg+['<text x="248" y="345">Lost packets out of twelve</text></svg>']))


def recover(waiting,arrivals,service,penalty):
    if min(waiting,arrivals,service-penalty,penalty)<0:
        raise ValueError('Negative capacity or flow')
    q=[waiting]
    for i in range(6):
        q.append(max(0,q[-1]+arrivals-service+(penalty if i==0 else 0)))
    if 0 in q:
        first=q.index(0)
    elif service<=arrivals:
        first=-1
    else:
        first=6+math.ceil(q[-1]/(service-arrivals))
    return first,q


def workload(out):
    data=[]
    blocks=[]
    for shift,duration,rate,use in product(load('HC-02','shifts'),(10,30,60),(10,15,20),(0,1)):
        cap=use*int(shift['first_block_lost_capacity'])
        key=f"{shift['time']} outage {duration} rate {rate} penalty {use}"
        pending=int(shift['corrections_per_min'])*duration
        first,q=recover(pending,int(shift['new_per_block']),rate,cap)
        data.append([key,pending,first,q[-1],max(q)])
        blocks.append([key,*q])
    put(out,'HC-02','setting pending_at_restart blocks_to_zero pending_at_60 peak_pending',data)
    put(out,'timeline','setting restart min10 min20 min30 min40 min50 min60',blocks)


def verify(events,omit):
    truth={e[:3] for e in events}
    reduced=defaultdict(set)
    for event in events:
        if tuple(map(len,event))!=(1,2,1,1) or event[-1] not in ('R','C') or not ''.join(event).isascii():
            raise ValueError('Invalid fixture message')
        key=tuple(c for i,c in enumerate(event[:3]) if i!=omit)
        reduced[key].add(event[-1] if omit!=3 else '')
    reconciled={k for k,v in reduced.items() if omit==-1 and len(v)==1}
    conflicts={e[:3] for e in events if len({r[-1] for r in events if r[:3]==e[:3]})>1}
    unsafe=len(reconciled&conflicts)
    return [len(reconciled),len(truth)-len(reconciled),len(events)-len(set(events)),unsafe,
            sum(len(c) for e in events for i,c in enumerate(e) if i!=omit),len(truth)-len(reduced)]


def bookings(out):
    original=[tuple(row[k] for k in ('site','slot','revision','action')) for row in load('HC-03','changes')]
    rows=[]
    for i,repeat,conflict,reverse in product(range(-1,4),(0,1),(0,1),(0,1)):
        msg=original+original[:repeat]+[(*original[0][:3],'C')]*conflict
        if reverse:
            msg.reverse()
        missing=('site','slot','revision','action','none')[i]
        rows.append([f'Omit {missing} repeat {repeat} conflict {conflict} reverse {reverse}',*verify(msg,i)])
    put(out,'HC-03','setting reconciled held duplicate_copies unsafe_applied bytes collisions',rows)


def run(dest):
    for line in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        digest,path=line.split()
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Changed source '+path)
    dest.mkdir(parents=True,exist_ok=True)
    for fn in (readings,workload,bookings):
        fn(dest)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
