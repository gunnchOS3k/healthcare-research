"""Check catalog integrity, optionally compare to the original checkout. No writes."""
import csv, hashlib, sys
from pathlib import Path
from collections import Counter
home=Path(__file__).resolve().parents[1]
def demand(ok,message):
    if not ok: raise ValueError(message)
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def data(name,n,key):
    rows=read(home/'control'/(name+'.csv'))
    demand(len(rows)==n and len({r[key] for r in rows})==n,name+' count or duplicate')
    return rows
p=data('projects_120',120,'id')
m=data('papers_50',50,'id')
v=data('outlets',19,'key')
d=data('draft_inventory_18',18,'document_id')
s=data('source_review_55',55,'key')
t=data('tracks',16,'track')
P={r['id'] for r in p}
M={r['id'] for r in m}
venues={r['venue']:r['source'] for r in v}
demand(len({r['program'] for r in p})==24 and len({r['environment'] for r in p})==4,'programs/environments')
demand(Counter(int(r['batch']) for r in p)=={i:6 for i in range(1,21)},'batches')
demand([int(r['order']) for r in p]==list(range(1,121)),'order')
demand(sum(r['baseline']=='reference' for r in p)==18,'references')
demand(sum(r['baseline']=='working draft' for r in m)==17,'manuscripts')
demand(len({r['id'][0] for r in m})==7,'series')
demand(sum(r['related_paper_ids']=='Standalone portfolio' for r in p)==6,'portfolio')
for r in m:
    demand(set(r['project_links'].split('|'))<=P and r['specific_next_test'],r['id'])
    demand(r['primary']!=r['alternative'] and venues[r['primary']]==r['url'] and venues[r['alternative']]==r['alternative_url'],r['id']+' outlets')
for r in d:
    demand(r['project'] in P and r['manuscript'] in M,'invalid ID')
    demand(r['document_id']==('QI01' if r['manuscript']=='G20' else r['manuscript']),'companion mapping')
print('Catalog OK | 120 projects, 24 programs, 4 environments, 50 candidates, 7 series, 19 outlet leads, 18 draft records, 55 sources, 16 tracks.')
if len(sys.argv)>1:
    repo=Path(sys.argv[1])
    for name,ids in [('projects',P),('manuscripts',M)]:
        live=read(repo/'registry'/(name+'.csv'))
        demand(Counter(r['id'] for r in live)==Counter(list(ids)),name+' IDs differ. Reconcile changes.')
    old={(r['project'],r['manuscript'],r['document_id']) for r in d}
    live={(r['project'],r['series_entry'],r['draft']) for r in read(repo/'registry/cases.csv')}
    demand(old==live,'Case mappings differ. Reconcile additions or changes without resetting.')
    changed=[r['path'] for r in d if not (repo/r['path']).is_file() or hashlib.sha256((repo/r['path']).read_bytes()).hexdigest()!=r['sha256']]
    demand(not changed,'Review differences: '+str(changed))
    print('Baseline IDs, mappings and 18 draft digests match. Catalog checks do not establish scientific validity.')
