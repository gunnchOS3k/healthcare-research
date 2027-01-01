"""Synthetic full snapshots. Nothing is transmitted outside the local process."""
from pathlib import Path
import csv,sys,json,runpy,itertools,subprocess,copy
D=Path(__file__).resolve().parent
LAB=D.parents[1]/'informatics'
ISSUES={1:0,2:4,3:8}
RULES=('arrival','highest','notice','notice_lag3')
DELAYS=('0','3','9','missing')
def signal(rows):
    total=sum(r['minutes'] for k,r in rows.items() if k.startswith('Encounter/'))
    a=sum(r['minutes'] for k,r in rows.items() if k.startswith('Encounter/') and r['patient']=='sim-a')
    return total,a,int(total>=55),int(a>40)
def changed(wire,fn):
    work=copy.deepcopy(wire)
    rows={r['resource']['id']:r['resource'] for r in work['entry']}
    fn(rows)
    return work
def snapshots():
    expected,wire=runpy.run_path(str(LAB/'run.py'))['visits']()
    assert wire==json.loads((LAB/'results/visits.json').read_text())
    assert expected==json.loads((LAB/'results/recovered-visits.json').read_text())['rows']
    def extend(r):
        r['v2']['period']['end']='2026-05-02T10:50:00Z';r['v2']['length']['value']=35
    def relink(r):r['v2']['subject']['reference']=r['v1']['subject']['reference']
    known={i:copy.deepcopy(expected) for i in ISSUES}
    known[2]['Encounter/v2']['minutes']=35;known[2]['Encounter/v2']['end']+=300
    known[3]['Encounter/v2']['patient']='sim-a'
    editions={1:wire,2:changed(wire,extend),3:changed(wire,relink)}
    probes=[('original',i,w,'match') for i,w in editions.items()]
    for i,w in editions.items():
        rev=copy.deepcopy(w);rev['entry'].reverse()
        probes.append(('reverse',i,rev,'match'))
    for name,fn in [
        ('unit',lambda r:r['v2']['length'].update(code='h',unit='h')),
        ('missing_active',lambda r:r['sim-b'].pop('active')),
        ('link',lambda r:r['v2']['subject'].update(reference='https://example.org/fhir/Patient/none')),
        ('duration',lambda r:r['v2']['length'].update(value=31))]:
        probes.append((name,3,changed(editions[3],fn),'held'))
    probes.append(('same_edition_conflict',3,wire,'content_disagrees'))
    payload=json.dumps([dict(wire=w,session=None) for _,_,w,_ in probes])
    out=json.loads(subprocess.check_output([sys.executable,'-B',str(D.parent/'guard12/receiver12.py')],input=payload,text=True))
    assert len(out)==len(probes)
    valid={};audit=[]
    for (name,i,_,desired),reply in zip(probes,out):
        rows=reply.get('rows')
        state='held' if rows is None else 'match' if json.dumps(rows,sort_keys=True)==json.dumps(known[i],sort_keys=True) else 'content_disagrees'
        assert state==desired,(name,i,state)
        audit.append([name,i,state,*(['']*4 if rows is None else signal(rows))])
        if name=='original':valid[i]=signal(rows)
    return valid,audit
def events(delays,retry):
    if len(delays)!=3 or any(x not in DELAYS for x in delays) or retry not in (0,1,2):raise ValueError('unknown delivery')
    messages=[(ISSUES[i]+int(d),0,i) for i,d in enumerate(delays,1) if d!='missing']
    if retry and any(i==retry and t<=12 for t,_,i in messages):messages.append((12,1,retry))
    return sorted(messages)
def issue(t):return max((i for i,m in ISSUES.items() if m<=t),default=1)
def play(delays,retry,rule,data):
    if rule not in RULES:raise ValueError(rule)
    history=events(delays,retry)
    latest=last=idx=0
    for t in range(20):
        while idx<len(history) and history[idx][0]<=t:
            last=history[idx][2];latest=max(latest,last);idx+=1
        current=issue(t)
        floor=issue(t-3) if rule=='notice_lag3' else current if rule=='notice' else 1
        use=last if rule=='arrival' else latest
        if use<floor:use=0
        state='held' if use==0 else 'current' if current==use else 'stale'
        wrong_total=wrong_a=matching_stale=0
        if use:
            wrong_total=int(data[use][2]!=data[current][2])
            wrong_a=int(data[use][3]!=data[current][3])
            matching_stale=int(state=='stale' and data[use][0]==data[current][0])
        yield (t,current,latest,floor,use,state,wrong_total,wrong_a,matching_stale)
def longest(values):
    return max([sum(1 for _ in g) for wrong,g in itertools.groupby(values) if wrong]+[0])
def summarize(rows):
    a=[r[5] for r in rows]
    return [a.count('current'),a.count('stale'),a.count('held'),sum(r[6] for r in rows),sum(r[7] for r in rows),
            sum(r[8] for r in rows),longest(x=='stale' for x in a),longest(x=='held' for x in a),a[-1]]
def write(folder,name,head,rows):
    with (folder/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(head.split());w.writerows(rows)
def run(folder):
    folder.mkdir(exist_ok=True)
    data,audit=snapshots();grid=[];log=[]
    for a,b,c,r,rule in itertools.product(DELAYS,DELAYS,DELAYS,(0,1,2),RULES):
        key=[a,b,c,r,rule];path=list(play((a,b,c),r,rule,data))
        grid.append([*key,*summarize(path)])
        if (a,b,c,r) in [('0','0','0',1),('0','missing','missing',0),('3','3','9',0)]:
            log.extend([*key,*z] for z in path)
    start='delay_1 delay_2 delay_3 repeat_edition rule '
    write(folder,'controls','case edition status total_minutes a_minutes total_signal a_signal',audit)
    write(folder,'readings',start+'tick published highest min_required shown status total_wrong a_wrong stale_same_total',log)
    write(folder,'cases',start+'current stale held wrong_total wrong_a stale_same_total longest_stale longest_held final',grid)
    write(folder,'totals','rule histories readings current stale held wrong_total wrong_a stale_same_total final_stale final_held',
        [[rule,192,3840,*[sum(z[i] for z in grid if z[4]==rule) for i in range(5,11)],
          *[sum(z[-1]==flag for z in grid if z[4]==rule) for flag in ('stale','held')]] for rule in RULES])
if __name__=='__main__':run(Path(sys.argv[1]))
