"""Exact historic file audit. No journal documents are generated."""
from pathlib import Path
from datetime import date
from urllib.parse import urlparse
import csv,hashlib,io,re,sys
D=Path(__file__).resolve().parent
C=D.parents[1]
ROOT=C.parent
SOURCES=ROOT/'projects/PH-01'
RATES={'JMIR Formative Research':2500,'JMIR Medical Informatics':2750,'Preventing Chronic Disease':0}
DRAFT={'B02':'HI-05','F01':'DH-01','D02':'PH-01'}
CHECK=date(2027,1,1)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path):
    with path.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter='\t' if path.suffix=='.tsv' else ','))
def encode(records):
    file=io.StringIO()
    w=csv.DictWriter(file,list(records[0]),lineterminator='\n')
    w.writeheader();w.writerows(records);return file.getvalue().encode()
def check(ok,msg):
    if not ok:raise ValueError(msg)
def verify():
    for line in (D/'inputs.sha256').read_text().splitlines():
        h,f=line.split('  ',1);check(sha(D/f)==h,f)
def tokens(raw):
    raw=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',raw)
    return len([x for x in raw.split() if any(a.isalnum() for a in x)])
def references(text):
    lines=text.splitlines()
    refs={};citations=[];seen=[]
    for n,s in enumerate(lines,1):
        x=re.match(r'^(\d+)\. ',s)
        if x:
            key=int(x[1]);check(key not in refs,'reused reference');refs[key]=n
        elif not refs:
            for raw in re.findall(r'\[([0-9 ,–-]+)\]',s):
                for part in raw.split(','):
                    nums=list(map(int,re.split('[-–]',part)))
                    check(1<=len(nums)<=2 and 0<nums[0]<=nums[-1]<=500,'citation range')
                    for num in range(nums[0],nums[-1]+1):
                        citations.append((n,num))
                        if num not in seen:seen.append(num)
    check(list(refs)==list(range(1,len(refs)+1))==seen and refs,'citation sequence')
    return [(n,key,refs[key]) for n,key in citations]
def inspect(k,p,pcd):
    source=p.read_text()
    check(source.splitlines()[2]=='**Proposed authors** Jordan A. McGee and Edmund Gunn, Jr.',k+' byline')
    first,body=source.split('## Introduction\n',1)
    abstract=first.split('## Abstract\n',1)[1]
    names=re.findall(r'^\*\*([^*]+?)\.\*\*',abstract,re.M)
    wanted=['Introduction','Methods','Results','Conclusion'] if pcd else ['Background','Objective','Methods','Results','Conclusions']
    keys=re.findall(r'^## (.+)',source,re.M)
    sec='## Transparency and references' if pcd else '## Reproducibility'
    main=body.split(sec)[0]
    refs=references(source)
    anchors=[dict(id=k,citing_line=n,reference=num,entry_line=line) for n,num,line in refs]
    dependencies=[]
    for i,s in enumerate(source.splitlines(),1):
        for dest in re.findall(r'\]\(([^)]+)\)',s):
            if urlparse(dest).scheme:continue
            f=(p.parent/dest).resolve()
            check(f.is_relative_to(ROOT) and f.is_file(),dest)
            dependencies.append(dict(id=k,line=i,destination=dest,file=str(f.relative_to(ROOT)),sha256=sha(f)))
    metrics=dict(source=str(p.relative_to(ROOT)),digest=sha(p),abstract_tokens=tokens(abstract),
        observed=' / '.join(names),expected=' / '.join(wanted),literal_match=int(names==wanted),
        body_tokens=tokens('Introduction\n'+main),main_order=int(keys[1:5]==['Introduction','Methods','Results','Discussion']),
        table_grids=len(re.findall(r'^\|\s*:?-{3}',main,re.M)),embedded_images=len(re.findall(r'!\[',source)),
        numbered_references=len(set(x[1] for x in refs)),relative_links=len(dependencies),
        keyword_heading=int('Keywords' in keys),data_heading=int('Data Availability' in keys),summary_box_heading=int('Summary Box' in keys))
    return metrics,anchors,dependencies
def build():
    verify()
    cases={x['id']:x for x in rows(D/'candidates.tsv')}
    status=[x for x in rows(C/'review/venue_status.csv') if x['alternate'] in RATES]
    prior=rows(C/'records/prior_versions.csv');tasks=rows(C/'review/provenance_update/export/tasks.csv')
    check([x['candidate'] for x in status]==list(cases) and len(cases)==9,'scope')
    results=[];history=[];citations=[];links=[]
    for x in status:
        k=x['candidate'];outlet=x['alternate'];article='Original Research' if outlet.startswith('Preventing') else 'Original Paper'
        versions=[t for t in prior if t['object']==k]
        evidence=[a for a in tasks if a['paper_id']==k]
        check(evidence and x['package_prepared']=='no' and x['G14']=='no record','frozen status')
        results.append(dict(candidate=k,alternate=outlet,comparison_type=article,displayed_usd=RATES[outlet],
            historical_document=x['document'],earlier_versions=len(versions),technical_task_rows=len(evidence),
            unestablished_history=sum(z['prompt_and_edit_chain']=='not established' for z in evidence),
            decision='hold',release='not authorized',specific_omission=cases[k]['practical_stop']))
        if k not in DRAFT:
            check(x['document']=='none' and not versions,'unexpected document');continue
        p=ROOT/'projects'/DRAFT[k]/(k+'.md')
        check(any(t['digest']==sha(p) for t in versions),'original exposure')
        m,a,b=inspect(k,p,k=='D02')
        history.append(dict(id=k,**m));citations+=a;links+=b
    return {'status.csv':results,'historical.csv':history,'citations.csv':citations,'local_links.csv':links}
if __name__=='__main__':
    for file,data in build().items():
        if '--write' in sys.argv:(D/file).write_bytes(encode(data))
        check((D/file).read_bytes()==encode(data),file)
