"""Build a deterministic citation map from private bibliographic snapshots. Offline."""
from collections import defaultdict,Counter
from pathlib import Path
from collect import D,INPUT,route
import hashlib,csv,io,json,re,sys,unicodedata
def read(path):
    with path.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(rows,fields=()):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(rows[0]) if rows else fields,lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return buf.getvalue().encode()
def verify():
    for part in ('inputs.sha256','screen.sha256'):
        for line in (D/part).read_text().splitlines():
            h,p=line.split('  ',1)
            if hashlib.sha256((D/p).read_bytes()).hexdigest()!=h:raise ValueError('changed input '+p)
def clean(x):return ' '.join(str(x or '').split())
def words(x):return re.findall('[a-z0-9]+',unicodedata.normalize('NFKD',clean(x)).lower())
def matches(title,families):
    text=' '+' '.join(words(title))
    return [i for i,family in enumerate(families,1) if any(' '+' '.join(words(a)) in text for a in family.split(','))]
def notice(data):
    return bool(re.search(r'\b(erratum|corrigendum|correction|retracted|retraction|expression of concern|withdrawn|withdrawal notice|addendum)\b',data,re.I))
def identity(r):
    src=clean(r.get('source'));idx=clean(r.get('id'))
    if not (src and idx) or r.get('match')=='N':return ''
    if src=='MED' and not re.fullmatch(r'[1-9][0-9]+',idx):return ''
    return src+'/'+idx
def priority(row):
    yr=row['year']
    return -row['groups'],-(int(yr) if re.fullmatch('[0-9]{4}',yr) else 0),int(row['linked'].split('/')[1]),row['position']
def take(records):
    allowed=[r for r in records if r['linked'].startswith('MED/') and r['linked']!='MED/'+r['seed']
             and r['title'] and r['groups']>=2 and not r['notice_check']]
    found={}
    for row in sorted(allowed,key=priority):found.setdefault(row['linked'],row)
    return list(found.values())[:3]
def capture(k,pmid,kind):
    first=D/'observations'/(k+'-'+kind+'.json')
    other=first.with_name(first.stem+'-retry.json')
    source=other if other.exists() else first
    s=json.loads(source.read_text())
    if s['url']!=route(pmid,kind):raise ValueError('seed mismatch')
    return s,source
def assemble():
    verify()
    seeds={r['candidate']:r for r in read(INPUT)}
    families={k:y for k,*y in [l.split('|') for l in (D/'concepts.txt').read_text().splitlines()]}
    if len(seeds)!=50 or set(seeds)!=set(families) or any(len(v)!=4 for v in families.values()):raise ValueError('families')
    previous=defaultdict(set);leads=defaultdict(set)
    for row in read(D.parent/'screen.csv'):
        if row['pmid']:previous['MED/'+row['pmid']].add(row['id'])
    for k,row in seeds.items():leads['MED/'+row['pmid']].add(k)
    rows=[];counts=[];selected=[];visible=defaultdict(list)
    for k,r in seeds.items():
        for kind in ['reference','citation']:
            data,source=capture(k,r['pmid'],kind)
            raw=data.get('records',[]);batch=[]
            for i,item in enumerate(raw,1):
                name=identity(item)
                title=clean(item.get('title'));genre=clean(item.get('citationType'))
                terms=matches(title,families[k]);risk=int(notice(title+' '+genre))
                rec=dict(candidate=k,seed=r['pmid'],direction=kind,position=i,order=item.get('citedOrder',''),
                    linked=name,title=title,year=clean(item.get('pubYear')),venue=clean(item.get('journalAbbreviation')),
                    kind=genre,notice_check=risk,groups=len(terms),matched=' '.join(map(str,terms)),
                    earlier_screen=' '.join(sorted(previous.get(name,[]))),selected_seed=' '.join(sorted(leads.get(name,[]))),
                    link='https://europepmc.org/article/'+name if name else '')
                if name:visible[name].append(rec)
                batch.append(rec)
            rows+=batch
            n=data.get('hits','');short=take(batch)
            counts.append(dict(candidate=k,seed=r['pmid'],screen=r['screening_position'],direction=kind,
                state='unavailable' if 'records' not in data else 'partial' if n!=len(batch) else 'none returned' if not n else 'as returned',
                reported=n,positions=len(batch),unresolved=sum(not x['linked'] for x in batch),
                med=sum(x['linked'].startswith('MED/') for x in batch),distinct_med=len({x['linked'] for x in batch if x['linked'].startswith('MED/')}),
                other_linked=sum(bool(x['linked']) and not x['linked'].startswith('MED/') for x in batch),
                title_absent=sum(not x['title'] for x in batch),notice_flags=sum(x['notice_check'] for x in batch),
                to_check=len(short),at=data['ended'],request=data['url'],http=data['code'],snapshot=str(source.relative_to(D)),
                snapshot_sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
            for rank,x in enumerate(short,1):selected.append(dict(rank=rank,**x))
    repeated=[]
    for name,entries in sorted(visible.items()):
        ids=sorted({x['candidate'] for x in entries})
        if len(entries)==1:continue
        repeated.append(dict(linked=name,positions=len(entries),distinct_candidates=len(ids),
            candidates=' '.join(ids),as_reference=' '.join(sorted({x['candidate'] for x in entries if x['direction']=='reference'})),
            as_citation=' '.join(sorted({x['candidate'] for x in entries if x['direction']=='citation'})),
            title_versions=len({x['title'] for x in entries if x['title']}),link=entries[0]['link']))
    return {'routes.csv':save(counts),'positions.csv':save(rows),'reading.csv':save(selected),
            'repeated.csv':save(repeated,('linked','positions','distinct_candidates','candidates','as_reference','as_citation','title_versions','link')),
            'notice_check.csv':save([x for x in rows if x['notice_check']],rows[0].keys())}
if __name__=='__main__':
    for path,payload in assemble().items():
        if '--write' in sys.argv:(D/path).write_bytes(payload)
        if (D/path).read_bytes()!=payload:raise ValueError(path)
        print(path,len(read(D/path)))
