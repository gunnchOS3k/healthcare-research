"""Private G3 screen. No writes unless --write is selected, apart from scratch generator copies."""
from collections import defaultdict
import csv
import io
import os
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from checks import (D, C, require, index, digest, rows, generator_replay,
                    check_operations, census, mixed)

ROUTES = {
    'operations': 'HA-01 HA-03 HA-04 FS-02', 'community': 'PH-02 CP-01 PH-03 CP-04',
    'finance': 'HF-01 HF-02', 'informatics': 'HI-01 HI-02 HI-04 HI-05', 'benchmark':'HQ-01',
    'extensions/tech':'HI-03 DH-01 WR-01 AI-01','extensions/ops':'RA-02 SC-01 EX-01 HW-02 OR-01',
    'extensions/people':'PH-01 CP-02 VC-01 HW-01 HQ-05'
}
SPECIAL = {
    'HA-01':'visits.csv', 'HA-03':'requests.csv ../HA-04/discharges.csv',
    'HA-04':'discharges.csv', 'FS-02':'releases.csv','HF-01':'inputs.json','HF-02':'terms.json',
    'PH-02':'tracts.csv replicates.csv','CP-01':'tracts.csv vehicles.csv','CP-04':'routing.csv referrals.csv',
    'PH-03':'directory.csv','HQ-01':'input.csv'
}
AGG = {'PH-01','CP-01','PH-02','CP-02','HQ-01'}
POL = {'GH-01','GH-03','GH-04','HP-01'}
EXCEPTIONS = AGG | POL | {'PH-03'}
SCOPE = {
    'PH-01':('ACS area extracts','Census','Four historical timetable rows and service hours outside kit'),
    'PH-02':('ACS estimates and variance replicates','Census','Alternative tract sets and scenario limits'),
    'CP-01':('Two ACS extracts with shared origins','Census','Weights are preferences on shared margins'),
    'CP-02':('ACS origins plus fictional sites','Census + fixture','Overlap scenarios do not supply observed attendance'),
    'HQ-01':('CMS two-measure facility extract','CMS','Only one measure enters the linked omission scenarios'),
    'PH-03':('Dated page locators only','page references','Held reviewer codes and assumed expiry outside kit'),
    'GH-01':('Service labels plus scenario roles','definitions','Separate VA and Helsinki documentary frame'),
    'GH-03':('One survey percentage, one missing and five invented','ONC + descriptions',
             'Separate screens omit fields and mask metadata'),
    'GH-04':('Fictional journeys with partial public rules','definitions','Additional day and service assumptions'),
    'HP-01':('Fictional review flags with public context','definitions','Additional messaging scenarios'),
    'GH-05':('Fictional cohorts','fixture','International definitions only, no national percentages imported'),
    'HP-02':('Fictional claims','fixture','FDA background does not supply checklist responses'),
    'HE-04':('Fictional responses and case text','fixture','Scorer features stored separately from learner scripts'),
    'HA-01':('Rounded day generated independently of historical release','fixture','Scenario comparison uses other days and full precision'),
    'FS-02':('Derived from HA-04 discharges','fixture','Linked ward model reuses the opening clearance rows'),
    'HI-05':('Fictional session and motion windows','fixture','Schema, receivers and mutation tests are separate materials'),
    'HI-02':('Fictional visits and people','fixture','Schema, receivers and mutation tests are separate materials'),
    'CP-04':('Fictional unit routes','fixture','No PH-03 page identities despite common review folder'),
    'HQ-02':('Fictional reports and roster','fixture','No CMS facility linkage despite common review folder'),
    'HQ-03':('Fictional cohort','fixture','No CMS facility linkage despite common review folder'),
    'GH-02':('Fictional claims','fixture','Unrelated to role map and national percentages'),
    'HP-04':('Fictional demand','fixture','No actual payment rates imported')
}
# Material that would change the scope of the exercise. These are review prompts only.
TRIGGERS = {
    'area': 'PH-01 PH-02 CP-01 CP-02',
    'facility': 'HQ-01',
    'directory': 'PH-03',
    'survey': 'GH-03',
    'policy': 'GH-01 GH-04 HP-01',
    'worker': 'HW-01 HW-02 HW-03 HW-04 HW-05 GH-05',
    'sensor': 'DH-01 DH-03 HI-03 HI-05 WR-01 WR-02 WR-03 WR-04 WR-05 HG-02',
    'user': 'PE-01 PE-02 PE-03 PE-04 PE-05 HE-01 HE-02 HE-03 HE-04 HE-05 PH-05 DH-04 EX-03 AI-04 AI-05',
    'research': 'RA-01 RA-02 RA-03 RA-04 RA-05 EX-04',
    'system': 'HI-01 HI-02 HI-04 HG-01 HG-03 HG-04 HG-05 HP-02 HP-03 HP-05 HC-01 HC-02 HC-03 HC-04 HC-05 DH-05',
    'terms': 'HF-01 HF-02 HF-03 HF-04 HF-05 HS-01 HS-02 HS-03 HS-04 HS-05 DH-02 SC-01 SC-02 SC-03 SC-04 SC-05 VC-01 VC-02 VC-03 VC-04 VC-05 HP-04 GH-02',
    'flow': 'HA-01 HA-02 HA-03 HA-04 HA-05 HQ-02 HQ-03 HQ-04 HQ-05 OR-01 OR-02 OR-03 OR-04 OR-05 EX-01 EX-02 EX-05 FS-01 FS-02 FS-03 FS-04 FS-05 AI-01 AI-02 AI-03 CP-03 CP-04 CP-05 PH-04 SP-01 SP-02 SP-03 SP-04 SP-05'
}

