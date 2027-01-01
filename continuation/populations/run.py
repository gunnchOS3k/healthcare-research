"""Fictional operational capacities only."""
import argparse
import csv
import hashlib
from collections import defaultdict
from itertools import product
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def raw(file):
    with (ROOT/file).open() as f:
        return list(csv.reader(f))[1:]


def save(out,name,headers,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(headers.split())
        w.writerows(rows)


def outreach(out):
    data=raw('SP-01/inputs/routes.csv')
    if len(data)!=12 or len(set(r[0] for r in data))!=12:
        raise ValueError('Invalid zones')
    scores,detail=[],[]
    for j,delay,limit in product(range(3),(0,20),(30,45)):
        name=['Central','North','West'][j]
        key=f'{name}-{delay}-{limit}'
        reached=priority=minutes=worse=requests=worst=0
        for zone,*row in data:
            x,y,n,alt,*options=map(int,row)
            if min(alt,x,y)<0 or min(options)<=0 or n<=0:
                raise ValueError('Invalid trip')
            def trip(i):
                return (min(options[i],alt) if alt else options[i])+delay*int(y==0)
            t=trip(j)
            worse+=n*(t>trip(0))
            minutes+=t*n
            requests+=n
            if not alt:
                priority+=n
                worst=max(worst,t)
                reached+=n*(t<=limit)
            detail.append([key,zone,x,y,n,int(not alt),t,int(t<=limit),t-trip(0)])
        scores.append([key,worst,reached,priority,round(minutes/requests,5),worse])
    save(out,'SP-01','setting worst_priority_min within_priority priority_requests weighted_min worse_requests',scores)
    save(out,'zones','setting zone x y requests priority trip_min within change_min',detail)
    chart=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 810 296" font-family="sans-serif">',
           '<title>Fictional outreach routes without disruption in one-way minutes</title>',
           '<rect width="810" height="296" fill="white"/>']
    for j,name in enumerate(('Central','North','West')):
        chart.append(f'<text x="{20+j*265}" y="30" font-size="17">{name} · one-way min</text>')
        for key,zone,x,y,n,priority,t,within,delta in detail:
            if key==name+'-0-30':
                a,b=20+j*265+x*62,48+y*64
                chart.extend([f'<rect x="{a}" y="{b}" width="59" height="61" fill="{"#c5e5dd" if within else "#f2d7bf"}"/>',
                              f'<text x="{a+8}" y="{b+22}">{zone}{"*" if priority else ""}</text>',
                              f'<text x="{a+8}" y="{b+45}">{t}</text>'])
    chart.append('<text x="20" y="272">* No alternate · Green marks journeys of 30 minutes or less · Illustrative grid only</text></svg>')
    (out/'grid.svg').write_text('\n'.join(chart))


def beds(data,staff,closed):
    end=[d for d in (2,3,4,5) for _ in range(2)]
    for d in range(1,125):
        cap=min(staff,16-closed*(51<=d<=60))
        old=len(end)
        end=[t for t in end if t>d]
        count=len(end)
        free=max(0,cap-count)
        new=data.get(d,[])
        if min(new,default=2)<=0:
            raise ValueError('Invalid stay')
        end.extend(d+n for n in new[:free])
        done=len(end)-count
        yield [d,old-count,count,cap,16-cap,max(0,count-cap),free,len(new),done,len(new)-done,len(end)]
    assert not end


def seasonal(out):
    data=defaultdict(list)
    for d,i,n in raw('SP-02/inputs/schedule.csv'):
        if int(i)!=len(data[int(d)])+1 or not 2<=int(n)<=4:
            raise ValueError('Invalid request')
        data[int(d)].append(int(n))
    if set(data)!=set(range(1,121)):
        raise ValueError('Missing dates')
    scores, log=[],[]
    for staff,c in product((12,15),(0,6)):
        key=f'{staff}-{c}'
        rows=list(beds(data,staff,c))
        period=rows[40:80]
        log.extend([[key,*r] for r in rows])
        scores.append([key,*(sum(r[i] for r in period) for i in range(4,10)),
                       sum(r[9]>0 for r in period),sum(r[9] for r in rows)])
    save(out,'SP-02','setting blocked_bed_days above_limit_bed_days free_bed_days requests admitted unplaced gap_days all_unplaced',scores)
    save(out,'census','setting day released retained cap unavailable above_limit free requests admitted unmet closing',log)


def assign(durations,count):
    slots=[90]*count
    for need in durations:
        if need<=0:
            raise ValueError('Bad time')
        if need>max(slots,default=0):
            yield 0
        else:
            j=slots.index(max(slots))
            slots[j]-=need
            yield j+1


def support(out):
    tasks=defaultdict(list)
    away={}
    for day,shift,n,i,t in raw('SP-04/inputs/schedule.csv'):
        key=(int(day),shift)
        if not 0<=int(n)<=2 or away.setdefault(key,int(n))!=int(n) or int(i)!=len(tasks[key])+1:
            raise ValueError('Invalid shift')
        tasks[key].append(int(t))
    if set(tasks)!=set(product(range(1,85),('early','late'))):
        raise ValueError('Incomplete dates')
    scores, log=[],[]
    for first,disruption,add in product((3,2),('listed','none','paired'),(0,15)):
        key=f'{first}-{disruption}-{add}'
        problems=set()
        lost=0
        counts={'early':0,'late':0}
        for (d,s),times in tasks.items():
            pair=max(away[d,'early'],away[d,'late'])>0
            missing=0 if disruption=='none' else max(away[d,s],int(disruption=='paired' and pair))
            workers=max(0,(first if s=='early' else 4-first)-missing)
            efforts=[t+add for t in times]
            for i,(need,who) in enumerate(zip(efforts,assign(efforts,workers)),1):
                log.append([key,d,s,i,workers,need,who])
                if not who:
                    problems.add(d)
                    counts[s]+=1
                    lost+=need
        scores.append([key,len(problems),round(len(problems)/84,6),*counts.values(),sum(counts.values()),lost])
    save(out,'SP-04','setting gap_days gap_fraction early_missed late_missed missed_tasks missed_min',scores)
    save(out,'support','setting day shift task workers minutes owner',log)


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    outreach(out)
    seasonal(out)
    support(out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
