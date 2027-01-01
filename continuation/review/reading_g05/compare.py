"""G05. Private measurement checks using selected printed facts and two fixed local fixtures."""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from itertools import product
from pathlib import Path
import csv
import hashlib
import sys

ROOT=Path(__file__).resolve().parent
FRONT=ROOT.parent/'room_frontier'/'results'
SOURCES={'original':ROOT.parents[2]/'projects'/'OR-01'/'cases.csv','new':FRONT/'new_cases.csv'}
BUFFERS=range(0,26,5)
CLOCKS=('delay','displacement')

def read(path):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))

def rounded_pct(x,total):
    return str((Decimal(x)*100/Decimal(total)).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))

def arithmetic():
    # Selected published facts only, Wang et al., Tables 1, 4, 9 and 10.
    before,after,beds=3330,2612,5
    minutes=2*8*60*5
    return [dict(problem=1,quantity=metric,numerator=a,denominator=b,computed=rounded_pct(a,b),
                 unit=unit,interpretation=why) for metric,a,b,unit,why in [
        ('baseline_idle',before,minutes,'percent','consistent with R1'),
        ('overflow_idle',after,minutes,'percent','consistent with R1'),
        ('absolute_decrease',before-after,minutes,'percentage points','consistent with R2'),
        ('relative_decrease',before-after,before,'percent','different reference from R2'),
        ('per_bed',(before-after),minutes*beds,'points per overflow bed','consistent with R3')]]

def inconsistency():
    # The published pair is preserved. Reversing idle cells is a diagnostic only.
    rows=[]
    for rooms,days in product((4,7),(5,10)):
        capacity=rooms*days*8*60
        for label,a,b in [('as_displayed',155,1351),('test_idle_swap',1351,155)]:
            calc=[rounded_pct(a,capacity),rounded_pct(b,capacity),
                  rounded_pct(a-b,capacity),rounded_pct(a-b,capacity*8)]
            rows.append(dict(problem=10,rooms=rooms,days=days,reading=label,capacity=capacity,
                           baseline_pct=calc[0],overflow_pct=calc[1],change_pp=calc[2],
                           per_bed_pp=calc[3],matches_display=int(calc==['8.04','0.92','7.12','0.89'])))
    return rows

def fixtures(path,pairing):
    days=defaultdict(list)
    for x in read(path):
        d,i,p,r=map(int,x.values())
        if len(days[d])+1!=i or min(p,r)<1:
            raise ValueError('order or duration')
        days[d].append((p,r))
    if set(days)!=set(range(1,201)):
        raise ValueError('missing day')
    if pairing=='linked':
        return list(days.values())
    return [[(row[0],day[(i+1)%len(day)][1]) for i,row in enumerate(day)] for day in days.values()]

def totals(days,beds,buffer,k):
    scheduled=late=cutoff=overtime=blocked=delay=moved=inside=outside=required=entire=0
    for day in days:
        scheduled+=len(day)
        room=0
        free=[0]*beds
        for j,(p,r) in enumerate(day):
            plan=(80+buffer)*j
            start=max(plan,room)
            if start>410:
                cutoff+=1
                continue
            if start-plan>45:
                late+=1
                continue
            delay+=start-plan
            moved+=j*buffer
            end=start+p
            ix=free.index(min(free))
            access=max(end,free[ix])
            recover=access if k is None else min(access,end+k)
            finish=recover+r
            release=min(access,finish)
            if finish>access:
                free[ix]=finish
            else:
                entire+=1
            room=release+10
            blocked+=release-end
            required+=r
            inside+=release-recover
            outside+=finish-release
        overtime+=max(room-480,0)
    if inside+outside!=required:
        raise ValueError('recovery minutes')
    return dict(scheduled=scheduled,completed=scheduled-late-cutoff,late=late,cutoff=cutoff,cancelled=late+cutoff,
                overtime=overtime,blocked=blocked,delay=delay,moved=moved,displacement=moved+delay,
                recovery=required,inside=inside,outside=outside,whole_in_room=entire)

def winners(runs,clock):
    costs={b:4*(r['overtime']+60*r['cancelled'])+r[clock] for b,r in runs.items()}
    best=min(costs.values())
    return '+'.join(str(b) for b,cost in costs.items() if cost==best),best

def go():
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    checked={(r['sample'],r['pairing'],int(r['beds']),int(r['buffer'])):r for r in read(FRONT/'totals.csv')}
    if len(checked)!=72:
        raise ValueError('controls')
    limit=max(int(r['recovery_min']) for data in SOURCES.values() for r in read(data))
    endpoints=[]
    decisions=[]
    sweep=[]
    for (sample,path),pairing in product(SOURCES.items(),['linked','rotated']):
        days=fixtures(path,pairing)
        for beds in (1,2,3):
            controls=dict(sample=sample,pairing=pairing,beds=beds)
            for method,k in [('handoff',None),('immediate',0)]:
                runs={b:totals(days,beds,b,k) for b in BUFFERS}
                for b,t in runs.items():
                    if k is None:
                        ref=checked[sample,pairing,beds,b]
                        if not all(ref[key]==str(t[key]) for key in list(t)[:10]):
                            raise ValueError((controls,b,t,ref))
                    endpoints.append(dict(**controls,method=method,buffer=b,**t))
                for clock in CLOCKS:
                    wins,points=winners(runs,clock)
                    decisions.append(dict(**controls,clock=clock,method=method,winners=wins,
                                          quarter_points=points,scheduled=runs[0]['scheduled']))
        if pairing=='linked':
            for lag in range(limit+1):
                runs={b:totals(days,1,b,lag) for b in BUFFERS}
                if lag==limit and runs!={b:totals(days,1,b,None) for b in BUFFERS}:
                    raise ValueError('upper endpoint')
                wins=tuple(winners(runs,c)[0] for c in CLOCKS)
                if sweep and sweep[-1]['sample']==sample and wins==(sweep[-1]['delay'],sweep[-1]['displacement']):
                    sweep[-1]['last_min']=lag
                else:
                    sweep.append(dict(sample=sample,first_min=lag,last_min=lag,delay=wins[0],displacement=wins[1]))
    return dict(arithmetic=arithmetic(),problem10=inconsistency(),endpoints=endpoints,decisions=decisions,sweep=sweep)

def build(folder):
    data=go()
    folder.mkdir(exist_ok=True,parents=True)
    for key,rows in data.items():
        with (folder/(key+'.csv')).open('w',encoding='utf8',newline='') as f:
            w=csv.DictWriter(f,rows[0],lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    return {k:len(v) for k,v in data.items()}

if __name__=='__main__':
    print(build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results'))
