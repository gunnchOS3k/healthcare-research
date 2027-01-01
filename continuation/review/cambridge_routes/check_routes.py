"""Private, read-only journal and conference checks on saved educational tables."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from datetime import date
from hashlib import sha256
from html.parser import HTMLParser
from io import StringIO
from itertools import combinations
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile

HOME=Path(__file__).resolve().parent
R=HOME.parent
C=R.parent
VENUES={'WT':'Wearable Technologies','HEPL':'Health Economics, Policy and Law','ASSETS':'ACM ASSETS'}
SCOPE={
    ('C01','WT'):('decisions','motion method peak_ok','offset_mm slide_ms'),
    ('C02','WT'):('comparison','schedule retained traces','loss clock'),
    ('C03','WT'):('coverage','pace budget cases','policy separation'),
    ('C04','ASSETS'):('transfer','threshold window_ms method','amplitude'),
    ('C04','WT'):('bounds','threshold','representation window_ms'),
    ('C05','WT'):('comparison','swaps lost sequence reported_gap','pace pause spacing window offset'),
    ('F03','HEPL'):('comparison','rule profiles','scope identity'),
    ('G19','ASSETS'):('choices','inspection content undo budget','access')}
TYPES={'WT':('Research Article','single-anonymized'),
       'HEPL':('Article','double-anonymized'),
       'ASSETS':('Technical Paper (2026 historical)','anonymous (2026)')}


def check(rule,msg):
    if not rule:
        raise ValueError(msg)


def freeze(file):
    files=[]
    for line in file.read_text().splitlines():
        digest,name=line.split(maxsplit=1)
        p=(file.parent/name).resolve()
        check(R in p.parents and p not in files and sha256(p.read_bytes()).hexdigest()==digest,name)
        files.append(p)
    return files


def read(path):
    raw=path.read_text(encoding='utf-8-sig')
    parsed=list(csv.reader(StringIO(raw)))
    fields=parsed[0]
    check(len(set(fields))==len(fields) and all(fields),str(path))
    check(all(len(r)==len(fields) and all('\n' not in v for v in r) for r in parsed[1:]),str(path))
    return [dict(zip(fields,row)) for row in parsed[1:]]


def registry():
    def by(path,key):
        with path.open(encoding='utf-8-sig',newline='') as source:
            records=list(csv.DictReader(source))
        lookup={r[key]:r for r in records}
        check(len(records)==len(lookup)==50,str(path))
        return lookup
    a=by(C/'inputs/handoff/control/papers_50.csv','id')
    b=by(R/'venue_status.csv','candidate')
    c=by(R/'packets/index.csv','candidate')
    d=by(R/'papers.csv','id')
    e=by(R/'provenance_update/export/index.csv','paper_id')
    check(a.keys()==b.keys()==c.keys()==d.keys()==e.keys(),'different IDs')
    routes={}
    for cid in sorted(a):
        labels=(a[cid]['primary'],a[cid]['alternative'])
        check(labels==(b[cid]['primary'],b[cid]['alternate'])==
              (c[cid]['primary'],c[cid]['alternate'])==(d[cid]['outlet'],d[cid]['alternate']),cid)
        for position,label in zip(('primary','alternate'),labels):
            if label not in VENUES.values():
                continue
            outlet=next(k for k,v in VENUES.items() if v==label)
            check(e[cid]['pilot']==d[cid]['pilot'] and e[cid]['history']==c[cid]['history'],cid)
            routes[cid,outlet]=dict(candidate=cid,position=position,venue=label,
                pilot=d[cid]['pilot'],history=c[cid]['history'],article_type=TYPES[outlet][0],
                review=TYPES[outlet][1])
    check(list(routes)==list(SCOPE),'recheck placements')
    return routes


def endpoint(key,row):
    cid,outlet=key
    n=lambda name: int(row[name])
    if cid=='C01':
        row['peak_ok']=str(int(Decimal(row['peak_error_pct'])<=5))
        return str(int(n('peak_ok')==1 and Decimal(row['normalized_rms_error_pct'])<=5))
    if cid=='C02':
        return row['fit_hits']
    if cid=='C03':
        return str(n('exact9')+n('exact10'))
    if key==('C04','WT'):
        return row['max_correct_zero_idle']
    if key==('C04','ASSETS'):
        if row['test_fold']!='both':
            return
        return row['misses_without_response']+'|'+row['auto_idle']
    if cid=='C05':
        return 'tie' if not n('true_gap') else ('positive' if n('true_gap')>0 else 'negative')
    if cid=='F03':
        return row['unsupported']+'|'+row['excess_holds']
    if cid=='G19' and row['reversal']=='protect' and row['access'] in ('both','voice','text'):
        return row['solved']


def source(key):
    cid=key[0]
    table,base,extra=SCOPE[key]
    path=R/('reading_'+cid.lower())/'results'/(table+'.csv')
    records=[]
    for number,row in enumerate(read(path),2):
        value=endpoint(key,row)
        if value is not None:
            records.append((number,row,value))
    check(len(records)==len(set(cols(r,base.split()+extra.split()) for _,r,_ in records)),cid)
    return path,base.split(),extra.split(),records


def cols(row,names):
    return tuple(row[k] for k in names)


def profile(records,fields):
    groups=defaultdict(list)
    for line,row,value in records:
        groups[cols(row,fields)].append((line,row,value))
    ambiguous=[]
    wrong=0
    for members in groups.values():
        counts=Counter(t[2] for t in members)
        if len(counts)>1:
            ambiguous.append(members)
            wrong+=len(members)-max(counts.values())
    return ambiguous,wrong


def joined(names):
    return '+'.join(names) if names else 'none'


def audit_one(key,metadata,files):
    path,base,extra,records=source(key)
    check(path in files,'untracked source')
    groups,wrong=profile(records,base)
    candidates=((sum(a[f]!=b[f] for f in extra),i,j,a,b,x,y)
                for group in groups for (i,a,x),(j,b,y) in combinations(group,2) if x!=y)
    _,i,j,a,b,x,y=min(candidates,key=lambda z:z[:3])
    choices=[]
    for size in range(len(extra)+1):
        for fields in combinations(extra,size):
            if profile(records,base+list(fields))[1]==0:
                choices.append(joined(fields))
        if choices:
            break
    check(choices, 'full key ambiguity')
    label=dict(metadata,record=str(path.relative_to(C)),rows=len(records),
               ambiguous_groups=len(groups),minimum_wrong=wrong,minimum_extra_fields='|'.join(choices),
               witness_lines=f'{i}|{j}',status='conference_excluded' if key[1]=='ASSETS' else 'journal_hold')
    witness=dict(candidate=key[0],venue_key=key[1],same=' '.join(f+'='+a[f] for f in base),
                 first=i,second=j,changed=joined([f for f in extra if a[f]!=b[f]]),
                 first_context=' '.join(f+'='+a[f] for f in extra),
                 second_context=' '.join(f+'='+b[f] for f in extra),first_result=x,second_result=y)
    omissions=[]
    for missing in extra:
        ambiguous,left=profile(records,base+[f for f in extra if f!=missing])
        omissions.append(dict(candidate=key[0],venue_key=key[1],omit_only=missing,
                              ambiguous_groups=len(ambiguous),minimum_wrong=left))
    return label,witness,omissions


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.count=Counter()
        self.label=False

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='label':
            self.label=True
        if tag=='select':
            self.count['select']+=1
            self.count['inside_label']+=self.label
        if a.get('role')=='status':
            self.count['status']+=1

    def handle_endtag(self,tag):
        if tag=='label':
            self.label=False


def markers(parts):
    pattern=r'(?i)(?:Jordan\s+(?:A\.?\s+)?McGee|Edmund\s+Gunn|gunnchos|/Users/|[A-Za-z0-9_.+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})'
    return sum(len(re.findall(pattern,p)) for p in parts)


def extra_detail(p):
    if p.suffix=='.zip':
        with ZipFile(p) as z:
            check(z.namelist()==['START.md','signals.csv'] and z.testzip() is None,'practice archive')
            parts=[z.read(n).decode() for n in z.namelist()]
        rows=list(csv.DictReader(StringIO(parts[1])))
        check({*rows[0]}=={'trace','sample','value'},'extra fields in learner archive')
        return f'{len(parts)} files / {len(rows)} signals rows / {len(set(r["trace"] for r in rows))} traces',parts
    if p.suffix=='.svg':
        svg=ElementTree.parse(p).getroot()
        ids={e.attrib.get('id') for e in svg if e.tag.split('}')[-1] in ('title','desc') and e.text}
        check(svg.attrib.get('role')=='img' and set(svg.attrib['aria-labelledby'].split())==ids=={'title','desc'},'SVG')
        signals=read(p.with_name('pulse.csv'))
        ref,obs=[max(signals,key=lambda r:Decimal(r[k])) for k in ('ref_norm_m_s2','measured_model_norm_m_s2')]
        delta=(Decimal(obs['time_s'])-Decimal(ref['time_s']))*1000
        return f'title and desc linked / peak lag {delta:.0f} ms',[p.read_text()]
    if p.suffix=='.html':
        page=Page()
        page.feed(p.read_text())
        return f'{page.count["inside_label"]} of {page.count["select"]} selects wrapped / {page.count["status"]} status region',[p.read_text()]
    rows=read(p)
    if p.name=='authority.csv':
        entries=[(r['site'],date.fromisoformat(r['date'])) for r in rows if r['scope']=='entry']
        return f'{len(entries)} entry sources / update gap {abs((entries[0][1]-entries[1][1]).days)} days',[p.read_text()]
    return f'{len(rows)} rows / {len(rows[0])} columns',[p.read_text()]


def build():
    files=freeze(HOME/'inputs.sha256')
    routes,witness,omissions,checks=[],[],[],[]
    for key,meta in registry().items():
        label,example,missing=audit_one(key,meta,files)
        routes.append(label)
        witness.append(example)
        omissions+=missing
    for p in files:
        if p.parent==HOME:
            continue
        detail,sections=extra_detail(p)
        checks.append(dict(file=str(p.relative_to(C)),bytes=p.stat().st_size,
                           content=detail,identity_cue_matches=markers([p.name,*sections])))
    return {'routes.csv':routes,'witnesses.csv':witness,'omissions.csv':omissions,'file_checks.csv':checks}


def write(dest):
    for name,rows in build().items():
        with (dest/name).open('w',newline='',encoding='utf8') as stream:
            writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__=='__main__':
    write(HOME)
