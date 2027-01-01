"""Internal PE-04 version exercise. There is no external action or approval workflow."""
import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE/'results'
SUFFIX = ('ready', 'opened')
EDITIONS = {'E480': 480, 'E960': 960}
LINKS = {
    'source': (),
    'count': ('source',),
    'time': ('source',),
    'window': ('source',),
    'description': ('count','time','window'),
    'reader': ('count','description'),
    'practitioner': ('time',),
    'poster': ('count','time','window','description'),
    'archive': ('reader','practitioner','poster'),
}
# Each list determines which fields appear in its internal figure checklist.
PANELS = {'count': ('cases','first_closures','closed_now'),
          'time': ('cases','first_misses','busy','unresolved_min','Q08_open_min'),
          'window': ('first_closures','mature','mature_returns','return_min','return_max')}
HOLD = 'internal rehearsal only'
PENDING = 'unconfirmed'
MISSING = {
    'reader':'Comprehension, accessibility, purpose and evidence limits',
    'practitioner':'Workflow evidence, local authority, operational costs and scope',
    'poster':'Venue, rights, prior disclosure, accessibility, authorship and AI history',
    'archive':'Stewardship, permissions, retention, version history and destination',
}
COLUMNS = ('edition','rule','decision_line','event_lines','work_lines','Q08_line',
           'cases','first_misses','first_closures','closed_now','busy','unresolved_min',
           'Q08_open_min','mature','mature_returns','return_min','return_max')


def require(test, message):
    if not test:
        raise ValueError(message)


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',',':'), ensure_ascii=False,
                      allow_nan=False).encode('utf8')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def table(rows, columns=None):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=columns or tuple(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode('utf8')


def verify_files():
    locked = {}
    for f in ('inputs.sha256','plans.sha256'):
        for line in (HERE/f).read_text().splitlines():
            expected, rel = line.split('  ',1)
            require(rel not in locked and sha((HERE/rel).read_bytes())==expected,
                    'source or design version differs: '+rel)
            locked[rel]=expected
    require(len(locked)==18,'input manifest coverage')
    locked['rehearse.py']=sha(Path(__file__).read_bytes())
    return sha(encode(locked))


def read(filename):
    with (HERE/filename).open(newline='',encoding='utf8') as f:
        reader=csv.DictReader(f)
        return [(reader.line_num, r) for r in reader]


def reconstruct():
    build=verify_files()
    raw=dict((r['case'],r) for n,r in read('../../escalation/PE-04/inputs/complaints.csv'))
    trace={r['case']:r for n,r in read('../../escalation/results/PE-04-trace.csv')
           if r['setting']=='unit A starts 0 transfer 0' and r['change']=='unchanged'}
    prior=read('../voice_response/results/cases.csv')
    require(len(prior)==1008 and all(x['resolution']=='unknown' for _,x in prior), 'unknowns')
    base={r['case']:r for n,r in prior if tuple(r[f] for f in
          ('route','A_start','transfer','extra_window','queue'))==('unit','0','0','60','fifo')}
    require(len(raw)==12 and raw.keys()==trace.keys()==base.keys(), 'original cases')
    data={t:read('../resolution/results/'+t+'.csv') for t in ('cases','decisions','work')}
    html=(HERE/'../resolution/results/index.html').read_text()
    payload=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',
                                 html,re.S)[1])
    for name in ('cases','decisions'):
        require(len(data[name])==len(payload[name]),'dashboard row count')
        for (line,row), embedded in zip(data[name],payload[name]):
            require({k:'' if x is None else str(x) for k,x in embedded.items()}==row,
                    f'dashboard {name} row {line}')
    summaries, times, jobs = [], [], []
    for edition,cut in EDITIONS.items():
        for rule in SUFFIX:
            def selected(name):
                return [(line,r) for line,r in data[name] if
                        (r['route'],r['reviewers'],r['cut'],r['rule'])==('local','1',str(cut),rule)]
            ((line,decision),)=selected('decisions')
            events=selected('cases')
            work=selected('work')
            require(len(events)==12 and {e['case'] for _,e in events}==set(raw), 'paired cases')
            result=dict(edition=edition, rule=rule, decision_line=line,
                        event_lines=span(events),work_lines=span(work),cases=len(events))
            ticks={'first_misses':0,'first_closures':0,'closed_now':0,'busy':0,
                   'unresolved_min':0,'mature':0,'mature_returns':0,'return_min':0,'return_max':0}
            completed={}
            last=0
            for n,r in sorted(work,key=lambda x:int(x[1]['start'])):
                start,end=int(r['start']),int(r['observed_end'])
                require(last<=start<end<=cut,'overlap or time after cutoff')
                last=end
                ticks['busy']+=end-start
                if r['complete']=='1':
                    key=(r['case'],r['step'])
                    require(key not in completed,'double work')
                    completed[key]=end
                jobs.append(dict(edition=edition,rule=rule,case=r['case'],step=r['step'],
                                 start=start,end=end,complete=r['complete']))
            for n,e in events:
                k=e['case']
                o,due,response=map(int,(e['opened'],e['first_due'],e['response']))
                require(raw[k]['opened']==trace[k]['opened']==e['opened'] and
                        due==o+int(raw[k]['budget'])==int(base[k]['first_due'])==int(trace[k]['due'])
                        and response==int(trace[k]['response'])==int(base[k]['response'])
                        and e['source_resolution']=='unknown','response evidence')
                first,back,second=(int(e[f]) if e[f] else None for f in ('first','back','second'))
                require(first==completed.pop((k,'1'),None) and second==completed.pop((k,'2'),None),
                        'closure without observed completion')
                require((first is None or o<=first<=cut) and
                        (back is None or first is not None and first<back<=cut) and
                        (second is None or back is not None and back<=second<=cut),'event order')
                open_time=(cut if first is None else first)-o
                if back is not None:
                    open_time+=(cut if second is None else second)-back
                require(int(e['unresolved_min'])==open_time, 'elapsed time')
                ticks['unresolved_min']+=open_time
                ticks['first_misses']+=response>due
                if first is not None:
                    ticks['first_closures']+=1
                    ticks['closed_now']+=back is None or second is not None
                    mature=cut-first>=240
                    early=back is not None and back-first<=240
                    ticks['mature']+=mature
                    ticks['mature_returns']+=mature and early
                    ticks['return_min']+=early
                    ticks['return_max']+=early or (not mature and back is None)
                if k=='Q08':
                    result.update(Q08_line=n,Q08_open_min=open_time)
                times.append(dict(edition=edition,rule=rule,case=k,opened=o,due=due,
                                  response=response,first=e['first'],back=e['back'],second=e['second']))
            require(not completed,'unmapped completed work')
            for field,v in dict(cases=12,**ticks).items():
                require(v==int(decision[field]),f'{edition} {rule} {field}')
            result.update(ticks)
            summaries.append(result)
    return build, summaries, times, jobs


