"""No prompts, bylines, project files or unpublished titles sent. Public search terms and IDs only."""
from urllib.parse import urlencode,urlparse
from pathlib import Path
import subprocess,csv,json,datetime,time,re,sys,hashlib
D=Path(__file__).resolve().parent
O=Path(sys.argv[1]);O.mkdir(exist_ok=True)
def fetch(url):
    p=subprocess.run(['curl','--max-time','15','-fsSL','--proto','=https','--proto-redir','=https',url],capture_output=True)
    if p.returncode:raise ValueError(p.stderr.decode()[:120])
    return p.stdout
def ep(q,n):
    url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urlencode(dict(query=q,format='json',pageSize=n,resultType='core'))
    obj=json.loads(fetch(url))
    def clean(r):
        row={k:r.get(k) for k in ('pmid','doi','pmcid','title','authorString','pubYear','pubTypeList','license','commentCorrectionList','hasEvaluations','isOpenAccess')}
        row['journal']=r.get('journalInfo',{}).get('journal',{}).get('title')
        row['abstract_indexed']=bool(r.get('abstractText'))
        return row
    return {'query':q,'url':url,'total':obj['hitCount'],'records':[clean(r) for r in obj['resultList']['result']]}
def run(k,f):
    p=O/(k+'.json')
    if p.exists() and 'error' not in json.loads(p.read_text()):return
    try: data=f()
    except Exception as e:data={'error':str(e)}
    data['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    p.write_text(json.dumps(data,indent=1,ensure_ascii=False))
    print(k,data.get('error',data.get('total','retrieved')),flush=True);time.sleep(.4)
rows=list(csv.DictReader((D.parents[1]/'registry/sources.csv').open()))
def lookup(r):
    if r['doi']:
        url='https://api.crossref.org/works/'+r['doi']
        v=json.loads(fetch(url))['message'];return dict(url=url,record={k:v.get(k) for k in ('DOI','title','published','update-to','updated-by','relation','license')})
    u=r['url']
    assert u.startswith('https://')
    b=fetch(u); m=re.search(b'<title[^>]*>(.*?)</title>',b,re.I|re.S)
    return {'url':u,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'landing_title':m.group(1).decode(errors='replace').strip()[:200] if m else None}
if sys.argv[2]=='sources':
    nums=sorted(set(r['pmid'] for r in rows if r['pmid']))
    for i in range(0,len(nums),6):
        run('pmid'+str(i),lambda:ep('SRC:MED AND ('+' OR '.join('EXT_ID:'+x for x in nums[i:i+6])+')',6))
    for r in rows:
        if not r['pmid']:run(r['key'],lambda:lookup(r))
elif sys.argv[2]=='papers':
    for line in (D/'queries.txt').read_text().splitlines():
        k,words=line.split(' ',1)
        q='SRC:MED AND '+' AND '.join('TITLE_ABS:'+w for w in words.split())
        run(k,lambda:ep(q,6))
