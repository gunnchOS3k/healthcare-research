"""Fetch public OA IDs only. Do not store article text. Offline builds never fetch."""
import csv,datetime,hashlib,json,re,subprocess,sys,time
from pathlib import Path
from xml.etree import ElementTree as ET
D=Path(__file__).resolve().parent
def leads():
    table={(r['id'],r['pmid']):r for r in csv.DictReader((D.parent/'screen.csv').open())}
    for path in sorted((D.parent/'triage').glob('*.json')):
        for k,v in json.loads(path.read_text())['records'].items():
            match=table[k,v['pmid']]
            yield k,v,match
def clean(e):return ' '.join(''.join(e.itertext()).split()) if e is not None else ''
def digest(b):return hashlib.sha256(b).hexdigest()
def fetch(k,v,m,show):
    pmc=v.get('pmcid') or ''
    s=dict(pmid=v['pmid'],doi=v.get('doi'),pmc=pmc,license_index=m['license_field'],status='no PMC id')
    if not pmc:return s
    if m['open_access_index']!='Y':s['status']='not flagged open';return s
    assert re.fullmatch(r'PMC[0-9]+',pmc)
    url='https://www.ebi.ac.uk/europepmc/webservices/rest/'+pmc+'/fullTextXML'
    s.update(url=url,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    time.sleep(.45)
    p=subprocess.run(['curl','-fsS','--compressed','--max-time','45','--max-filesize','15000000',url],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if p.returncode:
        s['status']='fetch failed '+str(p.returncode);print(k,str(p.stderr[:90]));return s
    raw=p.stdout;s['sha256']=digest(raw)
    try:root=ET.fromstring(raw)
    except ET.ParseError as err:s['status']='unreadable XML';s['parse_error']=str(err)[:120];s['byte_count']=len(raw);return s
    meta=root.find('./front/article-meta')
    if meta is None:s['status']='no metadata';return s
    ids={a.get('pub-id-type'):clean(a) for a in meta.findall('article-id')}
    s['xml_ids']={a:b for a,b in ids.items() if a in ('pmc','pmcid','doi','pmid')}
    if ids.get('pmid')!=s['pmid'] or (s['doi'] and ids.get('doi','').lower()!=s['doi'].lower()) or pmc[3:] not in (ids.get('pmc','').replace('PMC',''),ids.get('pmcid','').replace('PMC','')):
        s['status']='identifier hold';return s
    s['license_urls']=[x.get('{http://www.w3.org/1999/xlink}href','') for x in meta.findall('permissions/license')]
    s['type']=root.get('article-type')
    secs=[]
    for i,a in enumerate(root.findall('body//sec'),1):
        pars=[clean(x) for x in a.findall('p') if clean(x)]
        t=clean(a.find('title'));id_=a.get('id','')
        secs.append([i,id_,t,len(pars),digest(('\n'.join(pars)).encode())])
        if show and pars:
            x=pars[0]
            if re.search('limit|discussion|strength|conclusion',t,re.I):x=pars[-1]
            print(k,i,t[:38],x[:170])
    s['sections']=secs
    s['status']='mapped' if any(x[3] for x in secs) else 'no section text'
    return s
if __name__=='__main__':
    dest=Path(sys.argv[1]);assert not dest.exists()
    rec={}
    for k,v,m in leads():
        if len(sys.argv)>2 and k not in sys.argv[2:]:continue
        rec[k]=fetch(k,v,m,False)
        print(k,rec[k]['status'],flush=True)
    with dest.open('x') as f:json.dump(rec,f,indent=1,ensure_ascii=False)