def span(rows):
    ns=[i for i,r in rows]
    require(ns==list(range(min(ns),max(ns)+1)), 'non-contiguous source locator')
    return f'{ns[0]}-{ns[-1]}'


def graph(build, summaries):
    nodes={}
    for edition,cut in EDITIONS.items():
        pair=[x for x in summaries if x['edition']==edition]
        require([r['rule'] for r in pair]==list(SUFFIX), 'rule order')
        version=sha(encode([build,edition,pair]))
        for role,parents in LINKS.items():
            node=edition+'.'+role
            dependencies={edition+'.'+p:nodes[edition+'.'+p]['fingerprint'] for p in parents}
            record=dict(asset=node, edition=edition, snapshot=version, build=build,
                        purpose=HOLD, clearance=PENDING, cut_minutes=cut, local_reviewers=1,
                        parents=dependencies, route='local', basis='fictional PE-04',
                        needs=MISSING.get(role,'Human source and representation checks'),
                        measures={})
            if role in PANELS:
                record['measures']={r['rule']:{f:r[f] for f in PANELS[role]} for r in pair}
            if role=='source':
                record['locators']=[{f:r[f] for f in COLUMNS[:6]} for r in pair]
            record['fingerprint']=sha(encode(record))
            nodes[node]=record
    return nodes


def validate(records, action='inspect'):
    """Fail closed. There is no state that accepts an external or approval action."""
    require(action=='inspect','only local inspection is supported')
    expected=graph(*reconstruct()[:2])
    require(isinstance(records,dict) and set(records)==set(expected),'inventory differs')
    for key,ref in expected.items():
        require(encode(records[key])==encode(ref), 'inconsistent edition or unsupported field: '+key)
    return HOLD


def descendants(nodes,seeds):
    affected=set(seeds)
    require(affected and affected<=set(nodes),'unknown seed')
    for _ in range(len(nodes)):
        before=len(affected)
        affected.update(k for k,n in nodes.items() if set(n['parents']) & affected)
        if len(affected)==before:
            return affected
    raise ValueError('reach did not settle')