REF_KEYS = {'PH-01':['PH01B08201','PH01Gaz2024','PH01Summary'],'CP-02':['CP02ACS2024'],
            'PH-02':['PH02B28001','PH02B28002']}
DEPENDS = {'PH-01':'extensions/people/README.md', 'PH-03':'community/codes.csv',
           'PH-02':'community/rebuild.log','CP-01':'community/rebuild.log','CP-02':'community/rebuild.log',
           'HQ-01':'review/quality_context/sources.md','GH-01':'review/crosswalk/evidence.md',
           'GH-03':'models/equity.md','GH-04':'review/policy_endpoints/sources.md',
           'HP-01':'review/policy_endpoints/sources.md','GH-05':'review/retention_training/evidence.md',
           'HE-04':'training/rubric.md','HA-01':'operations/run.py','FS-02':'operations/HA-04/discharges.csv',
           'EX-01':'../projects/HA-01/results/visits.csv'}

def display(p):
    return os.path.relpath(p.resolve(),C)

def read(name):
    return rows((C/name).read_bytes())

def csv_bytes(records):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    return out.getvalue().encode()

def check_freeze():
    for line in (D/'freeze.txt').read_text().splitlines()[1:]:
        h, name = line.split()
        require(digest((D/name).read_bytes())==h, 'version drift '+name)

def modules():
    all_routes = dict(ROUTES)
    for r in read('modules.csv'):
        require(r['module'] not in all_routes, 'duplicate module')
        all_routes[r['module']] = r['projects']
    return {k:r['module'] for k,r in index([dict(id=k,module=m) for m,ids in all_routes.items()
                                           for k in ids.split()],'id').items()}

def get_sources(k,module,original):
    if module.startswith('extensions/'):
        page = C.parent/'projects'/k
        paths = [page/p for p in original[k]['inputs'].split('|')]
        origin = module
        declaration = page/'README.md'
    else:
        page = C/module/k if module!='benchmark' else C/module
        if k in SPECIAL:
            home = C/module if module=='community' else page
            paths = [home/p for p in SPECIAL[k].split()]
        else:
            paths = list((page/'inputs').iterdir())
        origin = display(page)
        declaration = C/module/('protocol.md' if module=='supplies' else 'README.md')
    require(paths and all(p.is_file() and not p.is_symlink() for p in paths), k+' source type')
    require(len({p.name for p in paths})==len(paths), k+' ambiguous source')
    return origin, page, declaration, {p.name:p.resolve() for p in paths}

def check_kit(k,reg,manifest,doc,files,members):
    names = {**files,'START.txt':None,'challenge.md':None}
    require(len(members)==len(names) and set(members)==set(names)==set(reg['allowlist'].split('; '))
            and int(reg['files'])==len(names),k+' assignment membership')
    require(members['challenge.md'].startswith((doc/'challenge.md').read_bytes().rstrip()+b'\n\n## Reconstruction notes'),
            k+' base instructions')
    require({i for who,i in manifest if who==k}==files.keys(),k+' catalog membership')
    for name,path in files.items():
        m = manifest[k,name]
        require(m['assignment']==f'labs/{k}/practice.zip' and m['lesson']==f'labs/{k}/lesson.md'
                and m['implementation']==reg['source'],k+' catalog route')
        payload=members[name]
        require(payload==path.read_bytes(),k+' direct source')
        require(digest(payload)==m['digest'] and int(m['size_bytes'])==len(payload),k+' input digest')

def linked(k,decision):
    local=Path(decision['file'])
    require(not local.is_absolute() and '..' not in local.parts and local.is_relative_to(decision['source'])
            and decision['source'].startswith('review/'),k+' supplemental path')
    require(digest((C/local).read_bytes())==decision['sha256'],k+' supplemental version')
    require((C/decision['source']/'README.md').is_file(),k+' supplemental note')

