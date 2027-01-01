"""Read-only scoped reconciliation of candidate links, source files and actual decisions."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import csv

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
REVIEW=ROOT/'review'
CASES=REVIEW/'decisions'
SNAP=HERE/'scope'
COMMUNITY=ROOT/'community'
ROBUST=REVIEW/'access/robust'
IDS=('D01','D02','G09','G15')
HOSTS=('PH-02','CP-01','PH-01','CP-02')
COUNTIES=('18089','18091','18127')


def check(value,msg):
    if not value:
        raise ValueError(msg)


def digest(b):
    return sha256(b).hexdigest()


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,strict=True))


def unique(rows,key='GEO_ID'):
    d={r[key]:r for r in rows}
    check(len(rows)==len(d) and all(d),'Duplicated or missing '+key)
    return d


def verify_sources():
    listing=HERE/'inputs.sha256'
    check(digest(listing.read_bytes())==(HERE/'frozen.txt').read_text().splitlines()[1].split()[0],'Manifest drift')
    for line in (listing.read_text()+(HERE/'scope.sha256').read_text()).splitlines():
        sha,path=line.split(maxsplit=1)
        check(digest((HERE/path).read_bytes())==sha,'Changed '+path)


def catalog():
    # Match file bytes by location. Screen references can be renumbered after other work.
    links={r['id']:set(r['project_links'].split('|')) for r in read(ROOT/'inputs/handoff/control/papers_50.csv') if r['id'] in IDS}
    assets=unique(read(SNAP/'assets.csv'),'ref')
    loc={(r['project'],r['file'],r['member']):r for r in assets.values()}
    names={(COMMUNITY/'tracts.csv').read_bytes():'digital',(COMMUNITY/'vehicles.csv').read_bytes():'vehicle',
           (REVIEW/'access/B28003.csv').read_bytes():'cross'}
    assigned_names={}
    original=defaultdict(set)
    rows=[]
    def record(host,path,member,role,expected=None):
        with ZipFile(ROOT/path) as z:
            check(len(z.namelist())==len(set(z.namelist())),'Nonunique archive members')
            blob=z.read(member)
        sha=digest(blob)
        a=loc[host,path,member]
        check(sha==a['bytes_sha'] and a['kind']==role and (expected is None or sha==expected),'Asset drift')
        if role=='assignment':
            original[host].add(blob)
            assigned_names[blob]=names.get(blob,member)
        if blob in names:
            rows.append(dict(input=names[blob],project=host,role=role,path=path,member=member,sha256=sha))
    for r in read(ROOT/'catalog/inputs.csv'):
        if r['id'] in HOSTS:
            record(r['id'],r['assignment'],r['kit_input'],'assignment',r['digest'])
    for f in ('device','vehicle','cross'):
        record('PH-01','review/travel_access/results/practice.zip','households/'+f+'.csv','practice')
    check(len(rows)==8 and set(original)==set(HOSTS),'Scope drift')
    def contents(projects):
        return set().union(*(original[k] for k in projects if k in HOSTS))
    def shared(left,right):
        return '|'.join(sorted(assigned_names[b] for b in contents(left)&contents(right)))
    pairs=[]
    alerts=read(SNAP/'matches.csv')
    summaries={(r['a'],r['b']):r for r in read(SNAP/'reuse.csv')}
    for a,b in combinations(IDS,2):
        L,R=links[a],links[b]
        before,after=shared(L,R),shared(L-R,R-L)
        m=summaries[a,b]
        hits=extra=0
        for match in alerts:
            if (match['a'],match['b'])!=(a,b):
                continue
            x,y=assets[match['ref_a']],assets[match['ref_b']]
            check(x['project'] in L-R and y['project'] in R-L and
                  x['bytes_sha']==y['bytes_sha']==digest((COMMUNITY/'tracts.csv').read_bytes()) and
                  x['content_sha']==y['content_sha']==match['content_sha'],'Unexpected match')
            if x['kind']==y['kind']=='assignment':
                hits+=1
            else:
                check('households/device.csv' in (x['member'],y['member']),'Unknown supplemental path')
                extra+=1
        check(int(m['shared_projects'])==len(L&R) and int(m['result'])==0 and
              hits==int(m['assignment_only'])==int(after=='digital') and int(m['input'])==int(bool(hits+extra)),
              'Revisit broad screen for '+a+'/'+b)
        pairs.append(dict(a=a,b=b,common_projects='|'.join(sorted(L&R)),before=before,after=after,
                          assignment_paths=hits,additional_paths=extra,matched_result_tables=0))
    return rows,pairs


def actual():
    rows=[]
    descriptors={
       'Tracts':('Marion','rule','frame','Marion'),
       'Weights':('NW','rule','view','Point'),
       'Transit':('timetable','max_drift','verified_routes','0'),
       'Catchments':('NW + fictional sites','plan','naive','4707'),
       'ReturnTrip':('timetable','choice','verified_routes','0')}
    for r in read(SNAP/'cases.csv')+read(SNAP/'followups.csv'):
        if r['project'] not in HOSTS or r['lab'] not in descriptors:
            continue
        path=ROOT/r['file']
        check(digest(path.read_bytes())==r['sha256'],'Changed case')
        scope,key,condition,value=descriptors[r['lab']]
        table=read(path)
        for side in ('a','b'):
            ix=int(r['row_'+side])
            cell=table[ix-2]
            check(cell[condition]==value and cell[key]==r['setting_'+side] and cell[r['field']]==r['value_'+side],
                  'Designated case changed')
            rows.append(dict(project=r['project'],lab=r['lab'],scope=scope,line=ix,control=key,setting=cell[key],
                             outcome=r['field'],value=cell[r['field']],path=r['file']))
    check(len(rows)==10,'Missing designated contrasts')
    return rows


def tracts():
    devices=unique(read(COMMUNITY/'tracts.csv'))
    vehicle=unique(read(COMMUNITY/'vehicles.csv'))
    cross=unique(read(REVIEW/'access/B28003.csv'))
    travel=unique(read(REVIEW/'travel_access/results/tracts.csv'),'tract')
    robust=unique(read(ROBUST/'tract_counts.csv'))
    check(devices.keys()==vehicle.keys()==cross.keys()==travel.keys() and devices.keys()<=robust.keys(),'Different keys')
    groups=defaultdict(list)
    out=[]
    for g,r in robust.items():
        check(len(g)==20 and g.startswith('1400000US18') and g[9:].isdigit(),'Invalid GEO_ID')
        county=g[9:14]
        n,d,bb,comp,cb,none=(int(r[k]) for k in ('B28001_E001','B28001_E011','B28002_E004',
                                                'B28003_E002','B28003_E004','B28003_E006'))
        x=d+cb-bb
        h=n-bb
        check(n==int(r['B28002_E001'])==int(r['B28003_E001'])==comp+none and d==none and
              0<=cb<=min(bb,comp) and 0<=x<=min(d,h)<=n and
              all(r['B28001_M001']==r[f'B2800{i}_M001'] for i in (2,3)),'Digital identity')
        if county=='18097':
            check(g not in devices,'Marion in Northwest')
            groups['Marion'].append((n,d,h,x))
            continue
        check(county in COUNTIES,'Unknown frame')
        a,b,c=devices[g],vehicle[g],cross[g]
        check(all(a[k]==b[k] for k in ('NAME','lat','lon')) and all(r[k]==v for t in (a,c) for k,v in t.items() if k in r)
              and int(b['B08201_E001'])==n and b['B08201_M001']==r['B28001_M001'],'Extract mismatch')
        v=int(b['B08201_E002'])
        z0,z1=max(0,x+v-n),min(x,v)
        check(0<=v<=n and list(travel[g].values())==list(map(str,[g,county,n,v,x,z0,z1])),'Boundary mismatch')
        groups['NW'].append((n,d,h,x))
        out.append(dict(tract=g,county=county,N=n,D=d,H=h,X=x,V=v,low=z0,high=z1))
    frames=[]
    for old in read(ROBUST/'tables/frames.csv'):
        key=old['frame']
        source=groups[key]
        zero=sum(t[0]==0 for t in source)
        check(list(old.values())==list(map(str,[key,len(source),zero,len(source)-zero,*map(sum,zip(*source))])),
              'Frame discrepancy')
        frames.append(dict(**old,V=sum(t['V'] for t in out) if key=='NW' else '',shared_NW_ids=len(out) if key=='NW' else 0))
    check(len(out)==206 and len(frames)==2,'Frame count')
    return sorted(out,key=lambda t:t['tract']),frames


def selection(data):
    totals={k:sum(t[k] for t in data) for k in ('D','H','V')}
    def best(score):
        return [t['tract'] for t in sorted((r for r in data if r['N']),key=lambda t:(-score(t),t['tract']))[:10]]
    sums=lambda r:sum(r[k] for k in totals)
    lists={
      'original':best(lambda r:min(Fraction(r[k],r['N']*totals[k]) for k in ('D','H'))),
      'X_count':best(lambda r:r['X']),
      'X_share':best(lambda r:Fraction(r['X'],r['N'])),
      'equal':best(lambda r:Fraction(sums(r),r['N'])),
      'regional':best(lambda r:Fraction(sum(r[k]*totals[k] for k in totals),r['N'])),
      'counts':best(sums)}
    old=read(COMMUNITY/'results/PH-02.csv')
    check(lists['original']==old[0]['detail'].split() and 'central, broadband central' in old[0]['setting'],'Original list')
    prior=read(COMMUNITY/'results/CP-01.csv')
    for i,key in enumerate(('equal','counts','regional')):
        check(lists[key]==prior[i]['detail'].split() and prior[i]['setting'].startswith('Point'),'CP historical list')
    for row in read(REVIEW/'community_weights/results/comparison.csv'):
        if row['view']=='Point' and row['slots']=='10' and row['rule'] in ('equal','regional'):
            check(lists[row['rule']]==row['ids'].split(),'CP weights list')
    archived=read(ROBUST/'tables/primary_witness.csv')
    for key in ('original','X_count','X_share','minimax'):
        rs=[r for r in archived if r['frame']=='NW' and r['rule']==key and r['selected']=='1']
        check(len(rs)==10 and all([r[k] for k in ('width','model','objective','k')]==['1/4','nested','X','10'] for r in rs),'PH case')
        prior_ids=sorted(r['GEO_ID'] for r in rs)
        if key=='minimax':
            lists[key]=prior_ids
        else:
            check(sorted(lists[key])==prior_ids,'PH comparator drift')
    check(all(len(set(s))==10 and set(s)<={t['tract'] for t in data if t['N']} for s in lists.values()),'Invalid shortlist')
    return lists