def incident_log(nodes):
    validate(nodes)
    events=[]
    for _,r in read('incidents.csv'):
        seeds=r['seed_assets'].split('|')
        affected=descendants(nodes,seeds)
        events.append(dict(incident=r['incident'],seed_assets=r['seed_assets'],
                      quarantine_count=len(affected),retained_under_hold=len(nodes)-len(affected),
                      quarantine='|'.join(sorted(affected)),excluded='|'.join(sorted(set(nodes)-affected)),
                      copy_confirmation=PENDING,external_action='none'))
    return events


def practice(events,work,links):
    files={'events.csv':table(events),'work.csv':table(work),'links.csv':table(links)}
    for f in ('learn.md','channels.md','incidents.csv'):
        files[f]=(HERE/f).read_bytes()
    files['checks.csv']=table([dict(edition=e,rule=r) for e in EDITIONS for r in SUFFIX],
                              ['edition','rule']+list(COLUMNS[6:])+['uncertainty','hold_reason'])
    files['recall.csv']=table([dict(incident=r['incident']) for _,r in read('incidents.csv')],
                             ['incident','affected','unaffected','missing_evidence','next_check'])
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for name,raw in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(name),raw)
    return buf.getvalue()


def figures(nodes,summaries):
    """Cell-level reading prompts. Explicit frame distinguishes totals and counts."""
    meanings={
        'cases':('openings','all synthetic cases','Closed at cutoff denominator'),
        'first_closures':('cases','all openings','Ever closed by cutoff'),
        'closed_now':('cases','all openings','Closed at cutoff'),
        'first_misses':('cases','all openings','First responses'),
        'busy':('staffed minutes','one reviewer','Reviewer minutes used'),
        'unresolved_min':('case-minutes','all open intervals','Unresolved case-minutes'),
        'Q08_open_min':('case-minutes','Q08 only','Q08 case history'),
        'mature':('cases','first closures with 240 minutes observed','Full windows only denominator'),
        'mature_returns':('cases','complete 240-minute windows','Full windows only numerator'),
        'return_min':('cases','all first closures','Lower return count'),
        'return_max':('cases','all first closures','Upper return count'),
    }
    index=[]
    for r in summaries:
        for role,measures in PANELS.items():
            node=nodes[r['edition']+'.'+role]
            for field in measures:
                unit,frame,label=meanings[field]
                case=field=='Q08_open_min'
                file='cases.csv' if case else 'decisions.csv'
                row=r['Q08_line' if case else 'decision_line']
                col='unresolved_min' if case else field
                index.append(dict(panel=node['asset'],rule=r['rule'],quantity=field,
                    cut_minutes=node['cut_minutes'],value=r[field],unit=unit,frame=frame,
                    source='../resolution/results/'+file,line=row,column=col,
                    display_check=label,snapshot=node['snapshot'],panel_digest=node['fingerprint']))
    return index


def render():
    build, summaries, times, work=reconstruct()
    nodes=graph(build,summaries)
    links=[dict(asset=k,parents='|'.join(n['parents'])) for k,n in nodes.items()]
    manifest=[dict(asset=k,snapshot=n['snapshot'],node_digest=n['fingerprint'],
                   parents='|'.join(n['parents']),purpose=n['purpose'],clearance=n['clearance'],
                   needs=n['needs']) for k,n in nodes.items()]
    return {'checks.csv':table(summaries,COLUMNS), 'dependencies.csv':table(manifest),
            'figures.csv':table(figures(nodes,summaries)),
            'inventory.json':json.dumps(nodes,indent=2,sort_keys=True).encode()+b'\n',
            'impact.csv':table(incident_log(nodes)), 'practice.zip':practice(times,work,links)}


def check_or_make(target=REPORT,create=False):
    expected=render()
    if create:
        target.mkdir(parents=False,exist_ok=False)
        for name,content in expected.items():
            (target/name).write_bytes(content)
    require({p.name for p in target.iterdir()}==set(expected),'incomplete or unexpected files')
    for name,blob in expected.items():
        p=target/name
        require(p.is_file() and not p.is_symlink() and p.read_bytes()==blob,'wrong copy: '+name)
    return HOLD


if __name__=='__main__':
    cli=argparse.ArgumentParser(description='Private inspection only')
    cli.add_argument('--build',action='store_true',help='Create results once, refusing overwrite')
    cli.add_argument('--incident',choices=[r['incident'] for _,r in read('incidents.csv')])
    args=cli.parse_args()
    print(check_or_make(create=args.build))
    if args.incident:
        nodes=json.loads((REPORT/'inventory.json').read_text())
        validate(nodes)
        print(json.dumps(next(r for r in incident_log(nodes) if r['incident']==args.incident),indent=2))