def evidence_type(k):
    if k in AGG: return 'Public aggregates with exploratory scenarios'
    if k in POL: return 'Public definitions with illustrative cases'
    if k=='PH-03':return 'Public directory pages'
    return 'Synthetic exercise'

def implementation(k, m, a, r):
    if m=='operations':name=k+'/results.csv'
    elif m=='informatics':name='trials.csv' if k in ('HI-02','HI-05') else 'audit.csv'
    else:name=k+'.csv'
    path = C/m/('' if m=='operations' else 'results')/name
    require(a['primary']==name and a['module']==m and (C/m/'run.py').is_file(),k+' module')
    require(a['status']=='identical' and a['stored_sha256']==a['rerun_sha256']==digest(path.read_bytes()),
            k+' historical replay version')
    table = list(csv.reader(io.StringIO(path.read_text(encoding='utf-8-sig'))))
    if m=='informatics':
        require(table[0][0]=='project',k+' shared key')
        table = [table[0][1:]] + [s[1:] for s in table[1:] if s[0]==k]
    comparison = list(csv.reader(io.StringIO((C/'labs'/k/'comparison.csv').read_text())))
    require(table==comparison and str(len(table)-1)==a['records']==r['rows'], k+' primary output')
    return display(path)

def connection(k, earlier):
    if k=='HA-01':return 'Historical visit list replaced by new day'
    if k=='PH-02':return 'Historical extract plus variance replicates'
    if k in earlier:return 'All registered source inputs retained'
    if k=='HA-03':return 'Includes HA-04 discharge stream'
    if k=='FS-02':return 'Derived from HA-04, different bytes'
    return 'Continuation assignment'

def collect():
    hand = index(read('inputs/handoff/control/projects_120.csv'),'id')
    reg = index(read('../registry/projects.csv'),'id')
    historical = index(read('../registry/cases.csv'),'project')
    sources = index(read('../registry/sources.csv'),'key')
    projects = index(read('records/projects.csv'),'id')
    learner = index(read('records/learning.csv'),'id')
    kit = index(read('labs/catalog.csv'),'id')
    applied = index(read('audit/applied_rebuild.csv'),'project')
    decision = index(read('review/decisions/cases.csv'),'project')
    entries = index(read('catalog/inputs.csv'),'id','kit_input')
    limits = index([dict(id=s.split(' ',1)[0],hold=s.split(' ',1)[1]) for s in
                    (D/'limits.txt').read_text().splitlines()],'id')
    group = modules()
    trigger = index([dict(id=k,topic=topic) for topic,ids in TRIGGERS.items() for k in ids.split()],'id')
    for mapping in [reg,projects,learner,kit,applied,decision,limits,group,trigger]:
        require(len(mapping)==120 and mapping.keys()==hand.keys(), 'ID universe')
    require(len(entries)==171 and {k for k,_ in entries}==hand.keys(),'input universe')
    require(len(historical)==18 and historical.keys()=={k for k,x in hand.items() if x['baseline']=='reference'},
            'reference mapping')
    files, input_blobs, table = {}, {}, []
    for order,(k,h) in enumerate(hand.items(),1):
        r,p,dec,m = kit[k],projects[k],decision[k],group[k]
        require(str(order)==p['order']==h['order'] and reg[k]['title']==h['title']
                and reg[k]['artifact']==p['deliverable_to_check']==h['planned_output'],k+' scope identity')
        require(p['basis']==r['evidence']==evidence_type(k),k+' assignment classification')
        require((dec['context']!='Synthetic exercise')==(k in EXCEPTIONS | {'GH-05'}),k+' linked context')
        for key in REF_KEYS.get(k,[]):
            require(sources[key]['project_id']==k and sources[key]['url'].startswith('https://'),k+' source key')
        linked(k,dec)
        origin, doc, declaration, paths = get_sources(k,m,historical)
        require(r['source']==origin,k+' implementation origin')
        if k not in EXCEPTIONS:
            require(re.search(r'\b(?:fiction\w*|synthetic\w*|invented|hypothetical|illustrative|made.up|simulated|constructed|artificial|mock|toy)\b',
                              declaration.read_text(), re.I),k+' missing simulation context')
        impl = implementation(k,m,applied[k],r)
        require(learner[k]['independent']==f'labs/{k}/practice.zip' and learner[k]['guide']==f'labs/{k}/lesson.md'
                and (C/learner[k]['guide']).is_file(),k+' lesson link')
        target = C/learner[k]['independent']
        require(digest(target.read_bytes())==r['kit_sha256'],k+' package version')
        with ZipFile(target) as z:
            require(len(z.namelist())==len(set(z.namelist())),k+' duplicate archive name')
            members={n:z.read(n) for n in z.namelist()}
        check_kit(k,r,entries,doc,paths,members)
        if k in historical:
            orig = {Path(s).name:(C.parent/'projects'/k/s).read_bytes()
                    for s in historical[k]['inputs'].split('|')}
            require(set(orig)==set(paths)-({'replicates.csv'} if k=='PH-02' else set()),k+' baseline members')
            require(all((members[n]==b)==(k!='HA-01') for n,b in orig.items()),k+' baseline parity')
        for n in sorted(paths):
            input_blobs[k,n]=members[n]
            files[k,n]=display(paths[n])
        scope,basis,side = SCOPE.get(k,('Fictional exercise','fixture','Separate simulated decision'))
        evidence = DEPENDS.get(k,dec['source']+'/README.md')
        require((C/evidence).is_file() and declaration.is_file(),k+' missing authority record')
        table.append(dict(order=order,id=k,assignment_scope=scope,source_review=basis,
                          source_note=display(declaration),historical_data_keys='|'.join(REF_KEYS.get(k,[])),
                          baseline_relation=connection(k,historical),
                          practice_files=len(paths),generator_matches=0,identical_to='',primary_table=impl,
                          linked_decision=dec['file'],decision_context=dec['context'],boundary=side,
                          supporting_record=evidence,limitation=limits[k]['hold'],human_review_route=trigger[k]['topic'],
                          intended_use='Private exercise only. Release held.',ethics='Human assessment open'))
    return table, files, input_blobs

