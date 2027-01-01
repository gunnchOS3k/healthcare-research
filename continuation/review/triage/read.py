"""Retrieve indexed descriptions by public identifiers only. Do not redistribute abstracts."""
import csv,datetime,json,re,hashlib,html,sys,subprocess,time
from pathlib import Path
from urllib.parse import urlencode
D=Path(__file__).resolve().parent
items={r['id']:r['selected_lead_pmid'] for r in csv.DictReader((D.parent/'papers.csv').open())}
groups=['A','B','C','D','E','F','G0','G1','G2']
for g in groups:
    if sys.argv[1] not in ['all',g]:continue
    selection={k:v for k,v in items.items() if k.startswith(g)}
    assert all(x.isdigit() for x in selection.values())
    q='SRC:MED AND ('+' OR '.join('EXT_ID:'+x for x in selection.values())+')'
    url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urlencode(dict(query=q,format='json',pageSize=20,resultType='core'))
    data=json.loads(subprocess.check_output(['curl','-fsS','--max-time','20','--retry','2',url]))
    a={str(r['pmid']):r for r in data['resultList']['result']}
    rec={'url':url,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':{}}
    for k,v in selection.items():
        r=a[v];t=' '.join(html.unescape(re.sub('<[^>]*>',' ',r.get('abstractText') or '')).split())
        rec['records'][k]=dict(pmid=v,title=r['title'],pmcid=r.get('pmcid'),doi=r.get('doi'),characters=len(t),description_digest=hashlib.sha256(t.encode()).hexdigest() if t else '',types=r.get('pubTypeList'),notices=r.get('commentCorrectionList'))
        print(k, v, t[:205], '...', t[-145:] if len(t)>205 else '',flush=True)
    if '--record' in sys.argv:
        with (D/(g+'.json')).open('x') as f:json.dump(rec,f,indent=1,ensure_ascii=False)
    time.sleep(.5)
