"""Opt-in, read-only public bibliographic requests. No articles or private text sent."""
import csv,datetime,hashlib,json,subprocess,sys,time,re
from pathlib import Path
D=Path(__file__).resolve().parent
BASE='https://www.ebi.ac.uk/europepmc/webservices/rest/MED/'
INPUT=D.parent/'primary/current.csv'
ALLOWED=set("""42460593 18387699 38856785 43192180 38265848 43202030 42131597 42074830 43016812 41915671 42906928 42987178 41492532 42829400 36264782 43233514 42978333 34125071 41048154 39584574 42751138 42828042 29558433 31108511 41797528 41135583 42766331 42456601 42175282 40369547 41570085 31017064 30441246 34460182 35340826 40200466 42374561 42644762 41528769 42153367 42891126 26639709 40959662 35617593 42684304 42712035 40636942 41477957 42995698 15774236""".split())
def route(pmid,kind):
    if pmid not in ALLOWED or kind not in ('citation','reference'):raise ValueError('unknown route')
    return BASE+pmid+'/'+kind+'s?format=json&pageSize=1000'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def fetch(pmid,kind):
    url=route(pmid,kind)
    out=dict(url=url,started=now())
    resp=subprocess.run(['curl','--disable','--proto','=https','--silent','--show-error','--max-time','22','--write-out','%{http_code}',url],capture_output=True)
    data=resp.stdout[:-3]
    out.update(code=resp.stdout[-3:].decode(),exit=resp.returncode,sha256=hashlib.sha256(data).hexdigest(),size=len(data),ended=now())
    if resp.returncode or out['code']!='200':return out
    try:
        body=json.loads(data)
        if str(body['request']['id'])!=pmid or body['request']['source']!='MED':raise ValueError('requested id')
        n=body['hitCount']
        rows=(body.get(kind+'List') or {}).get(kind,[]) or []
        if not isinstance(n,int) or not isinstance(rows,list):raise ValueError('response shape')
        keys=('source','id','title','pubYear','journalAbbreviation','citedOrder','citationType','match')
        out.update(version=body.get('version'),hits=n,records=[{k:r[k] for k in keys if k in r} for r in rows])
    except (ValueError,TypeError,KeyError,AttributeError) as exc:out['error']=type(exc).__name__
    return out
def main():
    if sys.argv[1:] not in [['--fetch'],['--retry']]:raise SystemExit('Choose an explicit retrieval mode. Offline analysis uses a separate command.')
    with INPUT.open() as f:rows=list(csv.DictReader(f))
    if len(rows)!=50 or {r['pmid'] for r in rows}!=ALLOWED:raise ValueError('lead register')
    saved=D/'observations';saved.mkdir(exist_ok=True)
    for r in rows:
        code=r['candidate']
        if not re.fullmatch('[A-G][0-9]{2}',code):raise ValueError('key')
        for kind in ['reference','citation']:
            key=code+'-'+kind
            first=saved/(key+'.json')
            if '--retry' in sys.argv:
                if not first.exists() or 'records' in json.loads(first.read_text()):continue
                dest=saved/(key+'-retry.json')
            else:dest=first
            if dest.exists():continue
            out=fetch(r['pmid'],kind)
            with dest.open('x') as f:json.dump(out,f,ensure_ascii=False,separators=(',',':'));f.write('\n')
            print(key,out['code'],out.get('hits','unavailable'),len(out.get('records',[])),flush=True)
            if out['code']=='429':break
            time.sleep(.65)
        else:continue
        break
if __name__=='__main__':main()