def type_for(k,n,replayed):
    if k in ('PH-01','PH-02','CP-01','CP-02') and n!='partners.csv':
        return 'ACS aggregate replicates' if n=='replicates.csv' else 'ACS aggregate extract'
    if k=='HQ-01':return 'CMS facility aggregates'
    if k=='PH-03':return 'historical page references'
    if k=='GH-03':return 'survey metadata, one reported estimate and invented examples'
    if k=='GH-01':return 'institution labels and hypothetical role assignments'
    if k=='GH-04' or k=='HP-01':return 'fictional records with external definitions in instructions'
    if k=='FS-02' or k=='HA-01':return 'independently calculated simulation'
    if (k,n) in replayed:return 'replayed synthetic generator'
    return 'documented scenario fixture'

def build():
    check_freeze()
    projects,raw,inputs = collect()
    measures = {**check_operations(inputs), **census(inputs), **mixed(inputs)}
    replayed = generator_replay(inputs)
    grouped = defaultdict(list)
    for key, data in inputs.items():grouped[digest(data)].append(key)
    linked = {i:s for s,items in enumerate([v for v in grouped.values() if len(v)>1],1) for i in items}
    shared = [dict(group=linked[v[0]],uses=len(v),members='|'.join(k+'/'+n for k,n in v))
              for v in grouped.values() if len(v)>1]
    require(len(replayed)==31 and len(grouped)==163 and len(shared)==7,'unexpected source counts')
    lineage=[]
    for (k,n),path in raw.items():
        trace = replayed.get((k,n),'')
        if k in ('HA-01','FS-02'):trace='review/source_rights/checks.py'
        lineage.append(dict(id=k,member=n,direct_source=path,material=type_for(k,n,replayed),
                            reconstruction=trace,shared_group=linked.get((k,n),'')))
    for r in projects:
        k=r['id']
        r['generator_matches']=sum(1 for t,_ in replayed if t==k)
        r['identical_to']='|'.join(sorted({t for who,n in inputs if who==k
                                          for t,_ in grouped[digest(inputs[who,n])] if t!=k}))
    measures.update(projects=len(projects),practice_files=len(lineage),distinct_inputs=len(grouped),
                    shared_groups=len(shared),shared_occurrences=len(linked),
                    projects_sharing_bytes=len({k for k,_ in linked}),regenerated_files=len(replayed),
                    projects_with_generator=len({k for k,_ in replayed}),
                    nonfixture_catalog_labels=len(EXCEPTIONS),nonfixture_decision_labels=sum(
                        r['decision_context']!='Synthetic exercise' for r in projects))
    return {'evidence.csv':csv_bytes(projects),'lineage.csv':csv_bytes(lineage),
            'shared.csv':csv_bytes(shared),'controls.csv':csv_bytes(
                [dict(check=k,count=n) for k,n in measures.items()])}

if __name__=='__main__':
    require(sys.argv[1:] in ([],['--write']), 'usage: python3 -B run.py [--write]')
    result=build()
    for name,payload in result.items():
        if sys.argv[1:]:(D/name).write_bytes(payload)
        require((D/name).read_bytes()==payload,'review drift '+name)
    print(result['controls.csv'].decode().rstrip())
