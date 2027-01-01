"""Reconcile the original repair costs with observed browser checkpoints. Never infer usability."""
from pathlib import Path
import itertools,csv,json,io
from repair import D,html

def replay():
    with (D.parents[1]/'navigation/PH-05/inputs/steps.csv').open() as f:
        steps={r['step']:r for r in csv.DictReader(f)}
    singles=['keyboard','reader','zoom']
    with (D.parent/'navigation_checks/results/orders.csv').open() as f:
        original={(r['profile'],r['sequence']):(int(r['route_hours']),int(r['worst_delay'])) for r in csv.DictReader(f)}
    costs={x:int(r['repair_h']) for x,r in steps.items()}
    out={}
    for label,profiles in [('four',[(m,) for m in singles]+[('keyboard','zoom')]),('seven',[p for i in (1,2,3) for p in itertools.combinations(singles,i)])]:
        for order in itertools.permutations(steps):
            hours=[]
            for k in order:hours.extend([k]*costs[k])
            waiting=[];excess=[]
            for p in profiles:
                req={k for k,row in steps.items() if any(int(row[m]) for m in p)}
                wait=sum(bool(req.intersection(hours[t:])) for t in range(len(hours)))
                waiting.append(wait);excess.append(wait-sum(costs[k] for k in req))
            out[label,''.join(order)]=(sum(waiting),max(excess))
    if out!=original:raise ValueError('historical repairs')
    return out
def evaluate(items):
    groups={}
    for v in items:
        k=(v['version'],v['width'],v['font'])
        if k not in groups:groups[k]=[0]*7
        n=groups[k]
        if v['mode']=='toggle':
            n[5]+=1
            n[6]+=int(v['cleared']['invalid']=='true' and v['refilled']['invalid']==None and not v['refilled']['text'])
            continue
        n[0]+=1
        n[1]+=int(v['end'].endswith('selected. Nothing booked.'))
        n[2]+=int(v['fixed']['invalid']=='true')
        n[3]+=int('Choose a practice location' in v['fixed']['text'])
        n[4]+=int('Choose an available time' in v['timeFixed']['text'])
    return groups
def build():
    replay()
    if (D/'booking.html').read_text()!=html():raise ValueError('prototype')
    data=json.loads((D/'browser.json').read_text())
    out=io.StringIO();w=csv.writer(out,lineterminator='\n')
    w.writerow(['version','width','font_factor','traces','completed','stale_invalid','stale_location_message','stale_time_message','toggles','consistent_toggle'])
    for k,v in sorted(evaluate(data['report']).items()):w.writerow([*k,*v])
    return out.getvalue()
if __name__=='__main__':
    p=D/'results.csv'
    if p.exists():
        if p.read_text()!=build():raise ValueError('summary')
    else:p.write_text(build())
