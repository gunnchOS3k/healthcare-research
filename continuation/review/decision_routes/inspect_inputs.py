"""Read the exact source controls, offline. Refuse any substituted evidence."""
import csv, io, hashlib, json, sys
from pathlib import Path
from itertools import product
D=Path(__file__).resolve().parent
C=D.parents[1]
venue='MDM Policy & Practice'
scope={'A03':['HF-05','RA-03'],'A05':['HF-01'],'F02':['EX-03'],'G04':['VC-01','VC-02'],'G09':['CP-02'],'G12':['DH-02']}
def require(ok,why):
    if not ok:raise ValueError(why)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def index(rows,key,frame=None):
    out={}
    for r in rows:
        k=key(r)
        require(k not in out,'repeat '+str(k))
        out[k]=r
    if frame is not None:require(set(out)==set(frame),'incomplete keys')
    return out
def pins(path):
    seen={}
    for s in path.read_text().splitlines():
        h,loc=s.split('  ',1)
        f=(path.parent/loc).resolve()
        require(C.parent in f.parents and f not in seen and sha(f)==h,loc)
        seen[f]=h
    return seen
def month(seq):return index(seq,lambda r:int(r['month']),range(1,13))
def procurement(bids,controls):
    ids=index(bids,lambda r:r['bid'],'ABCD')
    checks=index(controls,lambda r:(r['bid'],r['control']),product(ids,['privacy','support','exit']))
    counts=[]
    for i in ids:
        rows=[r for k,r in checks.items() if k[0]==i]
        counts.append([all(r['promise']=='yes' for r in rows),all(r['artifact'] for r in rows),
            all(r['artifact'] and r['review']=='verified' for r in rows),
            all(r['artifact'] and r['review']=='verified' and int(r['age_days'])+1<=90 for r in rows)])
    return [sum(a) for a in zip(*counts)]
def area(tracts,rep):
    frame=index(tracts,lambda r:r['GEO_ID'])
    require(len(frame)==206,'tracts')
    lines=index(rep,lambda r:(r['GEOID'],int(r['ORDER'])),product(frame,[1,3,10]))
    return [len(frame),sum(int(t['B08201_E001'])==0 for t in frame.values()),
        sum(int(lines[k,1]['ESTIMATE'])!=int(t['B08201_E001']) for k,t in frame.items()),
        sum(sum(int(lines[k,j]['ESTIMATE']) for j in (3,10))!=int(t['B08201_E002']) for k,t in frame.items())]
def inspect(k,src):
    if k=='A03':
        d=index(src['districts.csv'],lambda r:r['district'],'ABC')
        w=index(src['quarter.csv'],lambda r:int(r['week']),range(1,14))
        h=index(src['hours.csv'],lambda r:r['table8_row'],['first','last'])
        return [('districts',len(d)),('weeks',len(w)),('reference rows without district or week keys',sum('district' not in r and 'week' not in r for r in h.values()))]
    if k=='A05':
        require(src['inputs.json']==src['earlier'],'budget changed')
        a=src['earlier']
        return [('paths for budget assumptions',2),('unique contents',1),('technology choices',len(a['options'])),('named overrides',len(a['overrides']))]
    if k=='F02':
        d=index(src['entries.csv'],lambda r:(int(r['month']),int(r['entry'])),product(range(1,13),range(1,201)))
        return [('month and entry pairs',len(d)),('unique entry numbers',len(set(i for m,i in d))),('distinct draw values',len(set(r['draw'] for r in d.values()))),('distinct draws within month',len(set((m,r['draw']) for (m,i),r in d.items())))]
    if k=='G04':
        a,b=map(month,[src['months.csv'],src['network.csv']])
        require(set(a[1])&set(b[1])=={'month','members'},'join changes')
        return [('shared month labels',len(a)),('same member counts',sum(a[m]['members']==b[m]['members'] for m in a)),('different member counts',sum(a[m]['members']!=b[m]['members'] for m in a)),('member identifiers present',0)]
    if k=='G09':
        sites=index(src['partners.csv'],lambda r:r['id'])
        return [('fictional partner and existing site rows',len(sites))]+list(zip(['geographies','zero household estimate','all household discrepancies','no vehicle discrepancies'],area(src['tracts.csv'],src['b25044.csv'])))
    return list(zip(['bids promising all controls','bids with all artifacts','bids with all controls verified','all verified and within 90 days tomorrow'],procurement(src['bids.csv'],src['evidence.csv'])))
def build():
    lineage=read(C/'review/source_rights/lineage.csv')
    tasks=read(C/'review/provenance_update/export/tasks.csv')
    names=read(C/'review/venue_status.csv')
    hist=read(C/'records/prior_versions.csv')
    assoc={r['candidate']:(r,a) for r in names for a in ('primary','alternate') if r[a]==venue}
    require(set(assoc)==set(scope),'registry')
    files=[['candidate','source','material','rows_or_json_objects','key','sha256']]
    places=[['candidate','position','venue','document','versions','task_rows','direct_files','distinct_hashes','verified_manifest_items','status']]
    checks=[['candidate','control','count']]
    keys={'districts':'district','quarter':'week','hours':'table8_row','inputs':'JSON object','entries':'month+entry','months':'month','network':'month','tracts':'GEO_ID','partners':'id','bids':'bid','evidence':'bid+control','b25044':'GEOID+ORDER'}
    for k,projects in scope.items():
        r,a=assoc[k]
        bas=C/'review'/('reading_'+k.lower())
        hashes=pins(bas/'inputs.sha256')
        inputs=[((C/x['direct_source']).resolve(),x['material']) for x in lineage if x['id'] in projects]
        if k=='A03':inputs.append((bas/'hours.csv','literature unit comparison'))
        if k=='A05':inputs.append((C.parent/'projects/HF-01/inputs.json','historical budget duplicate'))
        if k=='G09':
            hashes.update(pins(bas/'subset.sha256'))
            inputs.append((bas/'b25044.csv','Census aggregate subset'))
        src={}
        for p,m in inputs:
            require(p in hashes,'no pin '+str(p))
            raw=json.loads(p.read_text()) if p.suffix=='.json' else read(p)
            key='earlier' if m=='historical budget duplicate' else p.name
            require(key not in src,'duplicate source')
            src[key]=raw
            files.append([k,str(p.relative_to(C.parent)),m,1 if isinstance(raw,dict) else len(raw),keys[p.stem],hashes[p]])
        checks.extend([k,x,n] for x,n in inspect(k,src))
        versions=[x for x in hist if x['object']==k]
        if versions:require(any(sha(C.parent/x['prior_path'])==x['digest'] for x in versions),'version')
        use=[x for x in tasks if x['paper_id']==k]
        require(use and all(x['allowed_by_target']=='not cleared' for x in use),'tasks')
        places.append([k,a,venue,r['document'],len(versions),len(use),len(inputs),len({hashes[p] for p,_ in inputs}),len(hashes),'hold'])
    return {'routes.csv':places,'sources.csv':files,'controls.csv':checks}
def output(rows):
    s=io.StringIO()
    csv.writer(s,lineterminator='\n').writerows(rows)
    return s.getvalue().encode()
if __name__=='__main__':
    for name,rows in build().items():
        data=output(rows)
        if sys.argv[1:]==['--write']:(D/name).write_bytes(data)
        require((D/name).read_bytes()==data,name)
        print(name,len(rows)-1)
